"""Verify an adapter through the complete native, single-record model path."""
import argparse
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prepare_request,prediction_record,write_new_json
lab=ROOT/'_pipeline/semantic-lab'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--group',choices=['validation','development'],required=True)
args=parser.parse_args()
source=lab/'attention-inputs-v1';adapter=lab/'final-attention-lora-v1'
base=json.loads((source/'manifest.json').read_text())
if args.group=='validation':
    adapter=adapter/'validation-adapter'
    cards={r['card_id']:r for r in json.loads((ROOT/'_pipeline/p0-20261110/before-cards.json').read_text())}
    releases={r['release_id']:r for r in json.loads((ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json').read_text())['releases']}
    requests=[]
    for card_id in base['validation_ids']:
        card=cards[card_id]
        requests.append({'id':len(requests),**prepare_request(card,releases[card['source_release']])})
else:
    requests=base['inputs']
out=lab/('development-v17-final-attention-lora-native.jsonl' if args.group=='development' else 'validation-v16-final-attention-lora-native.jsonl')
assert not out.exists() and not out.with_suffix('.manifest.json').exists()
identity={**base['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; native full model with final attention query/output and MLP LoRA; one input per independent cache',
          'adapter_sha256':hashlib.sha256((adapter/'adapters.safetensors').read_bytes()).hexdigest(),
          'adapter_config_sha256':hashlib.sha256((adapter/'adapter_config.json').read_bytes()).hexdigest()}
write_new_json(out.with_suffix('.manifest.json'),{'purpose':'development','group':args.group,'policy':base['policy'],'policy_sha256':base['policy_sha256'],
    'inputs':requests,'model':identity,'label_mapping':base['label_mapping'],'input_file_sha256':base['input_file_sha256'],
    'release_file_sha256':base['release_file_sha256'],'model_files_sha256':base['model_files_sha256'],
    'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'dry_run':False})

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),adapter_path=str(adapter),tokenizer_config={'local_files_only':True})
policy=base['policy'];names=list(base['label_mapping'])
def template(content):
    return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in requests]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,t in enumerate(sentinel):
    if not all(i<len(p) and p[i]==t for p in prompts):break
    prefix.append(t)
label_tokens=[tok.encode(base['label_mapping'][n],add_special_tokens=False) for n in names]
assert all(len(t)==1 for t in label_tokens)
label_ids=mx.array([t[0] for t in label_tokens]);cache=make_prompt_cache(model)
def forward(tokens,active_cache):
    for off in range(0,len(tokens),256):
        state=model.model(mx.array(tokens[off:off+256])[None],cache=active_cache)
        mx.eval(state,[c.state for c in active_cache])
    return model.language_model.lm_head(state[:,-1])
forward(prefix,cache)
print(json.dumps({'group':args.group,'requests':len(requests),'prefix_tokens':len(prefix)}),flush=True)
with out.open('x') as output:
    for r,prompt in zip(requests,prompts):
        start=time.monotonic();prob=[]
        if r['preclassified']:
            theme='skip'
        else:
            logits=forward(prompt[len(prefix):],copy.deepcopy(cache))[0,label_ids]
            p=mx.softmax(logits);mx.eval(p);prob=p.tolist();theme=names[max(range(len(prob)),key=lambda j:prob[j])]
        result={'theme':theme,'reason':'Frozen native model with a disjointly trained final-attention adapter; automated candidate only.'}
        output.write(json.dumps({'ids':[r['id']],'predictions':[prediction_record(r,result,policy,identity)],'conditional_category_probabilities':prob,'elapsed_s':round(time.monotonic()-start,3)},ensure_ascii=False)+'\n');output.flush()
        if r['id']%20==0 or r['id']+1==len(requests):print(json.dumps({'completed':r['id']+1,'requests':len(requests)}),flush=True)
        mx.clear_cache()
print(json.dumps({'complete':True,'requests':len(requests),'group':args.group}),flush=True)
