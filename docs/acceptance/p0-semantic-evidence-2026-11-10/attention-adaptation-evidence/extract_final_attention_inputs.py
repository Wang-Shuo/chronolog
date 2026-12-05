"""Cache the frozen inputs and KV history of the final attention block.

Only its query/output projections and MLP may later adapt. Keys, values, and
all preceding layers stay frozen, so these caches remain valid during training.
The entire input is retained, with a shared policy prefix stored once.
"""
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import write_new_json
lab=ROOT/'_pipeline/semantic-lab';source=lab/'expanded-training-v1';out=lab/'attention-inputs-v1'
assert not out.exists();(out/'rows').mkdir(parents=True)
manifest=json.loads((source/'manifest.json').read_text());rows=[*manifest['training_inputs'],*manifest['inputs']]
write_new_json(out/'manifest.json',{**manifest,
    'feature':'Final-block last-token residual input, fixed attention keys and values for every preceding token, and native category scores. Full evidence retained.',
    'trainable_boundary':'Only final-block q_proj, o_proj and three MLP projections may adapt. All k_proj, v_proj, attention normalizations, rotary position functions, and preceding layers stay fixed.',
    'input_manifest_sha256':hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
    'extraction_runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})

import mlx.core as mx
import mlx.nn as nn
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache,KVCache
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
last=model.language_model.model.layers[-1];assert not last.is_linear
captured={}
class CaptureDecoder(nn.Module):
    def __init__(self,inner):super().__init__();self.inner=inner
    @property
    def is_linear(self):return self.inner.is_linear
    def __call__(self,x,mask=None,cache=None):
        captured['input']=x[:,-1:]
        return self.inner(x,mask,cache)
model.language_model.model.layers[-1]=CaptureDecoder(last)
def template(content):
    return tok.apply_chat_template([{'role':'system','content':manifest['policy']},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in rows]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,t in enumerate(sentinel):
    if not all(i<len(p) and p[i]==t for p in prompts):break
    prefix.append(t)
names=list(manifest['label_mapping']);token_ids=[tok.encode(manifest['label_mapping'][n],add_special_tokens=False) for n in names]
assert all(len(t)==1 for t in token_ids)
label_ids=mx.array([t[0] for t in token_ids]);cache=make_prompt_cache(model)
def forward(tokens,active):
    for off in range(0,len(tokens),256):
        state=model.model(mx.array(tokens[off:off+256])[None],cache=active)
        mx.eval(state,[c.state for c in active],captured['input'])
    return state[0,-1]
forward(prefix,cache);prefix_keys,prefix_values=cache[-1].keys_and_values()
mx.savez(str(out/'prefix.npz'),keys=prefix_keys,values=prefix_values)
print(json.dumps({'rows':len(rows),'prefix_tokens':len(prefix),'maximum_prompt_tokens':max(map(len,prompts))}),flush=True)
metadata=[];scores=[];same=0;start=time.monotonic();maximum_error=0
for i,(row,prompt) in enumerate(zip(rows,prompts)):
    active=copy.deepcopy(cache)
    state=forward(prompt[len(prefix):],active);last_input=captured['input']
    native=model.language_model.lm_head(state[None])[0,label_ids]
    keys,values=active[-1].keys_and_values()
    assert active[-1].offset==len(prompt)
    prior_keys=keys[:,:,:-1];prior_values=values[:,:,:-1]
    one_token=KVCache();one_token.state=(prior_keys,prior_values,len(prompt)-1)
    replay=model.language_model.model.norm(last(last_input,cache=one_token))[0,-1]
    replay_scores=model.language_model.lm_head(replay[None])[0,label_ids]
    error=mx.max(mx.abs(replay.astype(mx.float32)-state.astype(mx.float32)))
    match=mx.argmax(native)==mx.argmax(replay_scores);mx.eval(native,replay_scores,error,match)
    same+=int(match.item());maximum_error=max(maximum_error,float(error.item()));scores.append(native.astype(mx.float32))
    path=out/'rows'/f'{i:04d}.npz'
    mx.savez(str(path),last_input=last_input,keys=prior_keys[:,:,len(prefix):],values=prior_values[:,:,len(prefix):],native_scores=native.astype(mx.float32))
    metadata.append({'index':i,'card_id':row['card_id'],'full_prompt_tokens':len(prompt),'cached_prefix_tokens':len(prefix),'cached_suffix_tokens':len(prompt)-len(prefix)-1,
                     'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'baseline_replay_same_category':bool(match.item())})
    if i%20==0 or i+1==len(rows):print(json.dumps({'completed':i+1,'rows':len(rows),'elapsed_s':round(time.monotonic()-start,2),'same_categories':same}),flush=True)
    del active,one_token;mx.clear_cache()
old=mx.load(str(lab/'classifier-features-v1/features.npz'))['logits'][-len(manifest['inputs']):]
new=mx.stack(scores)[-len(manifest['inputs']):];equivalent=(mx.argmax(old,axis=1)==mx.argmax(new,axis=1)).sum();mx.eval(equivalent)
assert int(equivalent.item())==len(manifest['inputs'])
write_new_json(out/'completion.json',{'complete':True,'rows':len(rows),'elapsed_s':round(time.monotonic()-start,2),'old_development_native_equivalence':int(equivalent.item()),
    'last_token_replay_category_agreement':same,'maximum_hidden_rounding_difference':maximum_error,
    'prefix_sha256':hashlib.sha256((out/'prefix.npz').read_bytes()).hexdigest(),'row_files':metadata})
print(json.dumps({'complete':True,'rows':len(rows),'same_categories':same,'bytes':sum(r['bytes'] for r in metadata),'elapsed_s':round(time.monotonic()-start,2)}),flush=True)
