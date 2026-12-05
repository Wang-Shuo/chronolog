"""Adapt the final block's evidence selection, with frozen keys and values.

No old development labels are read. The same release-group split and complete
evidence are retained. Native full-model verification remains required.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import prepare_request,prediction_record,write_new_json
lab=ROOT/'_pipeline/semantic-lab';source=lab/'attention-inputs-v1';out=lab/'final-attention-lora-v2'
predictions=lab/'development-v16-final-attention-lora-cached.jsonl'
assert not out.exists() and not predictions.exists();out.mkdir()
manifest=json.loads((source/'manifest.json').read_text());complete=json.loads((source/'completion.json').read_text())
assert complete['complete']
training=manifest['training_inputs'];requests=manifest['inputs'];names=list(manifest['label_mapping']);n=len(training)
train=[i for i,r in enumerate(training) if r['card_id'] in set(manifest['training_ids'])]
valid=[i for i,r in enumerate(training) if r['card_id'] in set(manifest['validation_ids'])]
cards={r['card_id']:r for r in json.loads((ROOT/'_pipeline/p0-20261110/before-cards.json').read_text())}
releases={r['release_id']:r for r in json.loads((ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json').read_text())['releases']}
flags=[]
for r in training:
    if r['kind']=='synthetic':flags.append(False);continue
    card=cards[r['card_id']];req=prepare_request(card,releases[card['source_release']])
    assert all(req[k]==r[k] for k in ['source_sha256','input_sha256'])
    flags.append(bool(req['preclassified']))
flags.extend(bool(r['preclassified']) for r in requests)
config={'method':'LoRA on final attention q_proj/o_proj and final MLP; frozen k_proj/v_proj, all normalizations, vocabulary projection and all preceding layers',
    'rank':8,'scale':8.0,'learning_rates':[0.00003,0.0001],'epochs':[1,3,8],
    'microbatch':1,'gradient_accumulation':8,'dropout':0.05,'weight_decay':0.01,'gradient_norm_clip':1.0,'seed':1729,
    'selection':'highest exact validation agreement after non-event handling, then lowest NLL, fewer epochs, lower learning rate',
    'training_ids':manifest['training_ids'],'validation_ids':manifest['validation_ids'],
    'source_manifest_sha256':hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
    'source_completion_sha256':hashlib.sha256((source/'completion.json').read_bytes()).hexdigest(),
    'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'native_verification_required':True}
write_new_json(out/'training-manifest.json',config)

import numpy as np
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_flatten,tree_map
from mlx_lm import load
from mlx_lm.models.cache import KVCache
from mlx_lm.tuner.lora import LoRALinear
model,tok=load(str(lab/'models/qwen3.5-9b-4bit'),tokenizer_config={'local_files_only':True})
ids=[tok.encode(manifest['label_mapping'][name],add_special_tokens=False) for name in names]
assert all(len(x)==1 for x in ids)
label_ids=mx.array([x[0] for x in ids])
class FinalBlockClassifier(nn.Module):
    def __init__(self,block,norm,projection):
        super().__init__();self.block=block;self.norm=norm
        self.projection=nn.QuantizedLinear(4096,len(names),bias=False,group_size=projection.group_size,bits=projection.bits,mode=projection.mode)
        self.projection.weight=projection.weight[label_ids];self.projection.scales=projection.scales[label_ids]
        if 'biases' in projection:self.projection.biases=projection.biases[label_ids]
        if 'bias' in projection:self.projection.bias=projection.bias[label_ids]
    def __call__(self,x,keys,values):
        # MLX's single-query inference kernel has no VJP. Use the mathematically
        # identical grouped-query operations here and verify native inference
        # separately. The score matrix is only heads x 1 x input_length.
        attn=self.block.self_attn;z=self.block.input_layernorm(x);B,L,_=z.shape
        q,gate=mx.split(attn.q_proj(z).reshape(B,L,attn.num_attention_heads,-1),2,axis=-1)
        q=attn.q_norm(q).transpose(0,2,1,3)
        k=attn.k_norm(attn.k_proj(z).reshape(B,L,attn.num_key_value_heads,-1)).transpose(0,2,1,3)
        v=attn.v_proj(z).reshape(B,L,attn.num_key_value_heads,-1).transpose(0,2,1,3)
        q=attn.rope(q,offset=keys.shape[2]);k=attn.rope(k,offset=keys.shape[2])
        k=mx.concatenate([keys,k],axis=2);v=mx.concatenate([values,v],axis=2)
        grouped=q.reshape(B,attn.num_key_value_heads,attn.num_attention_heads//attn.num_key_value_heads,L,attn.head_dim)
        attention_scores=mx.matmul(grouped*attn.scale,k[:,:,None].swapaxes(-1,-2))
        probabilities=mx.softmax(attention_scores.astype(mx.float32),axis=-1).astype(z.dtype)
        attended=mx.matmul(probabilities,v[:,:,None]).reshape(B,attn.num_attention_heads,L,attn.head_dim)
        attended=attended.transpose(0,2,1,3).reshape(B,L,-1)
        h=x+attn.o_proj(attended*mx.sigmoid(gate.reshape(B,L,-1)))
        h=h+self.block.mlp(self.block.post_attention_layernorm(h))
        return self.projection(self.norm(h)[:,0]).astype(mx.float32)
probe=FinalBlockClassifier(model.language_model.model.layers[-1],model.language_model.model.norm,model.language_model.lm_head)
probe.freeze();mx.eval(probe.parameters());del model;mx.clear_cache()
prefix=mx.load(str(source/'prefix.npz'))
assert hashlib.sha256((source/'prefix.npz').read_bytes()).hexdigest()==complete['prefix_sha256']
data=[]
for row in complete['row_files']:
    p=source/'rows'/f'{row["index"]:04d}.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    entry=mx.load(str(p));mx.eval(entry);data.append(entry)
assert len(data)==n+len(requests)
Y=mx.array([names.index(r['theme']) for r in training]);mx.eval(Y,prefix)
modules=[('self_attn.q_proj',probe.block.self_attn,'q_proj'),('self_attn.o_proj',probe.block.self_attn,'o_proj'),
         ('mlp.gate_proj',probe.block.mlp,'gate_proj'),('mlp.up_proj',probe.block.mlp,'up_proj'),('mlp.down_proj',probe.block.mlp,'down_proj')]
base={name:getattr(parent,key) for name,parent,key in modules}
def inputs(index):
    r=data[index]
    return r['last_input'],mx.concatenate([prefix['keys'],r['keys']],axis=2),mx.concatenate([prefix['values'],r['values']],axis=2)
def scores(indices):
    probe.eval();result=[]
    for i in indices:
        s=probe(*inputs(i))[0];mx.eval(s);result.append(s)
    return mx.stack(result)
def metrics(indices):
    s=scores(indices);target=Y[mx.array(indices)]
    guessed=mx.where(mx.array([flags[i] for i in indices]),names.index('skip'),mx.argmax(s,axis=1))
    correct=(guessed==target).sum();loss=nn.losses.cross_entropy(s,target).mean();mx.eval(correct,loss)
    return {'correct':int(correct.item()),'count':len(indices),'nll':float(loss.item())}
results={'baseline_validation':metrics(valid),'configurations':[]}
print(json.dumps({'train':len(train),'validation':len(valid),'baseline':results['baseline_validation']}),flush=True)
def reset():
    mx.random.seed(config['seed']);probe.freeze()
    for name,parent,key in modules:
        setattr(parent,key,LoRALinear.from_base(base[name],r=config['rank'],scale=config['scale'],dropout=config['dropout']))
    mx.eval(probe.trainable_parameters())
def fit(indices,lr,epochs,validate):
    reset();rng=np.random.default_rng(config['seed']);optimizer=optim.AdamW(learning_rate=lr,weight_decay=config['weight_decay'])
    def loss_fn(m,x,keys,values,target):return nn.losses.cross_entropy(m(x,keys,values),target).mean()
    fn=nn.value_and_grad(probe,loss_fn);snapshots=[]
    for epoch in range(1,epochs+1):
        probe.train();order=rng.permutation(indices);losses=[];accum=None;window=0
        for step,i in enumerate(order):
            loss,grads=fn(probe,*inputs(int(i)),Y[int(i):int(i)+1]);mx.eval(loss,grads)
            accum=grads if accum is None else tree_map(lambda a,b:a+b,accum,grads)
            window+=1;losses.append(float(loss.item()))
            if window==config['gradient_accumulation'] or step+1==len(order):
                averaged=tree_map(lambda g:g/window,accum)
                norm=mx.sqrt(sum(mx.sum(g*g) for _,g in tree_flatten(averaged)))
                factor=mx.minimum(1.0,config['gradient_norm_clip']/(norm+1e-8))
                optimizer.update(probe,tree_map(lambda g:g*factor,averaged))
                mx.eval(probe.trainable_parameters(),optimizer.state);accum=None;window=0
            if (step+1)%200==0:print(json.dumps({'learning_rate':lr,'epoch':epoch,'samples':step+1,'total':len(order),'selecting':validate}),flush=True)
        row={'learning_rate':lr,'epochs':epoch,'mean_training_loss':sum(losses)/len(losses)}
        if validate and epoch in config['epochs']:
            row['validation']=metrics(valid);snapshots.append(row)
        print(json.dumps(row),flush=True);mx.clear_cache()
    return snapshots
for lr in config['learning_rates']:
    results['configurations'].extend(fit(train,lr,max(config['epochs']),True))
chosen=min(results['configurations'],key=lambda r:(-r['validation']['correct'],r['validation']['nll'],r['epochs'],r['learning_rate']))
results['chosen']={k:chosen[k] for k in ['learning_rate','epochs']};print(json.dumps({'chosen':results['chosen']}),flush=True)
adapter_config={'fine_tune_type':'lora','num_layers':1,'lora_parameters':{'rank':config['rank'],'scale':config['scale'],'dropout':config['dropout'],'keys':[name for name,_,_ in modules]}}
def save_adapter(path):
    path.mkdir(exist_ok=True)
    adapter={f'language_model.model.layers.31.{key.removeprefix("block.")}':value for key,value in tree_flatten(probe.trainable_parameters())}
    assert all(key.endswith(('lora_a','lora_b')) for key in adapter)
    assert not any('.k_proj.' in key or '.v_proj.' in key for key in adapter)
    mx.save_safetensors(str(path/'adapters.safetensors'),adapter);write_new_json(path/'adapter_config.json',adapter_config)
fit(train,chosen['learning_rate'],chosen['epochs'],False)
results['reproduced_chosen_validation']=metrics(valid);save_adapter(out/'validation-adapter')
s=scores(valid);mx.eval(s)
write_new_json(out/'validation-cached-predictions.json',[{'card_id':training[i]['card_id'],'expected':training[i]['theme'],
    'prediction':'skip' if flags[i] else names[int(mx.argmax(s[j]).item())]} for j,i in enumerate(valid)])
fit(list(range(n)),chosen['learning_rate'],chosen['epochs'],False)
results['refit_training']=metrics(list(range(n)));save_adapter(out);write_new_json(out/'validation-results.json',results)
identity={**manifest['model'],'runtime':'mlx-lm 0.32.2; mlx 0.32.4; final attention query/output and MLP LoRA; cached full-evidence inference requiring native verification',
    'adapter_sha256':hashlib.sha256((out/'adapters.safetensors').read_bytes()).hexdigest(),
    'training_manifest_sha256':hashlib.sha256((out/'training-manifest.json').read_bytes()).hexdigest()}
write_new_json(predictions.with_suffix('.manifest.json'),{'purpose':'development','policy':manifest['policy'],'policy_sha256':manifest['policy_sha256'],
    'inputs':requests,'model':identity,'label_mapping':manifest['label_mapping'],'input_file_sha256':manifest['input_file_sha256'],
    'release_file_sha256':manifest['release_file_sha256'],'model_files_sha256':manifest['model_files_sha256'],
    'classifier_config':config,'chosen':results['chosen'],'requires_native_verification':True,'dry_run':False})
s=scores(list(range(n,n+len(requests))));prob=mx.softmax(s,axis=1);mx.eval(prob)
with predictions.open('x') as output:
    for j,request in enumerate(requests):
        theme='skip' if request['preclassified'] else names[int(mx.argmax(s[j]).item())]
        result={'theme':theme,'reason':'Final attention and MLP adapter trained on disjoint source examples; cached development prediction, automated candidate only.'}
        output.write(json.dumps({'ids':[request['id']],'predictions':[prediction_record(request,result,manifest['policy'],identity)],'conditional_category_probabilities':prob[j].tolist()},ensure_ascii=False)+'\n')
print(json.dumps({'complete':True,'predictions':len(requests),'chosen':results['chosen']}),flush=True)
