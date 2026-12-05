"""Download only the two remaining independent pinned public weight shards."""
import os
import json
import hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
LAB=Path(__file__).resolve().parent
os.environ['HF_HUB_DISABLE_XET']='0'
os.environ['HF_XET_HIGH_PERFORMANCE']='1'
os.environ['HF_XET_CHUNK_CACHE_SIZE_BYTES']='0'
os.environ['HF_XET_SHARD_CACHE_SIZE_LIMIT']='268435456'
os.environ['HF_XET_NUM_CONCURRENT_RANGE_GETS']='16'
os.environ['HF_XET_CACHE']=str(LAB/'model-discovery-v2/prefetch-xet-cache')
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN']='1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT']='60'
from huggingface_hub import hf_hub_download
info=json.loads((LAB/'model-discovery-v2/model-info.json').read_text())
assert info['id']=='mlx-community/Qwen3.5-27B-4bit'
assert info['sha']=='45797d2985a12c55e6473686e9ea91b95e959553'
shards=sorted([r for r in info['siblings'] if r['rfilename'].endswith('.safetensors')],key=lambda r:r['rfilename'])[1:]
assert len(shards)==2

def fetch(row):
    name=row['rfilename']
    print(json.dumps({'started':name}),flush=True)
    path=Path(hf_hub_download(repo_id=info['id'],revision=info['sha'],filename=name,
        local_dir=LAB/'models/qwen3.5-27b-4bit',token=False))
    with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    assert path.stat().st_size==row['lfs']['size'] and digest==row['lfs']['sha256']
    result={'file':name,'bytes':path.stat().st_size,'sha256':digest}
    print(json.dumps(result),flush=True)
    return result
with ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(fetch,shards))
with (LAB/'model-discovery-v2/prefetch-completion.json').open('x') as output:
    output.write(json.dumps({'complete':True,'shards':results,'scope':'Only these two shards; primary downloader verifies the entire checkpoint.'},indent=2)+'\n')
