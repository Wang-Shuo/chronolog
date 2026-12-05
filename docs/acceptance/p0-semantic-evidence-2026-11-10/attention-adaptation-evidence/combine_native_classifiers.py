"""Select one global ensemble weight on grouped validation, not the old 90."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prediction_record,write_new_json
lab=ROOT/'_pipeline/semantic-lab';out=lab/'native-ensemble-v1';predictions=lab/'development-v19-probability-ensemble.jsonl'
assert not out.exists() and not predictions.exists();out.mkdir()
manifest=json.loads((lab/'classifier-features-v3/manifest.json').read_text())
training=manifest['training_inputs'];requests=manifest['inputs'];names=list(manifest['label_mapping']);n=len(training)
validation=[i for i,r in enumerate(training) if r['card_id'] in set(manifest['validation_ids'])]
config={'weights':[0.0,0.25,0.5,0.75,1.0],'meaning':'weight on the final-attention adapter; remaining weight on the unadapted model',
        'selection':'highest grouped-validation exact agreement, then lowest NLL, then lower adapter weight',
        'calibration':'A linear pool of conditional category probabilities, not calibrated confidence.',
        'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
write_new_json(out/'protocol.json',config)
def read_predictions(path):
    result={}
    for line in path.read_text().splitlines():
        row=json.loads(line);assert len(row['predictions'])==1
        pred=row['predictions'][0];assert pred['card_id'] not in result
        p=row['conditional_category_probabilities']
        if not p:
            assert pred['theme']=='skip';p=[float(name=='skip') for name in names]
        assert len(p)==len(names)
        result[pred['card_id']]=(np.array(p,dtype=np.float64),pred)
    return result
validation_path=lab/'validation-v16-final-attention-lora-native.jsonl'
development_path=lab/'development-v17-final-attention-lora-native.jsonl'
adapt_validation=read_predictions(validation_path);adapt_development=read_predictions(development_path)
assert set(adapt_validation)==set(manifest['validation_ids'])
assert set(adapt_development)=={r['card_id'] for r in requests}
native=np.load(lab/'classifier-features-v3/features.npz')['logits'].astype(np.float64)
native-=native.max(axis=1,keepdims=True);native=np.exp(native);native/=native.sum(axis=1,keepdims=True)
assert native.shape==(n+len(requests),len(names))
indices=np.array(validation);targets=np.array([names.index(training[i]['theme']) for i in validation])
adapt=np.stack([adapt_validation[training[i]['card_id']][0] for i in validation])
pre=json.loads((lab/'final-mlp-lora-v1/training-manifest.json').read_text())['preclassified_skip_ids'];pre=set(pre)
for i,r in enumerate([*training,*requests]):
    if r['card_id'] in pre:
        native[i]=np.array([float(name=='skip') for name in names])
results=[]
for weight in config['weights']:
    combined=(1-weight)*native[indices]+weight*adapt
    correct=int((combined.argmax(axis=1)==targets).sum())
    nll=float(-np.log(np.maximum(combined[np.arange(len(targets)),targets],1e-30)).mean())
    results.append({'weight':weight,'correct':correct,'count':len(targets),'nll':nll})
chosen=min(results,key=lambda r:(-r['correct'],r['nll'],r['weight']))
write_new_json(out/'validation-results.json',{'configurations':results,'chosen':chosen})
identity={**manifest['model'],'name':'Qwen3.5-9B-4bit and final-attention-adapter probability ensemble',
    'runtime':'native complete inference for both components; one global weight chosen only on disjoint release-group validation',
    'adapter_weight':chosen['weight'],'adapter_sha256':hashlib.sha256((lab/'final-attention-lora-v2/adapters.safetensors').read_bytes()).hexdigest(),
    'validation_predictions_sha256':hashlib.sha256(validation_path.read_bytes()).hexdigest(),
    'development_component_predictions_sha256':hashlib.sha256(development_path.read_bytes()).hexdigest()}
policy=manifest['policy']+'\nPost-inference decision: linear probability pool of the unadapted model and final-attention adapter at fixed adapter weight '+str(chosen['weight'])+'. Deterministic non-events remain skip. No calibrated confidence claim.'
write_new_json(predictions.with_suffix('.manifest.json'),{'purpose':'development','policy':policy,'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),
    'inputs':requests,'model':identity,'label_mapping':manifest['label_mapping'],'input_file_sha256':manifest['input_file_sha256'],'release_file_sha256':manifest['release_file_sha256'],
    'model_files_sha256':manifest['model_files_sha256'],'ensemble_protocol':config,'dry_run':False})
with predictions.open('x') as output:
    for j,r in enumerate(requests):
        adapter,record=adapt_development[r['card_id']]
        assert all(record[k]==r[k] for k in ['input_sha256','source_sha256'])
        p=(1-chosen['weight'])*native[n+j]+chosen['weight']*adapter
        theme='skip' if r['preclassified'] else names[int(p.argmax())]
        result={'theme':theme,'reason':'Fixed linear pool of two native model predictions; automated candidate only.'}
        output.write(json.dumps({'ids':[r['id']],'predictions':[prediction_record(r,result,policy,identity)],'conditional_category_probabilities':p.tolist()},ensure_ascii=False)+'\n')
print(json.dumps({'chosen':chosen,'predictions':len(requests),'complete':True}),flush=True)
