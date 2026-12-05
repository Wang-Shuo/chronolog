"""Development-only LoRA of the actual final token-local model MLP.

Earlier layers, attention, normalizations, and vocabulary projection are frozen.
All selection uses a release-group validation split, never the old 90 labels.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prepare_request, prediction_record, write_new_json

lab=ROOT/'_pipeline/semantic-lab';source=lab/'classifier-features-v3';out=lab/'final-mlp-lora-v1'
predictions=lab/'development-v14-final-mlp-lora-cached.jsonl'
assert not out.exists() and not predictions.exists();out.mkdir()
manifest=json.loads((source/'manifest.json').read_text());completion=json.loads((source/'completion.json').read_text())
assert completion['complete']
assert hashlib.sha256((source/'features.npz').read_bytes()).hexdigest()==completion['features_sha256']
training=manifest['training_inputs'];requests=manifest['inputs'];n=len(training);names=list(manifest['label_mapping'])
train=[i for i,r in enumerate(training) if r['card_id'] in set(manifest['training_ids'])]
valid=[i for i,r in enumerate(training) if r['card_id'] in set(manifest['validation_ids'])]
cards={r['card_id']:r for r in json.loads((ROOT/'_pipeline/p0-20261110/before-cards.json').read_text())}
releases={r['release_id']:r for r in json.loads((ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json').read_text())['releases']}
preclassified=[]
for r in training:
    if r['kind']=='synthetic':preclassified.append(False);continue
    c=cards[r['card_id']];request=prepare_request(c,releases[c['source_release']])
    assert request['source_sha256']==r['source_sha256']
    assert request['input_sha256']==r['input_sha256']
    preclassified.append(bool(request['preclassified']))
preclassified.extend(bool(r['preclassified']) for r in requests)
config={
    'method':'LoRA on gate_proj, up_proj, down_proj of the final decoder MLP only; all attention and earlier layers frozen',
    'ranks':[8,16],'learning_rates':[0.0001,0.0003],'epochs':[1,3,8,15],
    'batch_size':16,'scale':16.0,'dropout':0.05,'weight_decay':0.01,'gradient_norm_clip':1.0,'seed':1729,
    'selection':'highest exact validation agreement after deterministic non-event handling, then lowest raw NLL, fewer epochs, lower rank, lower learning rate',
    'training_ids':manifest['training_ids'],'validation_ids':manifest['validation_ids'],
    'features_sha256':completion['features_sha256'],'source_manifest_sha256':hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
    'preclassified_skip_ids':[r['card_id'] for r,p in zip([*training,*requests],preclassified) if p],
    'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'native_verification_required':'Cached single-token matrix kernels differ slightly from full sequence kernels. Re-run selected adapter through full native inference before reporting a model result.',
}
write_new_json(out/'training-manifest.json',config)

import numpy as np
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_flatten,tree_map
from mlx_lm import load
from mlx_lm.tuner.lora import LoRALinear

arrays=mx.load(str(source/'features.npz'));X=arrays['pre_mlp'];Y=mx.array([names.index(r['theme']) for r in training]);flags=mx.array(preclassified)
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
label_ids=mx.array([tok.encode(manifest['label_mapping'][name],add_special_tokens=False)[0] for name in names])
class FinalMlpClassifier(nn.Module):
    def __init__(self,block,norm,projection):
        super().__init__()
        self.mlp=block.mlp;self.input_norm=block.post_attention_layernorm;self.final_norm=norm
        self.projection=nn.QuantizedLinear(4096,len(names),bias=False,group_size=projection.group_size,bits=projection.bits,mode=projection.mode)
        self.projection.weight=projection.weight[label_ids];self.projection.scales=projection.scales[label_ids]
        if 'biases' in projection:self.projection.biases=projection.biases[label_ids]
        if 'bias' in projection:self.projection.bias=projection.bias[label_ids]
    def __call__(self,x):
        return self.projection(self.final_norm(x+self.mlp(self.input_norm(x)))).astype(mx.float32)
probe=FinalMlpClassifier(model.language_model.model.layers[-1],model.language_model.model.norm,model.language_model.lm_head)
probe.freeze();mx.eval(probe.parameters(),X,Y,flags)
del model;mx.clear_cache()
base_modules={key:getattr(probe.mlp,key) for key in ['gate_proj','up_proj','down_proj']}
def scores(indices):
    # Validation uses the same one-record shape as cached inference.
    probe.eval();output=[]
    for i in indices:
        value=probe(X[i:i+1])[0];mx.eval(value);output.append(value)
    return mx.stack(output)
def metrics(indices):
    s=scores(indices);idx=mx.array(indices)
    guessed=mx.where(flags[idx],names.index('skip'),mx.argmax(s,axis=1))
    correct=(guessed==Y[idx]).sum();loss=nn.losses.cross_entropy(s,Y[idx]).mean();mx.eval(correct,loss)
    return {'correct':int(correct.item()),'count':len(indices),'nll':float(loss.item())}
results={'baseline_validation':metrics(valid),'configurations':[]}
print(json.dumps({'train':len(train),'validation':len(valid),'baseline':results['baseline_validation']}),flush=True)
def reset(rank):
    mx.random.seed(config['seed'])
    probe.freeze()
    for key,base in base_modules.items():
        setattr(probe.mlp,key,LoRALinear.from_base(base,r=rank,scale=config['scale'],dropout=config['dropout']))
    mx.eval(probe.trainable_parameters())
def fit(indices,rank,learning_rate,epochs,validate):
    reset(rank)
    optimizer=optim.AdamW(learning_rate=learning_rate,weight_decay=config['weight_decay'])
    rng=np.random.default_rng(config['seed'])
    def loss_fn(m,x,y):
        return nn.losses.cross_entropy(m(x),y).mean()
    loss_and_grad=nn.value_and_grad(probe,loss_fn)
    snapshots=[]
    for epoch in range(1,epochs+1):
        probe.train();order=rng.permutation(indices);losses=[]
        for start in range(0,len(order),config['batch_size']):
            idx=mx.array(order[start:start+config['batch_size']])
            loss,grads=loss_and_grad(probe,X[idx],Y[idx])
            norm=mx.sqrt(sum(mx.sum(g*g) for _,g in tree_flatten(grads)))
            factor=mx.minimum(1.0,config['gradient_norm_clip']/(norm+1e-8))
            grads=tree_map(lambda g:g*factor,grads)
            optimizer.update(probe,grads)
            mx.eval(loss,probe.trainable_parameters(),optimizer.state)
            losses.append(float(loss.item()))
        if validate and epoch in config['epochs']:
            row={'rank':rank,'learning_rate':learning_rate,'epochs':epoch,'mean_training_loss':sum(losses)/len(losses),'validation':metrics(valid)}
            snapshots.append(row);print(json.dumps(row),flush=True)
        elif not validate and (epoch==1 or epoch==epochs):
            print(json.dumps({'refit_epoch':epoch,'epochs':epochs,'mean_training_loss':sum(losses)/len(losses)}),flush=True)
    return snapshots
for rank in config['ranks']:
    for lr in config['learning_rates']:
        results['configurations'].extend(fit(train,rank,lr,max(config['epochs']),True))
chosen=min(results['configurations'],key=lambda r:(-r['validation']['correct'],r['validation']['nll'],r['epochs'],r['rank'],r['learning_rate']))
results['chosen']={k:chosen[k] for k in ['rank','learning_rate','epochs']}
print(json.dumps({'chosen':results['chosen']}),flush=True)
adapter_config={'fine_tune_type':'lora','num_layers':1,'lora_parameters':{'rank':chosen['rank'],'scale':config['scale'],'dropout':config['dropout'],'keys':['mlp.gate_proj','mlp.up_proj','mlp.down_proj']}}
def save_adapter(path):
    path.mkdir(exist_ok=True)
    adapter={f'language_model.model.layers.31.{key}':value for key,value in tree_flatten(probe.trainable_parameters())}
    assert all('.mlp.' in key and key.endswith(('lora_a','lora_b')) for key in adapter)
    mx.save_safetensors(str(path/'adapters.safetensors'),adapter)
    write_new_json(path/'adapter_config.json',adapter_config)
fit(train,chosen['rank'],chosen['learning_rate'],chosen['epochs'],False)
results['reproduced_chosen_validation']=metrics(valid)
save_adapter(out/'validation-adapter')
validation_scores=scores(valid);mx.eval(validation_scores)
write_new_json(out/'validation-cached-predictions.json',[
    {'card_id':training[i]['card_id'],'expected':training[i]['theme'],
     'prediction':'skip' if preclassified[i] else names[int(mx.argmax(validation_scores[j]).item())]}
    for j,i in enumerate(valid)])
fit(list(range(n)),chosen['rank'],chosen['learning_rate'],chosen['epochs'],False)
results['refit_training']=metrics(list(range(n)))
write_new_json(out/'validation-results.json',results)
probe.eval()
save_adapter(out)
identity={**manifest['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; final MLP LoRA; cached token-local inference requiring full native verification',
          'adapter_sha256':hashlib.sha256((out/'adapters.safetensors').read_bytes()).hexdigest(),
          'training_manifest_sha256':hashlib.sha256((out/'training-manifest.json').read_bytes()).hexdigest()}
write_new_json(predictions.with_suffix('.manifest.json'),{'purpose':'development','policy':manifest['policy'],'policy_sha256':manifest['policy_sha256'],
    'inputs':requests,'model':identity,'label_mapping':manifest['label_mapping'],'input_file_sha256':manifest['input_file_sha256'],
    'release_file_sha256':manifest['release_file_sha256'],'model_files_sha256':manifest['model_files_sha256'],
    'classifier_config':config,'chosen':results['chosen'],'dry_run':False,'requires_native_verification':True})
computed=scores(list(range(n,n+len(requests))));prob=mx.softmax(computed,axis=1);mx.eval(prob)
with predictions.open('x') as output:
    for i,request in enumerate(requests):
        theme='skip' if request['preclassified'] else names[int(mx.argmax(computed[i]).item())]
        result={'theme':theme,'reason':'Final model MLP adapted on disjoint source examples; cached development prediction, automated candidate only.'}
        output.write(json.dumps({'ids':[request['id']],'predictions':[prediction_record(request,result,manifest['policy'],identity)],'conditional_category_probabilities':prob[i].tolist()},ensure_ascii=False)+'\n')
print(json.dumps({'complete':True,'predictions':len(requests),'chosen':results['chosen']}),flush=True)
