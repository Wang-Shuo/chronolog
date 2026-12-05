"""Fit a small regularized classifier correction on frozen, disjoint features.

Hyperparameters use a predeclared release-group validation split. Development
sample labels are never loaded; predictions are scored by the separate scorer.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prediction_record,write_new_json

lab=ROOT/'_pipeline/semantic-lab';source=lab/'classifier-features-v1'
out=lab/'classifier-head-v1';predictions=lab/'development-v12-head.jsonl'
assert not out.exists() and not predictions.exists() and not predictions.with_suffix('.manifest.json').exists()
manifest=json.loads((source/'manifest.json').read_text());completion=json.loads((source/'completion.json').read_text())
assert completion['complete'] and hashlib.sha256((source/'features.npz').read_bytes()).hexdigest()==completion['features_sha256']
out.mkdir()
names=list(manifest['label_mapping']);training=manifest['training_inputs'];requests=manifest['inputs'];n=len(training)
validation=[i for i,r in enumerate(training) if r['kind']=='reviewed-archive' and int(hashlib.sha256(('classifier-probe-v1|'+r['group']).encode()).hexdigest(),16)%5==0]
train=[i for i in range(n) if i not in set(validation)]
assert train and validation
assert not ({training[i]['group'] for i in train}&{training[i]['group'] for i in validation})
config={'method':'L2-regularized additive linear correction to frozen native class-token logits',
        'feature_normalization':'divide hidden state by sqrt(feature dimension)',
        'lambdas':[0.0001,0.001,0.01,0.1,1.0],'steps':400,'learning_rate':0.03,
        'validation_selection':'highest exact agreement, then lowest NLL, then stronger regularization; no development labels read',
        'training_ids':[training[i]['card_id'] for i in train],'validation_ids':[training[i]['card_id'] for i in validation],
        'features_sha256':completion['features_sha256'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
write_new_json(out/'training-manifest.json',config)

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
arrays=mx.load(str(source/'features.npz'));dim=arrays['hidden'].shape[1]
X=arrays['hidden']/math.sqrt(dim);B=arrays['logits'];Y=mx.array([names.index(r['theme']) for r in training])
mx.eval(X,B,Y)
def metrics(params,indices):
    idx=mx.array(indices);scores=B[idx]+X[idx]@params['delta']+params['bias']
    loss=nn.losses.cross_entropy(scores,Y[idx]).mean()
    correct=(mx.argmax(scores,axis=-1)==Y[idx]).sum()
    mx.eval(loss,correct)
    return {'correct':int(correct.item()),'count':len(indices),'nll':float(loss.item())}
def fit(indices,regularization):
    params={'delta':mx.zeros((dim,len(names))),'bias':mx.zeros(len(names))}
    optimizer=optim.Adam(learning_rate=config['learning_rate'])
    idx=mx.array(indices);x=X[idx];b=B[idx];y=Y[idx]
    def loss_fn(p):
        score=b+x@p['delta']+p['bias']
        return nn.losses.cross_entropy(score,y).mean()+regularization*0.5*(mx.sum(p['delta']**2)+mx.sum(p['bias']**2))
    fn=mx.value_and_grad(loss_fn)
    for _ in range(config['steps']):
        loss,grads=fn(params)
        params=optimizer.apply_gradients(grads,params)
        mx.eval(params,optimizer.state,loss)
    return params
initial={'delta':mx.zeros((dim,len(names))),'bias':mx.zeros(len(names))}
results={'baseline_train':metrics(initial,train),'baseline_validation':metrics(initial,validation),'configurations':[]}
print(json.dumps({'train':len(train),'validation':len(validation),'baseline':results}),flush=True)
for regularization in config['lambdas']:
    params=fit(train,regularization)
    result={'lambda':regularization,'training':metrics(params,train),'validation':metrics(params,validation)}
    results['configurations'].append(result);print(json.dumps(result),flush=True)
chosen=min(results['configurations'],key=lambda r:(-r['validation']['correct'],r['validation']['nll'],-r['lambda']))
results['chosen_lambda']=chosen['lambda']
params=fit(list(range(n)),chosen['lambda'])
results['refit_training']=metrics(params,list(range(n)))
write_new_json(out/'validation-results.json',results)
mx.savez(str(out/'weights.npz'),**params)
weights_sha256=hashlib.sha256((out/'weights.npz').read_bytes()).hexdigest()
identity={**manifest['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; frozen backbone plus supervised linear correction; independent input caches',
          'classifier_weights_sha256':weights_sha256,'training_manifest_sha256':hashlib.sha256((out/'training-manifest.json').read_bytes()).hexdigest()}
write_new_json(predictions.with_suffix('.manifest.json'),{
    'purpose':'development','policy':manifest['policy'],'policy_sha256':manifest['policy_sha256'],
    'inputs':requests,'model':identity,'label_mapping':manifest['label_mapping'],'input_file_sha256':manifest['input_file_sha256'],
    'release_file_sha256':manifest['release_file_sha256'],'model_files_sha256':manifest['model_files_sha256'],
    'classifier_config':config,'chosen_lambda':chosen['lambda'],'dry_run':False,
})
scores=B[n:]+X[n:]@params['delta']+params['bias'];probs=mx.softmax(scores,axis=-1);mx.eval(scores,probs)
with predictions.open('x') as output:
    for i,request in enumerate(requests):
        theme='skip' if request['preclassified'] else names[int(mx.argmax(scores[i]).item())]
        result={'theme':theme,'reason':'Frozen backbone with a supervised classification correction trained on disjoint reviewed examples; automated candidate only.'}
        output.write(json.dumps({'ids':[request['id']],'predictions':[prediction_record(request,result,manifest['policy'],identity)],
                                 'conditional_category_probabilities':probs[i].tolist()},ensure_ascii=False)+'\n')
print(json.dumps({'predictions':len(requests),'chosen_lambda':chosen['lambda'],'weights_sha256':weights_sha256,'complete':True}),flush=True)
