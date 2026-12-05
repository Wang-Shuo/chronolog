"""Compare semantic and combined classifier corrections on grouped validation.

The frozen 90-case development labels are not read. All configuration selection
uses the same previously declared release-group split of reviewed examples.
"""
import hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prediction_record,write_new_json
lab=ROOT/'_pipeline/semantic-lab';source=lab/'classifier-features-v1';semantic=lab/'semantic-vectors-v2-cpu'
out=lab/'classifier-head-v2';predictions=lab/'development-v13-semantic-head.jsonl'
assert not out.exists() and not predictions.exists() and not predictions.with_suffix('.manifest.json').exists()
manifest=json.loads((source/'manifest.json').read_text());completion=json.loads((source/'completion.json').read_text())
encoder=json.loads((semantic/'manifest.json').read_text());semantic_completion=json.loads((semantic/'completion.json').read_text())
assert completion['complete'] and semantic_completion['complete']
assert completion['features_sha256']==hashlib.sha256((source/'features.npz').read_bytes()).hexdigest()
assert semantic_completion['vectors_sha256']==hashlib.sha256((semantic/'vectors.npz').read_bytes()).hexdigest()
assert encoder['input_manifest_sha256']==hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest()
out.mkdir()
names=list(manifest['label_mapping']);training=manifest['training_inputs'];requests=manifest['inputs'];n=len(training)
split=json.loads((lab/'classifier-head-v1/training-manifest.json').read_text())
train=[i for i,r in enumerate(training) if r['card_id'] in set(split['training_ids'])]
validation=[i for i,r in enumerate(training) if r['card_id'] in set(split['validation_ids'])]
assert len(train)+len(validation)==n
config={**split,'method':'L2-regularized semantic-feature correction of native Qwen class-token logits',
        'modes':['semantic','combined'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'semantic_vectors_sha256':semantic_completion['vectors_sha256']}
write_new_json(out/'training-manifest.json',config)

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
arrays=mx.load(str(source/'features.npz'));vectors=mx.load(str(semantic/'vectors.npz'))['vectors'];B=arrays['logits']
features={'semantic':vectors,'combined':mx.concatenate([arrays['hidden']/math.sqrt(arrays['hidden'].shape[1]),vectors],axis=1)}
Y=mx.array([names.index(r['theme']) for r in training]);mx.eval(features,B,Y)
def metrics(params,X,indices):
    idx=mx.array(indices);scores=B[idx]+X[idx]@params['delta']+params['bias']
    loss=nn.losses.cross_entropy(scores,Y[idx]).mean();correct=(mx.argmax(scores,axis=-1)==Y[idx]).sum();mx.eval(loss,correct)
    return {'correct':int(correct.item()),'count':len(indices),'nll':float(loss.item())}
def fit(X,indices,regularization):
    params={'delta':mx.zeros((X.shape[1],len(names))),'bias':mx.zeros(len(names))}
    optimizer=optim.Adam(learning_rate=config['learning_rate']);idx=mx.array(indices);x=X[idx];b=B[idx];y=Y[idx]
    def loss_fn(p):
        return nn.losses.cross_entropy(b+x@p['delta']+p['bias'],y).mean()+regularization*0.5*(mx.sum(p['delta']**2)+mx.sum(p['bias']**2))
    fn=mx.value_and_grad(loss_fn)
    for _ in range(config['steps']):
        loss,grads=fn(params);params=optimizer.apply_gradients(grads,params);mx.eval(params,optimizer.state,loss)
    return params
results={'configurations':[]}
for mode,X in features.items():
    for regularization in config['lambdas']:
        params=fit(X,train,regularization)
        result={'mode':mode,'lambda':regularization,'training':metrics(params,X,train),'validation':metrics(params,X,validation)}
        results['configurations'].append(result);print(json.dumps(result),flush=True)
chosen=min(results['configurations'],key=lambda r:(-r['validation']['correct'],r['validation']['nll'],-r['lambda'],r['mode']))
results['chosen']={'mode':chosen['mode'],'lambda':chosen['lambda']};X=features[chosen['mode']]
params=fit(X,list(range(n)),chosen['lambda']);results['refit_training']=metrics(params,X,list(range(n)))
write_new_json(out/'validation-results.json',results);mx.savez(str(out/'weights.npz'),**params)
identity={**manifest['model'],'name':'Qwen3.5-9B-4bit + BGE-base-en-v1.5 classification adapter',
          'runtime':'mlx-lm 0.32.2; mlx 0.32.4; disjoint supervised correction with frozen language and semantic encoders',
          'semantic_encoder':encoder['model'],'classifier_weights_sha256':hashlib.sha256((out/'weights.npz').read_bytes()).hexdigest(),
          'classifier_mode':chosen['mode'],'training_manifest_sha256':hashlib.sha256((out/'training-manifest.json').read_bytes()).hexdigest()}
write_new_json(predictions.with_suffix('.manifest.json'),{'purpose':'development','policy':manifest['policy'],'policy_sha256':manifest['policy_sha256'],
    'inputs':requests,'model':identity,'label_mapping':manifest['label_mapping'],'input_file_sha256':manifest['input_file_sha256'],
    'release_file_sha256':manifest['release_file_sha256'],'model_files_sha256':manifest['model_files_sha256'],
    'classifier_config':config,'chosen':results['chosen'],'dry_run':False})
scores=B[n:]+X[n:]@params['delta']+params['bias'];probs=mx.softmax(scores,axis=-1);mx.eval(scores,probs)
with predictions.open('x') as output:
    for i,request in enumerate(requests):
        theme='skip' if request['preclassified'] else names[int(mx.argmax(scores[i]).item())]
        result={'theme':theme,'reason':'Frozen language and semantic encoders with disjoint supervised correction; automated candidate only.'}
        output.write(json.dumps({'ids':[request['id']],'predictions':[prediction_record(request,result,manifest['policy'],identity)],
                                 'conditional_category_probabilities':probs[i].tolist()},ensure_ascii=False)+'\n')
print(json.dumps({'predictions':len(requests),'chosen':results['chosen'],'complete':True}),flush=True)
