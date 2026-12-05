"""Measure bounded representative MLP matmuls; no product data or labels."""
import hashlib
import json
import struct
import time
from pathlib import Path

import mlx.core as mx
import numpy as np

LAB=Path(__file__).resolve().parent
OUT=LAB/'mixed-quantization-v1/kernel-probe.json'
assert not OUT.exists()
original=LAB/'models/qwen3.5-27b-3bit'
mixed=LAB/'models/qwen3.5-27b-mlp2-other3-v2'
base='language_model.model.layers.0.mlp.down_proj'


def read_matrix(model):
    index=json.loads((model/'model.safetensors.index.json').read_text())['weight_map']
    result=[]
    for suffix in ('weight','scales','biases'):
        key=base+'.'+suffix; path=model/index[key]
        with path.open('rb') as f:
            length=struct.unpack('<Q',f.read(8))[0];header=json.loads(f.read(length));info=header[key]
            f.seek(8+length+info['data_offsets'][0])
            raw=np.fromfile(f,dtype='<u4' if suffix=='weight' else '<u2',count=int(np.prod(info['shape']))).reshape(info['shape'])
        a=mx.array(raw);result.append(a if suffix=='weight' else a.view(mx.bfloat16))
    return result


mx.set_cache_limit(64*1024**2)
mx.set_memory_limit(1024**3)
mx.random.seed(20261111)
results=[]
for bits,model in [(2,mixed),(3,original)]:
    arrays=read_matrix(model)
    mx.eval(arrays)
    for dtype in [mx.bfloat16,mx.float16]:
        w,s,b=arrays[0],arrays[1].astype(dtype),arrays[2].astype(dtype)
        for tokens in [64,128,256,512]:
            x=mx.random.normal((tokens,17408)).astype(dtype);mx.eval(x,s,b)
            times=[]
            for i in range(4):
                began=time.perf_counter()
                y=mx.quantized_matmul(x,w,s,b,transpose=True,group_size=64,bits=bits)
                mx.eval(y);elapsed=time.perf_counter()-began
                assert bool(mx.all(mx.isfinite(y)).item())
                if i:times.append(elapsed)
            row={'bits':bits,'dtype':str(dtype),'tokens':tokens,'mean_seconds':sum(times)/len(times),
                 'tokens_per_second':tokens/(sum(times)/len(times)),
                 'peak_gib':mx.get_peak_memory()/1024**3,'repetitions':len(times)}
            results.append(row);print(json.dumps(row),flush=True)
            del x,y;mx.clear_cache()
    del arrays,w,s,b;mx.clear_cache()
record={'purpose':'kernel resource diagnostic; not full-model speed or classification quality',
        'module':base,'input_data':'fixed-seed synthetic normal values; no product content',
        'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'device':mx.device_info(),'results':results}
OUT.write_text(json.dumps(record,indent=2)+'\n')
