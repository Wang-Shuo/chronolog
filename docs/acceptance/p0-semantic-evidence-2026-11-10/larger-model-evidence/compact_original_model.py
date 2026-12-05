"""Copy original 27B 3bit tensors, compacting only vocabulary rows losslessly.

The original tokenizer remains unchanged. This artifact requires explicit token
ID remapping in its classifier runner; it is not a general generation checkpoint.
Only previously used development inputs determine the retained token set.
"""
import hashlib
import json
import math
import shutil
import struct
import time
from pathlib import Path

import numpy as np
from transformers import AutoTokenizer

LAB=Path(__file__).resolve().parent
SOURCE=LAB/'models/qwen3.5-27b-3bit'
DEST=LAB/'models/qwen3.5-27b-original3-compact-v1'
PROTOCOL=LAB/'original3-compact-v1/protocol.json'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def header(path):
    with path.open('rb') as f:
        n=struct.unpack('<Q',f.read(8))[0]
        return json.loads(f.read(n)),8+n


def main():
    plan=json.loads(PROTOCOL.read_text());assert plan['compiler_sha256']==sha(Path(__file__))
    assert not DEST.exists()
    began=time.monotonic()
    download=json.loads((LAB/'model-discovery-v1/download-completion.json').read_text())
    for filename,digest in download['files_sha256'].items():
        assert sha(SOURCE/filename)==digest,filename
    training_path=LAB/'expanded-training-v1/manifest.json'
    base=json.loads(training_path.read_text())
    assert sha(training_path)==plan['training_manifest_sha256']
    valid_ids=set(base['validation_ids'])
    rows=[r for r in base['training_inputs'] if r['card_id'] in valid_ids]+base['inputs']
    assert len(rows)==223 and len({r['card_id'] for r in rows})==223
    tok=AutoTokenizer.from_pretrained(str(SOURCE),local_files_only=True)
    def template(data):
        return tok.apply_chat_template([{'role':'system','content':base['policy']},
              {'role':'user','content':json.dumps(data,ensure_ascii=False)}],tokenize=True,
              return_dict=False,add_generation_prompt=True,enable_thinking=False)
    ids=set(tok.all_special_ids)
    for r in rows:
        ids.update(template(r['input']))
    ids.update(template({'sentinel':'CHRONOLOG_POLICY_BOUNDARY'}))
    labels=[tok.encode(letter,add_special_tokens=False) for letter in base['label_mapping'].values()]
    assert all(len(t)==1 for t in labels)
    ids.update(t[0] for t in labels)
    config=json.loads((SOURCE/'config.json').read_text())
    def collect_special(obj):
        for key,value in obj.items():
            if key.endswith('_token_id'):
                ids.update(value if isinstance(value,list) else [value])
            elif isinstance(value,dict):
                collect_special(value)
    collect_special(config)
    ids=sorted(ids);original_vocab=config['text_config']['vocab_size']
    assert all(type(i) is int and 0<=i<original_vocab for i in ids)
    assert len(ids)<=plan['maximum_retained_vocabulary'], 'Never truncate evidence to fit a vocabulary limit.'
    lookup={old:new for new,old in enumerate(ids)}
    tensors={}
    for path in sorted(SOURCE.glob('*.safetensors')):
        data,offset=header(path)
        for key,info in data.items():
            if key!='__metadata__':
                assert key not in tensors
                tensors[key]={'path':path,'offset':offset,**info}
    selected={prefix+'.'+suffix for prefix in ('language_model.model.embed_tokens','language_model.lm_head')
              for suffix in ('weight','scales','biases')}
    assert selected<=tensors.keys()
    for key in selected:
        assert tensors[key]['shape'][0]==original_vocab
    DEST.mkdir()
    for filename in download['files_sha256']:
        if filename.endswith('.safetensors') or filename in ('config.json','model.safetensors.index.json','README.md'):
            continue
        shutil.copyfile(SOURCE/filename,DEST/filename)
    config['text_config']['vocab_size']=len(ids)
    def remap_special(obj):
        for key,value in list(obj.items()):
            if key.endswith('_token_id'):
                obj[key]=[lookup[v] for v in value] if isinstance(value,list) else lookup[value]
            elif isinstance(value,dict):
                remap_special(value)
    remap_special(config)
    (DEST/'config.json').write_text(json.dumps(config,indent=2)+'\n')
    remap={'original_token_ids':ids,'original_vocabulary_size':original_vocab,
           'retained_vocabulary_size':len(ids),'original_label_token_ids':[t[0] for t in labels],
           'compact_label_token_ids':[lookup[t[0]] for t in labels],
           'source_input_ids':[r['card_id'] for r in rows],
           'policy_sha256':hashlib.sha256(base['policy'].encode()).hexdigest(),
           'input_sha256':{r['card_id']:r['input_sha256'] for r in rows},
           'expected_labels_used':False,'independent_holdout_selected':False}
    (DEST/'token-remap.json').write_text(json.dumps(remap,indent=2)+'\n')
    (DEST/'README.md').write_text(
        '# Local exact-row development checkpoint\n\nOriginal 3-bit quantized tensor values are retained. '
        'Only embedding and output-head rows for the explicitly recorded old development token union '
        'are selected, in sorted original ID order. No extra quantization, fitting, or expected labels '
        'are used. The copied tokenizer emits ORIGINAL IDs: the dedicated classifier MUST remap them '
        'using token-remap.json before model evaluation. Do not use this as a general generation model. '
        'Independent acceptance has not been performed.\n')
    groups=[];group=[];size=0;target_size=0
    for key in sorted(tensors):
        info=tensors[key];n=info['data_offsets'][1]-info['data_offsets'][0]
        if key in selected:
            assert n%original_vocab==0
            n=n//original_vocab*len(ids)
        if group and size+n>3_000_000_000:
            groups.append(group);group=[];size=0
        group.append((key,n));size+=n;target_size+=n
    if group:groups.append(group)
    assert target_size<=plan['maximum_tensor_bytes']
    expected_hashes={};weight_map={}
    print(json.dumps({'stage':'copy_plan','retained_tokens':len(ids),'tensor_gib':target_size/1024**3,
                      'old_inputs':len(rows),'shards':len(groups)}),flush=True)
    for i,group in enumerate(groups):
        filename=f'model-{i:03d}.safetensors';meta={'__metadata__':{'format':'mlx'}};offset=0
        for key,n in group:
            info=tensors[key];shape=list(info['shape'])
            if key in selected:shape[0]=len(ids)
            meta[key]={'dtype':info['dtype'],'shape':shape,'data_offsets':[offset,offset+n]};offset+=n
            weight_map[key]=filename
        raw=json.dumps(meta,separators=(',',':')).encode();raw+=b' '*(-len(raw)%8)
        with (DEST/filename).open('xb') as output:
            output.write(struct.pack('<Q',len(raw)));output.write(raw)
            for key,n in group:
                info=tensors[key];hasher=hashlib.sha256()
                if key in selected:
                    dtype={'U32':'<u4','BF16':'<u2'}[info['dtype']]
                    source=np.memmap(info['path'],dtype=dtype,mode='r',
                                     offset=info['offset']+info['data_offsets'][0],shape=tuple(info['shape']))
                    data=np.ascontiguousarray(source[ids]).tobytes()
                    assert len(data)==n
                    output.write(data);hasher.update(data);del data,source
                else:
                    with info['path'].open('rb') as source:
                        source.seek(info['offset']+info['data_offsets'][0]);left=n
                        while left:
                            chunk=source.read(min(left,4*1024**2));assert chunk
                            output.write(chunk);hasher.update(chunk);left-=len(chunk)
                expected_hashes[key]=hasher.hexdigest()
        print(json.dumps({'stage':'copied_shard','file':filename,'tensor_bytes':offset,
                          'elapsed_s':round(time.monotonic()-began,3)}),flush=True)
    for path in sorted(DEST.glob('model*.safetensors')):
        meta,offset=header(path)
        with path.open('rb') as source:
            for key,info in meta.items():
                if key=='__metadata__':continue
                source.seek(offset+info['data_offsets'][0]);left=info['data_offsets'][1]-info['data_offsets'][0]
                hasher=hashlib.sha256()
                while left:
                    chunk=source.read(min(left,4*1024**2));assert chunk
                    hasher.update(chunk);left-=len(chunk)
                assert hasher.hexdigest()==expected_hashes[key],key
    (DEST/'model.safetensors.index.json').write_text(json.dumps(
        {'metadata':{'total_size':target_size},'weight_map':weight_map},indent=2)+'\n')
    result={'complete':True,'source_model':download['model'],'source_revision':download['revision'],
            'source_files_sha256':download['files_sha256'],'files_sha256':{p.name:sha(p) for p in sorted(DEST.iterdir()) if p.is_file()},
            'protocol_sha256':sha(PROTOCOL),'compiler_sha256':sha(Path(__file__)),
            'training_manifest_sha256':sha(training_path),'tensor_bytes':target_size,
            'retained_vocabulary':len(ids),'original_vocabulary':original_vocab,
            'unchanged_tensor_count':len(tensors)-len(selected),'selected_tensor_names':sorted(selected),
            'tensor_sha256':expected_hashes,'all_retained_values_byte_identical':True,
            'extra_quantization':False,'quality_evaluated':False,'elapsed_s':round(time.monotonic()-began,3)}
    (DEST/'derivation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k in ('complete','tensor_bytes','retained_vocabulary','unchanged_tensor_count','elapsed_s')}),flush=True)


if __name__=='__main__':
    main()
