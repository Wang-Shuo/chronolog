"""Check exact selected-label head slicing using synthetic hidden states only."""
import hashlib
import json
import struct
from pathlib import Path

import mlx.core as mx
import numpy as np
from transformers import AutoTokenizer

LAB=Path(__file__).resolve().parent
MODEL=LAB/'models/qwen3.5-27b-body2-io3-v1'
OUT=LAB/'mixed-quantization-v1/selected-head-probe.json'
assert not OUT.exists()
index=json.loads((MODEL/'model.safetensors.index.json').read_text())['weight_map']
tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
mapping=json.loads((LAB/'expanded-training-v1/manifest.json').read_text())['label_mapping']
tokens=[tok.encode(letter,add_special_tokens=False) for letter in mapping.values()]
assert all(len(t)==1 for t in tokens) and len({t[0] for t in tokens})==31
ids=mx.array([t[0] for t in tokens])
params=[]
for suffix in ('weight','scales','biases'):
    key='language_model.lm_head.'+suffix
    with (MODEL/index[key]).open('rb') as f:
        n=struct.unpack('<Q',f.read(8))[0];header=json.loads(f.read(n));info=header[key]
        f.seek(8+n+info['data_offsets'][0])
        raw=np.fromfile(f,dtype='<u4' if suffix=='weight' else '<u2',count=int(np.prod(info['shape']))).reshape(info['shape'])
    arr=mx.array(raw)
    params.append(arr if suffix=='weight' else arr.view(mx.bfloat16).astype(mx.float16))
mx.eval(params)
selected=[p[ids] for p in params];mx.eval(selected)
mx.random.seed(20261111)
cases=[]
for batch in [1,3,17]:
    for scale in [0.1,1.0,10.0]:
        inputs=(scale*mx.random.normal((batch,5120))).astype(mx.float16)
        full=mx.quantized_matmul(inputs,*params,group_size=64,bits=3)[:,ids]
        small=mx.quantized_matmul(inputs,*selected,group_size=64,bits=3)
        mx.eval(full,small)
        error=mx.max(mx.abs(full.astype(mx.float32)-small.astype(mx.float32))).item()
        exact=bool(mx.all(full==small).item())
        same=bool(mx.all(mx.argmax(full,axis=-1)==mx.argmax(small,axis=-1)).item())
        cases.append({'batch':batch,'scale':scale,'max_absolute_error':error,'exact':exact,'same_argmax':same})
        print(json.dumps(cases[-1]),flush=True)
before=sum(p.nbytes for p in params);after=sum(p.nbytes for p in selected)
result={'purpose':'selected output-head equivalence on fixed synthetic hidden states; not semantic classification quality',
        'cases':cases,'all_exact':all(c['exact'] for c in cases),'all_same_argmax':all(c['same_argmax'] for c in cases),
        'original_head_bytes':before,'selected_head_bytes':after,'saved_bytes':before-after,
        'label_token_ids':[t[0] for t in tokens],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'model_derivation_sha256':hashlib.sha256((MODEL/'derivation.json').read_bytes()).hexdigest()}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('cases','label_token_ids')}),flush=True)
