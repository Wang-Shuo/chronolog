"""Download one pinned public checkpoint with bounded disk use and final verification."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

LAB=Path(__file__).resolve().parent
OUT=LAB/'model-discovery-v3'
PLAN=OUT/'download-plan.json'


def sha(p):
    with p.open('rb') as source:return hashlib.file_digest(source,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def emit(v):print(json.dumps(v),flush=True)


def checked_plan():
    plan=read(PLAN)
    assert sha(Path(__file__))==plan['downloader_sha256']
    assert sha(OUT/'discovery.json')==plan['discovery_sha256']
    return plan


def work():
    plan=checked_plan();dest=Path(plan['destination']);dest.mkdir(exist_ok=True)
    os.environ.update(HF_HOME=str(OUT/'hf-home'),HF_HUB_DISABLE_IMPLICIT_TOKEN='1',
        HF_HUB_DISABLE_XET='0',HF_XET_HIGH_PERFORMANCE='0',HF_XET_CHUNK_CACHE_SIZE_BYTES='0',
        HF_XET_SHARD_CACHE_SIZE_LIMIT=str(256*1024**2),HF_XET_NUM_CONCURRENT_RANGE_GETS='4',
        HF_XET_CACHE=str(OUT/'xet-cache'),HF_HUB_DOWNLOAD_TIMEOUT='60',HF_HUB_DISABLE_PROGRESS_BARS='1')
    from huggingface_hub import hf_hub_download
    hashes={};git_checks={}
    for item in sorted(plan['files'],key=lambda x:(x['name'].endswith('.safetensors'),x['name'])):
        name=item['name'];assert Path(name).name==name
        emit({'stage':'fetching-public-file','file':name,'bytes':item['size']})
        path=Path(hf_hub_download(repo_id=plan['model'],revision=plan['revision'],filename=name,local_dir=dest,token=False))
        assert path.stat().st_size==item['size'],name
        digest=sha(path)
        if item.get('lfs'):
            assert digest==item['lfs']['sha256'],name
        else:
            content=path.read_bytes()
            git_digest=hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()
            assert git_digest==item['blobId'],name
            git_checks[name]=git_digest
        hashes[name]=digest
        emit({'stage':'verified-file','file':name,'bytes':item['size']})
    index=read(dest/'model.safetensors.index.json')
    assert set(index['weight_map'].values())=={x['name'] for x in plan['files'] if x['name'].endswith('.safetensors')}
    result={'complete':True,'model':plan['model'],'revision':plan['revision'],
        'files_sha256':hashes,'non_lfs_git_blob_checks':git_checks,'plan_sha256':sha(PLAN),
        'source':'Pinned public Hugging Face conversion; no additional quantization',
        'archive_content_uploaded':False,'inference_performed':False}
    with (OUT/'download-worker-completion.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')


def main():
    plan=checked_plan()
    if len(sys.argv)>1 and sys.argv[1]=='--worker':work();return 0
    assert not (OUT/'download-completion.json').exists()
    required=sum(x['size'] for x in plan['files'])
    assert shutil.disk_usage(LAB).free>=required+plan['minimum_disk_reserve_bytes']+256*1024**2
    with (OUT/'download-worker.log').open('xb') as log:
        process=subprocess.Popen([sys.executable,str(Path(__file__)),'--worker'],stdout=log,stderr=subprocess.STDOUT)
        began=last=time.monotonic();stop=None
        while process.poll() is None:
            free=shutil.disk_usage(LAB).free
            if free<plan['minimum_disk_reserve_bytes']:stop='fixed disk reserve crossed'
            if time.monotonic()-began>plan['total_seconds']:stop='fixed total download deadline'
            if stop:
                process.terminate()
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:process.kill();process.wait()
                break
            if time.monotonic()-last>=15:
                emit({'stage':'download-process-running','elapsed_s':round(time.monotonic()-began,1),
                      'free_disk_gib':round(free/1024**3,3)})
                last=time.monotonic()
            time.sleep(1)
    status={'exit_code':process.returncode,'watchdog_stop':stop,'elapsed_s':round(time.monotonic()-began,3)}
    receipt_path=OUT/'download-worker-completion.json'
    result=read(receipt_path) if receipt_path.exists() else {'complete':False,'model':plan['model'],'revision':plan['revision']}
    if process.returncode!=0 or stop:result['complete']=False
    result.update(supervisor=status,free_disk_bytes=shutil.disk_usage(LAB).free)
    with (OUT/'download-completion.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    emit({'complete':result['complete'],**status})
    return 0 if result['complete'] else 2


if __name__=='__main__':raise SystemExit(main())
