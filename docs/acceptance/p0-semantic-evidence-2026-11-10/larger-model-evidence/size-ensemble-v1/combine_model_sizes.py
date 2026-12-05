"""Predeclared old-validation-only probability pool of native 9B and original3 27B."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from _scripts.semantic_candidates import classification_contract
from _scripts.semantic_model import prediction_record,write_new_json

LAB=ROOT/'_pipeline/semantic-lab'
OUT=LAB/'size-ensemble-v1'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
plan=json.loads((OUT/'protocol.json').read_text())
freeze=json.loads((OUT/'inference-freeze.json').read_text())
assert freeze['runner_sha256']==sha(Path(__file__))
assert freeze['protocol_sha256']==sha(OUT/'protocol.json')
for relative,expected in plan['artifacts_sha256'].items():
    assert sha(LAB/relative)==expected,relative
base=json.loads((LAB/'classifier-features-v3/manifest.json').read_text())
training=base['training_inputs']; names=list(base['label_mapping'])
valid=set(base['validation_ids'])
indices=[i for i,row in enumerate(training) if row['card_id'] in valid]
assert len(indices)==133
native=np.load(LAB/'classifier-features-v3/features.npz')['logits'].astype(np.float64)
assert native.shape==(len(training)+90,len(names))
native=np.exp(native-native.max(axis=1,keepdims=True))
native/=native.sum(axis=1,keepdims=True)
pre=set(json.loads((LAB/'final-mlp-lora-v1/training-manifest.json').read_text())['preclassified_skip_ids'])
for i,row in enumerate([*training,*base['inputs']]):
    if row['card_id'] in pre:
        native[i]=np.array([float(name=='skip') for name in names])

def read_component(path):
    manifest=json.loads(path.with_suffix('.manifest.json').read_text())
    assert manifest['policy']==base['policy'] and manifest['label_mapping']==base['label_mapping']
    result={}
    requests={row['card_id']:row for row in manifest['inputs']}
    for line in path.read_text().splitlines():
        batch=json.loads(line);assert len(batch['predictions'])==1
        record=batch['predictions'][0];cid=record['card_id']
        assert cid in requests and cid not in result
        assert all(record[key]==requests[cid][key] for key in ('input_sha256','source_sha256'))
        p=batch['conditional_category_probabilities']
        if not p:
            assert cid in pre and record['theme']=='skip'
            p=[float(name=='skip') for name in names]
        value=np.asarray(p,dtype=np.float64)
        assert value.shape==(31,) and np.isfinite(value).all() and np.isclose(value.sum(),1)
        result[cid]=value
    assert set(result)==set(requests)
    return manifest,result

valid_manifest,component=read_component(LAB/'validation-v31-layerwise.jsonl')
assert set(component)==valid
secondary=np.stack([component[training[i]['card_id']] for i in indices])
targets=np.array([names.index(training[i]['theme']) for i in indices])
results=[]
for weight in plan['weights_on_original27B']:
    values=(1-weight)*native[indices]+weight*secondary
    results.append({'weight':weight,'correct':int((values.argmax(axis=1)==targets).sum()),
        'count':133,'nll':float(-np.log(np.maximum(values[np.arange(133),targets],1e-30)).mean())})
chosen=min(results,key=lambda row:(-row['correct'],row['nll'],-row['weight']))
gate=chosen['correct']>92
write_new_json(OUT/'validation-results.json',{'configurations':results,'chosen':chosen,
    'expansion_gate_passed':gate,'original_labels_changed':False,'independent_acceptance':False})
print(json.dumps({'chosen':chosen,'expansion_gate_passed':gate}),flush=True)
if not gate:
    raise SystemExit(0)

old_manifest,old_component=read_component(LAB/'development-v31-layerwise.jsonl')
weight=chosen['weight']
identity={'name':'Qwen3.5 9B4bit and original3 27B frozen probability pool',
    'revision':sha(OUT/'inference-freeze.json'),
    'runtime':'Two complete native model outputs; fixed global probability weight selected on old133 grouped validation only',
    'original27B_weight':weight,'component_models':[base['model'],old_manifest['model']]}
policy=base['policy']+'\nPost-inference decision: fixed linear pool, weight '+str(weight)+' on original3 27B and remaining weight on 9B4bit. Preserve deterministic non-events; no calibrated confidence claim.'
path=LAB/'development-v33-size-ensemble.jsonl'
manifest={'purpose':'development','split':'development','policy':policy,
    'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':old_manifest['inputs'],
    'model':identity,'label_mapping':base['label_mapping'],'classification_contract_sha256':classification_contract(ROOT),
    'input_file_sha256':base['input_file_sha256'],'release_file_sha256':base['release_file_sha256'],
    'model_files_sha256':{**{'9B/'+k:v for k,v in base['model_files_sha256'].items()},
                          **{'27B/'+k:v for k,v in old_manifest['model_files_sha256'].items()}},
    'runner_sha256':sha(Path(__file__)),'ensemble_protocol_sha256':sha(OUT/'protocol.json'),'dry_run':False}
write_new_json(path.with_suffix('.manifest.json'),manifest)
native_index={row['card_id']:len(training)+i for i,row in enumerate(base['inputs'])}
with path.open('x') as output:
    for row in old_manifest['inputs']:
        cid=row['card_id']
        native_row=base['inputs'][native_index[cid]-len(training)]
        assert all(row[key]==native_row[key] for key in ('input_sha256','source_sha256','input'))
        p=(1-weight)*native[native_index[cid]]+weight*old_component[cid]
        theme='skip' if row['preclassified'] else names[int(p.argmax())]
        result={'theme':theme,'reason':'Frozen global probability pool; automated candidate only.'}
        output.write(json.dumps({'ids':[row['id']],'predictions':[prediction_record(row,result,policy,identity)],
            'conditional_category_probabilities':p.tolist()},ensure_ascii=False)+'\n')
write_new_json(path.with_suffix('.completion.json'),{'complete':True,'requested':90,'valid_predictions':90})
