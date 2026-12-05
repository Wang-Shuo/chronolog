"""Correct MLX's required model*.safetensors naming without touching weights."""
import hashlib
import json
import os
import shutil
from pathlib import Path

LAB = Path(__file__).resolve().parent
source = LAB/'models/qwen3.5-27b-mlp2-other3-v1'
target = LAB/'models/qwen3.5-27b-mlp2-other3-v2'
assert not target.exists()
derivation = json.loads((source/'derivation.json').read_text())
assert derivation['complete']
target.mkdir()
rename = {}
for filename, expected in derivation['files_sha256'].items():
    path = source/filename
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == expected
    if filename.endswith('.safetensors'):
        rename[filename]='model-'+filename
        os.link(path,target/rename[filename])
    elif filename != 'model.safetensors.index.json':
        shutil.copyfile(path,target/filename)
index = json.loads((source/'model.safetensors.index.json').read_text())
index['weight_map']={k:rename[v] for k,v in index['weight_map'].items()}
(target/'model.safetensors.index.json').write_text(json.dumps(index,indent=2)+'\n')
assert set(index['weight_map'].values())=={p.name for p in target.glob('model*.safetensors')}
files={}
for path in sorted(target.iterdir()):
    with path.open('rb') as f:
        files[path.name]=hashlib.file_digest(f,'sha256').hexdigest()
for before,after in rename.items():
    assert files[after]==derivation['files_sha256'][before]
derivation.update(files_sha256=files,packaging_correction={
    'reason':'mlx_lm.load_model discovers only model*.safetensors; v1 used mlp-* and unchanged-* names.',
    'parent_derivation_sha256':hashlib.sha256((source/'derivation.json').read_bytes()).hexdigest(),
    'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'renamed_weight_files':rename,'weight_bytes_changed':False,'old_directory_retained':True})
(target/'derivation.json').write_text(json.dumps(derivation,indent=2)+'\n')
print(json.dumps({'complete':True,'weight_files':len(rename),'weight_bytes_changed':False,
                  'tensor_bytes':derivation['tensor_bytes']}))
