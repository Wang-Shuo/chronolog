"""Fetch one pinned public model and verify its published shard hashes."""
import hashlib
import json
import os
from pathlib import Path

os.environ['HF_HUB_DISABLE_XET'] = '0'
os.environ['HF_XET_HIGH_PERFORMANCE'] = '0'
os.environ['HF_XET_CHUNK_CACHE_SIZE_BYTES'] = '0'
os.environ['HF_XET_SHARD_CACHE_SIZE_LIMIT'] = '268435456'
os.environ['HF_XET_NUM_CONCURRENT_RANGE_GETS'] = '4'
os.environ['HF_XET_CACHE'] = str(Path(__file__).resolve().parent / 'model-discovery-v2/xet-cache')
os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '60'
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
from huggingface_hub import snapshot_download

lab = Path(__file__).resolve().parent
info_path = lab / 'model-discovery-v2/model-info.json'
info = json.loads(info_path.read_text())
assert info['id'] == 'mlx-community/Qwen3.5-27B-4bit'
assert info['sha'] == '45797d2985a12c55e6473686e9ea91b95e959553'
dest = lab / 'models/qwen3.5-27b-4bit'
import shutil
assert shutil.disk_usage(lab).free > 22*1024**3, 'Require space for all weights plus reserve.'
snapshot_download(repo_id=info['id'], revision=info['sha'], local_dir=dest,
                  token=False, allow_patterns=['*.json', '*.safetensors', '*.jinja', 'README.md'], max_workers=1)
hashes = {}
for item in info['siblings']:
    name = item['rfilename']; filename = dest / name
    if not filename.is_file():
        continue
    digest = hashlib.sha256()
    with filename.open('rb') as source:
        for block in iter(lambda: source.read(8 * 1024 * 1024), b''):
            digest.update(block)
    hashes[name] = digest.hexdigest()
    if item.get('lfs'):
        assert filename.stat().st_size == item['lfs']['size']
        assert hashes[name] == item['lfs']['sha256'], name
    print(json.dumps({'verified': name, 'size': filename.stat().st_size}), flush=True)
with (lab / 'model-discovery-v2/download-completion.json').open('x') as output:
    output.write(json.dumps({'model': info['id'], 'revision': info['sha'],
                            'model_info_sha256': hashlib.sha256(info_path.read_bytes()).hexdigest(),
                            'files_sha256': hashes, 'complete': True}, indent=2) + '\n')
