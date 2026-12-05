"""Verify the complete pinned checkpoint and index unchanged stored tensors."""
import hashlib
import json
import struct
from pathlib import Path

LAB=Path(__file__).resolve().parent
DISCOVERY=LAB/'model-discovery-v2'
MODEL=LAB/'models/qwen3.5-27b-4bit'
OUT=DISCOVERY/'model-descriptor.json'
assert not OUT.exists()
completion=json.loads((DISCOVERY/'download-completion.json').read_text())
assert completion['complete']
assert completion['model']=='mlx-community/Qwen3.5-27B-4bit'
assert completion['revision']=='45797d2985a12c55e6473686e9ea91b95e959553'
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
for filename,expected in completion['files_sha256'].items():
    assert sha(MODEL/filename)==expected,filename
config=json.loads((MODEL/'config.json').read_text())
assert config['quantization']=={'group_size':64,'bits':4,'mode':'affine'}
assert config['text_config']['num_hidden_layers']==64
tensor_hashes={}
non_text_tensor_hashes={}
total_bytes=0
non_text_bytes=0
for path in sorted(MODEL.glob('model*.safetensors')):
    with path.open('rb') as source:
        header_size=struct.unpack('<Q',source.read(8))[0]
        header=json.loads(source.read(header_size))
        for name,info in header.items():
            if name=='__metadata__':
                continue
            assert name.startswith(('language_model.','vision_tower.','model.visual.'))
            assert name not in tensor_hashes and name not in non_text_tensor_hashes
            start,end=info['data_offsets']
            assert 0<=start<end and 8+header_size+end<=path.stat().st_size
            source.seek(8+header_size+start)
            hasher=hashlib.sha256()
            remaining=end-start
            while remaining:
                block=source.read(min(remaining,4*1024**2))
                assert block
                hasher.update(block)
                remaining-=len(block)
            if name.startswith('language_model.'):
                tensor_hashes[name]=hasher.hexdigest()
            else:
                non_text_tensor_hashes[name]=hasher.hexdigest()
                non_text_bytes+=end-start
            total_bytes+=end-start
    print(json.dumps({'verified_tensor_file':path.name}),flush=True)
index=json.loads((MODEL/'model.safetensors.index.json').read_text())
assert set(tensor_hashes)|set(non_text_tensor_hashes)==set(index['weight_map'])
result={'complete':True,'source_revision':completion['revision'],'source_model':completion['model'],
    'files_sha256':completion['files_sha256'],'tensor_sha256':tensor_hashes,'tensor_bytes':total_bytes,
    'non_text_tensor_sha256':non_text_tensor_hashes,'non_text_tensor_bytes':non_text_bytes,
    'native_text_loading':'Ignore vision_tower and model.visual, as mlx-lm Model.sanitize does for text inference. All source files remain preserved and verified.',
    'all_retained_values_byte_identical':True,'extra_quantization':False,
    'original_model_no_row_compaction':True,'quality_evaluated':False,
    'download_completion_sha256':sha(DISCOVERY/'download-completion.json'),
    'descriptor_script_sha256':sha(Path(__file__))}
with OUT.open('x') as output:
    output.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'complete':True,'tensors':len(tensor_hashes),'tensor_bytes':total_bytes}),flush=True)
