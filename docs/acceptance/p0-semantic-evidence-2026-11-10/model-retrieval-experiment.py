"""Development-only BM25 exemplar retrieval with disjoint source-bound reviews.

The old 90-case sample and exact quotation duplicates are excluded from examples.
No expected test labels are loaded. This does not confer editorial review status.
"""
import collections
import copy
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import prepare_request,prediction_record,write_new_json
from _scripts.semantic_review import load_semantic_reviews,source_fingerprint

lab=ROOT/'_pipeline/semantic-lab'; out=lab/'development-v11-retrieval.jsonl'
assert not out.exists() and not out.with_suffix('.manifest.json').exists()
baseline=json.loads((lab/'development-v9-symbol.manifest.json').read_text())
themes={s['slug']:s for s in read_yaml(ROOT/'_scripts/themes.yaml')['themes']}
codes=baseline['label_mapping']; names=list(codes)
policy=baseline['policy']+'\nAdditional reviewed examples may accompany a query. They illustrate category boundaries; they do not imply the new record has the same category. Decide using the query evidence only. Classify only the query, never the examples.\n'
sample_path=ROOT/'docs/acceptance/p0-semantic-evidence-2026-11-10/confirmatory-sample.json'
cases=json.loads(sample_path.read_text())['cases']
releases_path=ROOT/'_pipeline/p0-refresh-20261110-r6-labels/03-merged/releases.json'
releases={r['release_id']:r for r in json.loads(releases_path.read_text())['releases']}
requests=[{'id':i,**prepare_request(c['card'],releases[c['card']['source_release']])} for i,c in enumerate(cases)]
reviews=load_semantic_reviews(ROOT,themes)
cards=json.loads((ROOT/'_pipeline/p0-20261110/before-cards.json').read_text())
excluded_ids={r['card_id'] for r in requests}
def quote_key(request):
    return re.sub(r'\W+',' ', ' '.join(request['input']['evidence'])).lower().strip()
excluded_quotes={quote_key(r) for r in requests}
examples=[]
for card in cards:
    review=reviews.get(card['card_id'])
    if not review or card['card_id'] in excluded_ids or card.get('kind')=='digest':
        continue
    assert source_fingerprint(card)==review['source_sha256']
    request=prepare_request(card,releases[card['source_release']])
    if quote_key(request) in excluded_quotes or len(json.dumps(request['input'],ensure_ascii=False))>1600:
        continue
    examples.append({'card_id':card['card_id'],'source_sha256':request['source_sha256'],'input':request['input'],
                     'category':codes[review['theme']],'theme':review['theme'],'rationale':review['rationale']})
examples.sort(key=lambda e:e['card_id'])
stop=set('a an the this that these those of for from to on in by and or with now new is are was were be been as at it its our your you can has have had all only also more we they then than into just each not no will so'.split())
def words(inputs):
    text=inputs['title']+' '+' '.join(inputs['evidence'])
    return [w for w in re.findall(r'[a-z][a-z0-9_-]*',text.lower()) if w not in stop]
docs=[collections.Counter(words(e['input'])) for e in examples]
lengths=[sum(d.values()) for d in docs]; avg=sum(lengths)/len(lengths)
df=collections.Counter(w for d in docs for w in d)
idf={w:math.log(1+(len(docs)-n+0.5)/(n+0.5)) for w,n in df.items()}
def retrieve(request):
    query=set(words(request['input']))
    scores=[]
    for i,(doc,n) in enumerate(zip(docs,lengths)):
        score=sum(idf.get(w,0)*doc[w]*2.5/(doc[w]+1.5*(0.25+0.75*n/avg)) for w in query if w in doc)
        scores.append((score,i))
    return [i for score,i in sorted(scores,key=lambda v:(-v[0],v[1]))[:5] if score>0]
retrieved=[retrieve(r) for r in requests]
identity={**baseline['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; one query per request; BM25 top-5 disjoint reviewed exemplars; maximum-logit class token'}
write_new_json(out.with_suffix('.manifest.json'),{
    'purpose':'development','policy':policy,'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),
    'inputs':requests,'model':identity,'label_mapping':codes,'input_file_sha256':hashlib.sha256(sample_path.read_bytes()).hexdigest(),
    'release_file_sha256':hashlib.sha256(releases_path.read_bytes()).hexdigest(),
    'examples':examples,'retrieved_example_indices':retrieved,'excluded_test_ids':sorted(excluded_ids),
    'retrieval':{'algorithm':'BM25','k1':1.5,'b':0.75,'top_k':5,'max_example_chars':1600,'skip_exact_quote_duplicates':True},
    'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'_scripts/semantic_model.py',ROOT/'_scripts/semantic_text.py',ROOT/'_scripts/semantic_reviews.yaml']},
    'model_files_sha256':json.loads((lab/'development-v7-single.manifest.json').read_text())['model_files_sha256'],'dry_run':False,
})

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
def template(content):
    return tok.apply_chat_template([{'role':'system','content':policy},{'role':'user','content':content}],tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
def content(request,indices):
    return json.dumps({'reviewed_examples':[{'input':examples[i]['input'],'reason':examples[i]['rationale'],'category':examples[i]['category']} for i in indices],'query':request['input']},ensure_ascii=False)
prompts=[template(content(r,indices)) for r,indices in zip(requests,retrieved)]
sentinel=template('CHRONOLOG_POLICY_CACHE_BOUNDARY');prefix=[]
for i,token in enumerate(sentinel):
    if not all(i<len(p) and p[i]==token for p in prompts):break
    prefix.append(token)
label_tokens=[tok.encode(codes[n],add_special_tokens=False) for n in names]
assert all(len(t)==1 for t in label_tokens) and len(set(t[0] for t in label_tokens))==len(names)
label_ids=mx.array([t[0] for t in label_tokens])
cache=make_prompt_cache(model)
def forward(tokens,active_cache):
    for off in range(0,len(tokens),256):
        logits=model(mx.array(tokens[off:off+256])[None],cache=active_cache);mx.eval(logits,[c.state for c in active_cache])
    return logits[0,-1]
forward(prefix,cache)
print(json.dumps({'shared_policy_tokens':len(prefix),'requests':len(requests),'example_count':len(examples),'example_theme_counts':dict(collections.Counter(e['theme'] for e in examples))}),flush=True)
with out.open('x') as output:
    for request,prompt,indices in zip(requests,prompts,retrieved):
        start=time.monotonic();scores=[]
        result={'theme':'skip','reason':'Source contains only non-event markup or instructions.'}
        if not request['preclassified']:
            logits=forward(prompt[len(prefix):],copy.deepcopy(cache));probs=mx.softmax(logits[label_ids]);mx.eval(probs);scores=probs.tolist()
            result={'theme':names[max(range(len(scores)),key=scores.__getitem__)],'reason':'Fixed-vocabulary model selection with disjoint reviewed examples; automated candidate only.'}
        row={'ids':[request['id']],'predictions':[prediction_record(request,result,policy,identity)],'conditional_category_probabilities':scores,
             'retrieved_card_ids':[examples[i]['card_id'] for i in indices],'elapsed_s':round(time.monotonic()-start,2)}
        output.write(json.dumps(row,ensure_ascii=False)+'\n');output.flush()
        print(json.dumps({'id':request['id'],'elapsed_s':row['elapsed_s']}),flush=True);mx.clear_cache()
