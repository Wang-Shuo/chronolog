"""Allow a single record's reasoning to finish before constrained selection.

Unlike the previous 256-token probe, an unfinished reasoning sequence yields
no prediction and stops the pilot. Private reasoning is not persisted.
"""
import argparse
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prediction_record,write_new_json
lab=ROOT/'_pipeline/semantic-lab'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--limit',type=int,default=10)
args=parser.parse_args();assert 1<=args.limit<=90
assert not args.output.exists() and not args.output.with_suffix('.manifest.json').exists()
base=json.loads((lab/'development-v9-symbol.manifest.json').read_text())
weights=json.loads((lab/'classifier-features-v1/manifest.json').read_text())
policy=base['policy']+'\nOnly one record is being classified. Keep private reasoning brief; do not recite the taxonomy or teaching examples. End reasoning when the primary changed object and event boundary are settled.\n'
requests=base['inputs'][:args.limit];names=list(base['label_mapping'])
identity={**base['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; one record per request; reasoning must finish before constrained class selection',
          'decoding':{'reasoning_budget':4096,'temperature':0.6,'top_p':0.95,'top_k':20,'presence_penalty':0,'seed':20261111,
                      'unfinished':'no prediction; stop the run','final':'maximum logit over allowed one-token labels'}}
write_new_json(args.output.with_suffix('.manifest.json'),{'purpose':'development','policy':policy,'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),
    'inputs':requests,'model':identity,'label_mapping':base['label_mapping'],'input_file_sha256':base['input_file_sha256'],'release_file_sha256':base['release_file_sha256'],
    'model_files_sha256':weights['model_files_sha256'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'dry_run':False,
    'pilot_rule':'If the first 10 inputs all yield valid outputs and at least 8 agree with old development labels, a separately frozen complete development run may follow. Pilot accuracy uses the full 90-case denominator and is incomplete.'})

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
from mlx_lm.sample_utils import make_sampler
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
def template(content):return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=True)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in requests];sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,t in enumerate(sentinel):
    if not all(i<len(p) and p[i]==t for p in prompts):break
    prefix.append(t)
codes=[tok.encode(base['label_mapping'][n],add_special_tokens=False) for n in names];assert all(len(c)==1 for c in codes)
label_ids=mx.array([c[0] for c in codes]);end_think=tok.encode('</think>',add_special_tokens=False);assert len(end_think)==1
closing=tok.encode('</think>\n\n',add_special_tokens=False);sampler=make_sampler(temp=0.6,top_p=0.95,top_k=20)
def forward(tokens,cache):
    for off in range(0,len(tokens),256):
        state=model.model(mx.array(tokens[off:off+256])[None],cache=cache)
        mx.eval(state,[c.state for c in cache])
    return model.language_model.lm_head(state[:,-1])[0]
common=make_prompt_cache(model);forward(prefix,common)
print(json.dumps({'requests':len(requests),'reasoning_budget':4096,'shared_prefix':len(prefix)}),flush=True)
with args.output.open('x') as output:
    for request,prompt in zip(requests,prompts):
        began=time.monotonic();thought=[];stop='preclassified';prob=[]
        if request['preclassified']:
            theme='skip'
        else:
            mx.random.seed(20261111+request['id']);cache=copy.deepcopy(common);logits=forward(prompt[len(prefix):],cache);stop='budget'
            for _ in range(4096):
                token=int(sampler((logits-mx.logsumexp(logits))[None]).item())
                if token==end_think[0]:stop='model_finished';break
                if token in tok.eos_token_ids:stop='unexpected_eos';break
                thought.append(token);logits=forward([token],cache)
            if stop=='model_finished':
                logits=forward(closing,cache);p=mx.softmax(logits[label_ids]);mx.eval(p);prob=p.tolist()
                theme=names[max(range(len(prob)),key=lambda j:prob[j])]
            else:theme=None
        row={'ids':[request['id']],'reasoning_tokens':len(thought),'reasoning_sha256':hashlib.sha256(json.dumps(thought).encode()).hexdigest(),
             'reasoning_stop':stop,'elapsed_s':round(time.monotonic()-began,3),'conditional_category_probabilities':prob}
        if theme is None:
            row['validation_error']='Reasoning did not finish; no forced answer or truncated-evidence classification was accepted.'
        else:
            result={'theme':theme,'reason':'Completed single-record evidence reasoning followed by fixed-vocabulary selection; automated candidate only.'}
            row['predictions']=[prediction_record(request,result,policy,identity)]
        output.write(json.dumps(row,ensure_ascii=False)+'\n');output.flush()
        print(json.dumps({k:row[k] for k in ['ids','reasoning_tokens','reasoning_stop','elapsed_s']}),flush=True)
        mx.clear_cache()
        if theme is None:break
