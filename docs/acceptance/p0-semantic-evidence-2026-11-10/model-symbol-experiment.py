"""Development-only constrained category scoring; no editorial answers are read."""
import copy,hashlib,json,sys,time,string
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import RUBRIC,prepare_request,prediction_record,write_new_json
import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache

lab=ROOT/'_pipeline/semantic-lab'; out=lab/'development-v9-symbol.jsonl'
themes={s['slug']:s for s in read_yaml(ROOT/'_scripts/themes.yaml')['themes']}
names=[*themes,'skip']; numbers={slug:(string.ascii_uppercase+string.ascii_lowercase)[i] for i,slug in enumerate(names)}
definitions=[]
for slug,spec in themes.items():
 definitions.append(f'{numbers[slug]} ({spec["display_name"]}): {spec["definition"]} Exclude: {spec.get("excludes", "")} {spec.get("primary_boundary", "")}')
definitions.append(f'{numbers["skip"]} (Non-event): No standalone change, as defined above.')
examples=read_yaml(ROOT/'_scripts/theme_examples.yaml')['examples']
policy=RUBRIC.split('Return a JSON array',1)[0]+'\nChoose exactly one letter-coded category below. Return ONLY its single letter, preserving case, without explanation or punctuation.\n'+'\n'.join(definitions)
policy+='\nSynthetic examples, not archive evidence:\n'+'\n'.join(json.dumps({'text':e['text'],'category':numbers[e['theme']]},ensure_ascii=False) for e in examples)
sample_path=ROOT/'docs/acceptance/p0-semantic-evidence-2026-11-10/confirmatory-sample.json'
cases=json.loads(sample_path.read_text())['cases']
releases_path=ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json'
releases={r['release_id']:r for r in json.loads(releases_path.read_text())['releases']}
requests=[{'id':i,**prepare_request(c['card'],releases[c['card']['source_release']])} for i,c in enumerate(cases)]
identity={'name':'mlx-community/Qwen3.5-9B-4bit','revision':'8b2b98c00a6b4d291155e4890773ca8f769aee53','runtime':'mlx-lm 0.32.2; mlx 0.32.4; one input per request; maximum-logit choice over 31 one-token symbolic labels'}
write_new_json(out.with_suffix('.manifest.json'),{'purpose':'development','policy':policy,'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':requests,'model':identity,'label_mapping':numbers,'input_file_sha256':hashlib.sha256(sample_path.read_bytes()).hexdigest(),'release_file_sha256':hashlib.sha256(releases_path.read_bytes()).hexdigest(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'dry_run':False})
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
def template(content):
 return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
prompts=[template(json.dumps(r['input'],ensure_ascii=False)) for r in requests]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,token in enumerate(sentinel):
 if not all(i<len(p) and p[i]==token for p in prompts):break
 prefix.append(token)
label_tokens=[tok.encode(numbers[name],add_special_tokens=False) for name in names]
assert all(len(t)==1 for t in label_tokens) and len(set(t[0] for t in label_tokens))==len(names)
label_ids=mx.array([t[0] for t in label_tokens])
cache=make_prompt_cache(model)
for off in range(0,len(prefix),256):
 model(mx.array(prefix[off:off+256])[None],cache=cache);mx.eval([c.state for c in cache])
print(json.dumps({'prefix_tokens':len(prefix),'category_count':len(names)}),flush=True)
with out.open('x') as output:
 for r,prompt in zip(requests,prompts):
  start=time.monotonic();result={'theme':'skip','reason':'Source contains only non-event markup or instructions.'};scores=[]
  if not r['preclassified']:
   active_cache=copy.deepcopy(cache);suffix=prompt[len(prefix):]
   for off in range(0,len(suffix),256):
    logits=model(mx.array(suffix[off:off+256])[None],cache=active_cache);mx.eval(logits,[c.state for c in active_cache])
   candidates=logits[0,-1,label_ids];probs=mx.softmax(candidates);mx.eval(probs)
   scores=probs.tolist();choice=max(range(len(scores)),key=lambda i:scores[i])
   result={'theme':names[choice],'reason':'Selected from the fixed vocabulary by the frozen model; automated candidate only.'}
  row={'ids':[r['id']],'predictions':[prediction_record(r,result,policy,identity)],'conditional_category_probabilities':scores,'elapsed_s':round(time.monotonic()-start,2)}
  output.write(json.dumps(row,ensure_ascii=False)+'\n');output.flush()
  print(json.dumps({'id':r['id'],'elapsed_s':row['elapsed_s']}),flush=True)
  mx.clear_cache()
