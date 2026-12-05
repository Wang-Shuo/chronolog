"""Cache frozen context representations, recording single-token quantized-kernel rounding differences.

The final MLP is token-local. Capturing its final-token input permits exact
training of that MLP while all attention and earlier layers stay frozen.
"""
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import write_new_json
lab=ROOT/'_pipeline/semantic-lab';source=lab/'expanded-training-v1';out=lab/'classifier-features-v3'
assert not out.exists();out.mkdir()
manifest=json.loads((source/'manifest.json').read_text())
rows=[*manifest['training_inputs'],*manifest['inputs']]
write_new_json(out/'manifest.json',{**manifest,'feature':'Last-token residual state before the final token-local MLP, final normalized hidden state, and native 31-category logits. Earlier layers and all attention remain frozen.',
    'input_manifest_sha256':hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
    'extraction_runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})

import mlx.core as mx
import mlx.nn as nn
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
last=model.language_model.model.layers[-1]
captured={}
class CaptureDecoder(nn.Module):
    def __init__(self,inner):
        super().__init__();self.inner=inner
    @property
    def is_linear(self):
        return self.inner.is_linear
    def __call__(self,x,mask=None,cache=None):
        attention=self.inner.linear_attn if self.is_linear else self.inner.self_attn
        h=x+attention(self.inner.input_layernorm(x),mask,cache)
        captured['pre_mlp']=h[0,-1]
        return h+self.inner.mlp(self.inner.post_attention_layernorm(h))
model.language_model.model.layers[-1]=CaptureDecoder(last)
policy=manifest['policy'];names=list(manifest['label_mapping'])
def template(content):
    return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in rows]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,t in enumerate(sentinel):
    if not all(i<len(p) and p[i]==t for p in prompts):break
    prefix.append(t)
label_tokens=[tok.encode(manifest['label_mapping'][n],add_special_tokens=False) for n in names]
assert all(len(t)==1 for t in label_tokens)
label_ids=mx.array([t[0] for t in label_tokens]);cache=make_prompt_cache(model)
def forward(tokens,active_cache):
    for off in range(0,len(tokens),256):
        state=model.model(mx.array(tokens[off:off+256])[None],cache=active_cache)
        mx.eval(state,[c.state for c in active_cache],captured['pre_mlp'])
    return state[0,-1]
forward(prefix,cache)
print(json.dumps({'rows':len(rows),'shared_policy_tokens':len(prefix),'max_full_prompt':max(map(len,prompts))}),flush=True)
pre=[];hidden=[];logits=[];times=[];maximum_reconstruction_error=0;reconstructed_agreement=0
for i,(row,prompt) in enumerate(zip(rows,prompts)):
    started=time.monotonic()
    state=forward(prompt[len(prefix):],copy.deepcopy(cache));h=captured['pre_mlp']
    native=model.language_model.lm_head(state[None])[0,label_ids]
    reconstructed=model.language_model.model.norm(h+last.mlp(last.post_attention_layernorm(h)))
    error=mx.max(mx.abs(reconstructed.astype(mx.float32)-state.astype(mx.float32)))
    mx.eval(native,h,error)
    maximum_reconstruction_error=max(maximum_reconstruction_error,float(error.item()))
    reconstructed_scores=model.language_model.lm_head(reconstructed[None])[0,label_ids]
    same_category=mx.argmax(native)==mx.argmax(reconstructed_scores);mx.eval(same_category)
    reconstructed_agreement+=int(same_category.item())
    if i==0:print(json.dumps({'first_token_reconstruction_max_error':float(error.item()),'same_category':bool(same_category.item()),'state_dtype':str(h.dtype)}),flush=True)
    pre.append(h);hidden.append(state.astype(mx.float32));logits.append(native.astype(mx.float32));times.append(time.monotonic()-started)
    if i%20==0 or i+1==len(rows):print(json.dumps({'completed':i+1,'rows':len(rows),'elapsed_s':round(sum(times),2)}),flush=True)
    mx.clear_cache()
mx.savez(str(out/'features.npz'),pre_mlp=mx.stack(pre),hidden=mx.stack(hidden),logits=mx.stack(logits))
old=mx.load(str(lab/'classifier-features-v1/features.npz'))['logits'][-len(manifest['inputs']):]
current=mx.stack(logits)[-len(manifest['inputs']):]
same=(mx.argmax(old,axis=1)==mx.argmax(current,axis=1)).sum();mx.eval(same)
assert int(same.item())==len(manifest['inputs'])
write_new_json(out/'completion.json',{'complete':True,'rows':len(rows),'training':len(manifest['training_inputs']),'development':len(manifest['inputs']),
    'elapsed_s':round(sum(times),2),'exact_native_reconstruction':maximum_reconstruction_error==0,'maximum_reconstruction_error':maximum_reconstruction_error,
    'single_token_reconstruction_category_agreement':reconstructed_agreement,'single_token_reconstruction_count':len(rows),'rounding_note':'Quantized batched and single-token matrix kernels can differ; final adapter predictions must also be verified in the full native application path.','old_development_label_equivalence':int(same.item()),'features_sha256':hashlib.sha256((out/'features.npz').read_bytes()).hexdigest()})
print(json.dumps({'complete':True,'elapsed_s':round(sum(times),2),'native_equivalence':int(same.item())}),flush=True)
