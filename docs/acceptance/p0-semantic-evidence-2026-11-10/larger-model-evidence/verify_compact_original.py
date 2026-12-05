"""Verify original-token templates, row remapping, and lossless cache storage."""
import hashlib
import json
import struct
from pathlib import Path

import mlx.core as mx
import numpy as np
from mlx.utils import tree_flatten
from mlx_lm.models.cache import ArraysCache,KVCache,save_prompt_cache,load_prompt_cache
from transformers import AutoTokenizer

LAB=Path(__file__).resolve().parent
SOURCE=LAB/'models/qwen3.5-27b-3bit'
COMPACT=LAB/'models/qwen3.5-27b-original3-compact-v1'
OUT=LAB/'original3-compact-v1/equivalence.json'
assert not OUT.exists()
mx.set_default_device(mx.cpu)
remap=json.loads((COMPACT/'token-remap.json').read_text())
derivation=json.loads((COMPACT/'derivation.json').read_text())
assert derivation['complete'] and derivation['all_retained_values_byte_identical']
ids=remap['original_token_ids'];lookup={old:new for new,old in enumerate(ids)}
original_tok=AutoTokenizer.from_pretrained(str(SOURCE),local_files_only=True)
compact_tok=AutoTokenizer.from_pretrained(str(COMPACT),local_files_only=True)
base=json.loads((LAB/'expanded-training-v1/manifest.json').read_text())
valid=set(base['validation_ids'])
rows=[r for r in base['training_inputs'] if r['card_id'] in valid]+base['inputs']
assert len(rows)==223
for row in rows:
    messages=[{'role':'system','content':base['policy']},
              {'role':'user','content':json.dumps(row['input'],ensure_ascii=False)}]
    opts=dict(tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
    original=original_tok.apply_chat_template(messages,**opts)
    compact=compact_tok.apply_chat_template(messages,**opts)
    assert original==compact and [ids[lookup[t]] for t in original]==original


def matrix(model,key,rows):
    index=json.loads((model/'model.safetensors.index.json').read_text())['weight_map']
    path=model/index[key]
    with path.open('rb') as f:
        n=struct.unpack('<Q',f.read(8))[0];header=json.loads(f.read(n));info=header[key]
    dtype={'U32':'<u4','BF16':'<u2'}[info['dtype']]
    raw=np.memmap(path,dtype=dtype,mode='r',offset=8+n+info['data_offsets'][0],shape=tuple(info['shape']))
    return np.ascontiguousarray(raw[rows])


row_checks={}
for prefix in ['language_model.model.embed_tokens','language_model.lm_head']:
    for suffix in ['weight','scales','biases']:
        key=prefix+'.'+suffix
        original=matrix(SOURCE,key,ids)
        compact=matrix(COMPACT,key,list(range(len(ids))))
        assert np.array_equal(original,compact)
        row_checks[key]=hashlib.sha256(compact.tobytes()).hexdigest()
head_checks={}
for suffix in ['weight','scales','biases']:
    key='language_model.lm_head.'+suffix
    original=matrix(SOURCE,key,remap['original_label_token_ids'])
    compact=matrix(COMPACT,key,remap['compact_label_token_ids'])
    assert np.array_equal(original,compact)
    head_checks[suffix]=hashlib.sha256(compact.tobytes()).hexdigest()


def cache_fingerprint(caches):
    result=[]
    for name,value in tree_flatten([c.state for c in caches]):
        if isinstance(value,mx.array):
            mx.eval(value);a=np.ascontiguousarray(np.array(value,copy=False))
            result.append([name,'array',str(a.dtype),list(a.shape),hashlib.sha256(memoryview(a).cast('B')).hexdigest()])
        else:
            result.append([name,'scalar',value])
    return hashlib.sha256(json.dumps([[type(c).__name__ for c in caches],result],sort_keys=True).encode()).hexdigest()


a=ArraysCache(2)
a[0]=mx.arange(24,dtype=mx.float16).reshape(1,3,8)
a[1]=mx.arange(64,dtype=mx.float32).reshape(1,2,4,8)
k=KVCache();k.update_and_fetch(mx.arange(96,dtype=mx.float16).reshape(1,2,6,8),
                               mx.arange(96,dtype=mx.float16).reshape(1,2,6,8)*0.25)
before=cache_fingerprint([a,k])
cache_path=OUT.parent/'cache-roundtrip.safetensors';assert not cache_path.exists()
save_prompt_cache(str(cache_path),[a,k],{'purpose':'small lossless mixed-cache test'})
loaded,metadata=load_prompt_cache(str(cache_path),return_metadata=True)
assert metadata=={'purpose':'small lossless mixed-cache test'}
assert cache_fingerprint(loaded)==before
result={'complete':True,'templates_and_token_roundtrips':223,'retained_vocabulary':len(ids),
        'row_values_byte_identical':True,'selected_tensor_sha256':row_checks,
        'original_and_compact_label_head_rows_sha256':head_checks,
        'lossless_mixed_cache_roundtrip':True,'cache_fingerprint':before,
        'quality_evaluated':False,'expected_labels_used':False,
        'derivation_sha256':hashlib.sha256((COMPACT/'derivation.json').read_bytes()).hexdigest(),
        'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if not isinstance(v,dict)}))
