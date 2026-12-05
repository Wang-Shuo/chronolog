"""Fetch one pinned public model and verify its published shard hashes."""
import hashlib
import json
import os
from pathlib import Path

os.environ['HF_HUB_DISABLE_XET'] = '0'
os.environ['HF_XET_HIGH_PERFORMANCE'] = '1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '60'
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
from huggingface_hub import snapshot_download

lab = Path(__file__).resolve().parent
info_path = lab / 'model-discovery-v1/model-info.json'
info = json.loads(info_path.read_text())
assert info['id'] == 'RepublicOfKorokke/Qwen3.5-27B-mlx-lm-3bit'
assert info['sha'] == '214d996c2b4ff199253670b6f52045c7a0e4dd19'
dest = lab / 'models/qwen3.5-27b-3bit'
snapshot_download(repo_id=info['id'], revision=info['sha'], local_dir=dest,
                  token=False, allow_patterns=['*.json', '*.safetensors', '*.jinja', 'README.md'], max_workers=2)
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
with (lab / 'model-discovery-v1/download-completion.json').open('x') as output:
    output.write(json.dumps({'model': info['id'], 'revision': info['sha'],
                            'model_info_sha256': hashlib.sha256(info_path.read_bytes()).hexdigest(),
                            'files_sha256': hashes, 'complete': True}, indent=2) + '\n')
