"""Offline semantic vectors from an already cached, pinned BGE model.

Long inputs are chunked and fully represented, never silently truncated. No new
archive records, target labels, model downloads or publication writes occur.
"""
import hashlib
import argparse
import importlib.metadata
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import write_new_json

lab=ROOT/'_pipeline/semantic-lab';source=lab/'classifier-features-v1'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=lab/'semantic-vectors-v2-cpu')
parser.add_argument('--device',choices=['cpu','mps'],default='cpu')
args=parser.parse_args()
out=args.output;assert not out.exists();out.mkdir()
model_path=Path.home()/'.cache/huggingface/hub/models--BAAI--bge-base-en-v1.5/snapshots/a5beb1e3e68b9ab74eb54cfd186867f64f240e1a'
assert (model_path/'model.safetensors').is_file()
manifest=json.loads((source/'manifest.json').read_text())
rows=[*manifest['training_inputs'],*manifest['inputs']]
texts=['Product: '+r['input']['product']+'\nTitle: '+r['input']['title']+'\nRelease: '+r['input']['release_context']+'\nEvidence:\n'+'\n'.join(r['input']['evidence']) for r in rows]
def sha(path):
    result=hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda:handle.read(1024*1024),b''):result.update(block)
    return result.hexdigest()
identity={'name':'BAAI/bge-base-en-v1.5','revision':'a5beb1e3e68b9ab74eb54cfd186867f64f240e1a','runtime':'; '.join(f'{p} {importlib.metadata.version(p)}' for p in ['torch','transformers'])+'; device '+args.device,
          'model_files_sha256':{p.name:sha(p) for p in model_path.iterdir() if p.is_file() and p.suffix in {'.safetensors','.json','.txt'}}}
write_new_json(out/'manifest.json',{'purpose':'development only','model':identity,'input_manifest_sha256':sha(source/'manifest.json'),
    'inputs':[{'card_id':r['card_id'],'text_sha256':hashlib.sha256(t.encode()).hexdigest()} for r,t in zip(rows,texts)],
    'pooling':'L2-normalized CLS, token-count-weighted mean over all nonoverlapping 480-token chunks, renormalized',
    'max_content_tokens_per_chunk':480,'truncation':False,'runner_sha256':sha(Path(__file__))})

import numpy as np
import torch
from transformers import AutoModel,AutoTokenizer
torch.set_num_threads(4)
device=args.device
tokenizer=AutoTokenizer.from_pretrained(str(model_path),local_files_only=True,trust_remote_code=False)
model=AutoModel.from_pretrained(str(model_path),local_files_only=True,trust_remote_code=False,attn_implementation='eager',dtype=torch.float32).eval().to(device)
chunks=[];counts=[]
for i,text in enumerate(texts):
    ids=tokenizer.encode(text,add_special_tokens=False,truncation=False);counts.append(len(ids))
    assert ids
    for start in range(0,len(ids),480):
        chunk=ids[start:start+480]
        chunks.append((i,len(chunk),[tokenizer.cls_token_id,*chunk,tokenizer.sep_token_id]))
chunks.sort(key=lambda row:len(row[2]))
vectors=np.zeros((len(rows),model.config.hidden_size),dtype=np.float32)
totals=np.zeros(len(rows),dtype=np.int64)
started=time.monotonic()
print(json.dumps({'device':device,'rows':len(rows),'chunks':len(chunks),'max_full_input_tokens':max(counts)}),flush=True)
with torch.inference_mode():
    for offset in range(0,len(chunks),8):
        batch=chunks[offset:offset+8];length=max(len(r[2]) for r in batch)
        ids=torch.full((len(batch),length),tokenizer.pad_token_id,dtype=torch.long,device=device)
        mask=torch.zeros_like(ids)
        for j,(_,_,tokens) in enumerate(batch):
            ids[j,:len(tokens)]=torch.tensor(tokens,dtype=torch.long,device=device);mask[j,:len(tokens)]=1
        hidden=model(input_ids=ids,attention_mask=mask).last_hidden_state[:,0]
        embedded=torch.nn.functional.normalize(hidden,p=2,dim=1).cpu().numpy()
        for (index,weight,_),vector in zip(batch,embedded):
            vectors[index]+=weight*vector;totals[index]+=weight
        if offset%80==0:print(json.dumps({'chunks_completed':min(offset+8,len(chunks)),'elapsed_s':round(time.monotonic()-started,2)}),flush=True)
assert np.array_equal(totals,np.array(counts)),'Every source token must be represented.'
vectors/=totals[:,None];vectors/=np.linalg.norm(vectors,axis=1,keepdims=True)
assert np.isfinite(vectors).all()
np.savez(out/'vectors.npz',vectors=vectors)
write_new_json(out/'completion.json',{'complete':True,'rows':len(rows),'chunks':len(chunks),'max_full_input_tokens':max(counts),
    'full_source_token_coverage':True,'vectors_sha256':sha(out/'vectors.npz'),'elapsed_s':round(time.monotonic()-started,2)})
print(json.dumps({'complete':True,'elapsed_s':round(time.monotonic()-started,2)}),flush=True)
