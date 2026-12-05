"""Freeze independent model features for supervised classifier adaptation.

Only existing reviewed records and synthetic examples supply training labels.
The old 90-case development sample supplies no labels to this script.
"""
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import fingerprint,write_new_json

lab=ROOT/'_pipeline/semantic-lab'
out=lab/'classifier-features-v1'
assert not out.exists();out.mkdir()
baseline=json.loads((lab/'development-v9-symbol.manifest.json').read_text())
retrieval=json.loads((lab/'development-v11-retrieval.manifest.json').read_text())
cards={c['card_id']:c for c in json.loads((ROOT/'_pipeline/p0-20261110/before-cards.json').read_text())}
names=list(baseline['label_mapping']);codes=baseline['label_mapping'];policy=baseline['policy']
training=[{'card_id':e['card_id'],'source_sha256':e['source_sha256'],'input_sha256':fingerprint(e['input']),
           'input':e['input'],'theme':e['theme'],'group':cards[e['card_id']]['source_release'],'kind':'reviewed-archive'} for e in retrieval['examples']]
for i,e in enumerate(read_yaml(ROOT/'_scripts/theme_examples.yaml')['examples']):
    inputs={'product':'Synthetic teaching example','title':e['text'],'release_context':'Synthetic changelog example, not archive evidence','evidence':[e['text']]}
    training.append({'card_id':f'synthetic-{i}','input_sha256':fingerprint(inputs),'input':inputs,'theme':e['theme'],'group':f'synthetic-{i}','kind':'synthetic'})
requests=baseline['inputs']
assert not ({r['card_id'] for r in requests}&{r['card_id'] for r in training})
assert all(r['theme'] in names for r in training)
rows=[*training,*requests]
manifest={
    'purpose':'development feature extraction only; no publication changes',
    'policy':policy,'policy_sha256':baseline['policy_sha256'],'label_mapping':codes,
    'training_inputs':training,'inputs':requests,'model':baseline['model'],
    'input_file_sha256':baseline['input_file_sha256'],'release_file_sha256':baseline['release_file_sha256'],
    'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'model_files_sha256':retrieval['model_files_sha256'],
    'feature':'Final normalized hidden state at the answer position, plus native model logits at the 31 class tokens. One independent cache per record.',
    'split_rule':'Validation is SHA256(classifier-probe-v1|source_release) modulo 5 == 0 among reviewed archive examples; all synthetic examples train only.',
}
write_new_json(out/'manifest.json',manifest)

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
def template(content):
    return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in rows]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,token in enumerate(sentinel):
    if not all(i<len(p) and p[i]==token for p in prompts):break
    prefix.append(token)
labels=[tok.encode(codes[n],add_special_tokens=False) for n in names]
assert all(len(t)==1 for t in labels) and len(set(t[0] for t in labels))==len(names)
label_ids=mx.array([t[0] for t in labels]);cache=make_prompt_cache(model)
def forward(tokens,active_cache):
    for off in range(0,len(tokens),256):
        states=model.model(mx.array(tokens[off:off+256])[None],cache=active_cache)
        mx.eval(states,[c.state for c in active_cache])
    return states[0,-1]
forward(prefix,cache)
print(json.dumps({'training':len(training),'development':len(requests),'shared_policy_tokens':len(prefix)}),flush=True)
features=[];base_logits=[];times=[]
for i,(row,prompt) in enumerate(zip(rows,prompts)):
    start=time.monotonic()
    state=forward(prompt[len(prefix):],copy.deepcopy(cache))
    logits=model.language_model.lm_head(state[None])[0,label_ids]
    state=state.astype(mx.float32);logits=logits.astype(mx.float32)
    mx.eval(state,logits)
    features.append(state);base_logits.append(logits);times.append(round(time.monotonic()-start,3))
    if i%10==0 or i+1==len(rows):print(json.dumps({'completed':i+1,'total':len(rows),'last_elapsed_s':times[-1]}),flush=True)
    mx.clear_cache()
mx.savez(str(out/'features.npz'),hidden=mx.stack(features),logits=mx.stack(base_logits))
write_new_json(out/'completion.json',{'rows':len(rows),'training':len(training),'development':len(requests),'elapsed_s':sum(times),
    'features_sha256':hashlib.sha256((out/'features.npz').read_bytes()).hexdigest(),'complete':True})
print(json.dumps({'complete':True,'elapsed_s':sum(times),'feature_shape':[len(rows),features[0].shape[0]]}),flush=True)
