"""Read public model metadata only; no archive content or inference requests."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'_pipeline/semantic-lab/model-discovery-v3'
MODELS=['NexVeridian/gpt-oss-20b-3bit','NexVeridian/gemma-4-26B-A4b-it-3bit',
        'mlx-community/Ministral-3-14B-Reasoning-2512-4bit','mlx-community/gpt-oss-20b-MXFP4-Q4']


def fetch(url):
    request=urllib.request.Request(url,headers={'User-Agent':'Chronolog-public-model-metadata/1.0'})
    with urllib.request.urlopen(request,timeout=45) as response:
        data=response.read(8*1024**2+1)
    assert len(data)<=8*1024**2
    return data


def one(model):
    directory=OUT/model.replace('/','--');directory.mkdir(exist_ok=True)
    try:
        api='https://huggingface.co/api/models/'+model+'?blobs=true'
        raw=fetch(api);metadata=json.loads(raw)
        (directory/'metadata.json').write_bytes(raw)
        revision=metadata['sha'];assert len(revision)==40
        config_url='https://huggingface.co/'+model+'/resolve/'+revision+'/config.json'
        raw_config=fetch(config_url);config=json.loads(raw_config)
        (directory/'config.json').write_bytes(raw_config)
        files=[{'name':p['rfilename'],'size':p.get('size'),'lfs':p.get('lfs'),'blobId':p.get('blobId')}
               for p in metadata['siblings']]
        weights=[p for p in files if p['name'].endswith('.safetensors')]
        assert weights and all(type(p['size']) is int for p in weights)
        size=sum(p['size'] for p in weights)
        quant=config.get('quantization',config.get('quantization_config',{}))
        return {'model':model,'revision':revision,'metadata_url':api,'config_url':config_url,
            'license':metadata.get('cardData',{}).get('license'),'gated':metadata.get('gated'),
            'model_type':config.get('model_type'),'text_model_type':config.get('text_config',{}).get('model_type'),
            'weight_bytes':size,'weight_gib':size/1024**3,'files':files,
            'quantization_defaults':{k:v for k,v in quant.items() if not isinstance(v,dict)},
            'module_quantization_overrides':len([v for v in quant.values() if isinstance(v,dict)]),
            'metadata_sha256':hashlib.sha256(raw).hexdigest(),'config_sha256':hashlib.sha256(raw_config).hexdigest()}
    except Exception as exc:
        return {'model':model,'error':type(exc).__name__+': '+str(exc)}


OUT.mkdir(exist_ok=True)
assert not (OUT/'discovery.json').exists()
before=shutil.disk_usage(ROOT).free
with ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(one,MODELS))
after=shutil.disk_usage(ROOT).free
for r in results:
    if 'weight_bytes' in r:r['fits_disk_with_5gib_reserve']=after-r['weight_bytes']>=5*1024**3
report={'checked_at':datetime.now(timezone.utc).isoformat(),'purpose':'Public model metadata only; no weights downloaded or archive data uploaded',
    'free_disk_before':before,'free_disk_after':after,'minimum_disk_reserve_bytes':5*1024**3,
    'models':results,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(OUT/'discovery.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'free_disk_gib':after/1024**3,'models':[{k:v for k,v in r.items() if k!='files'} for r in results]},indent=2))
