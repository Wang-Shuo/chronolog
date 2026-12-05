"""Derive a bounded-memory MLP-2bit/other-3bit model from pinned 3bit weights.

This is lossy requantization, not conversion from the original BF16 checkpoint.
Read one matrix at a time on CPU; copy every unmodified tensor byte-for-byte.
Never replace the original model or overwrite an existing derived directory.
"""
import gc
import hashlib
import json
import math
import os
import shutil
import struct
import time
from pathlib import Path

import mlx.core as mx
import numpy as np

LAB = Path(__file__).resolve().parent
SOURCE = LAB / 'models/qwen3.5-27b-3bit'
DEST = LAB / 'models/qwen3.5-27b-body2-io3-v1'
REUSE = LAB / 'models/qwen3.5-27b-mlp2-other3-v2'
PROTOCOL = LAB / 'mixed-quantization-v1/body2-protocol.json'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read_header(path):
    with path.open('rb') as f:
        size = struct.unpack('<Q', f.read(8))[0]
        return json.loads(f.read(size)), 8 + size


def main():
    plan = json.loads(PROTOCOL.read_text())
    assert plan['converter_sha256'] == digest(Path(__file__))
    assert not DEST.exists(), 'Do not replace an existing derivation.'
    mx.set_default_device(mx.cpu)
    mx.set_cache_limit(32 * 1024 ** 2)
    started = time.monotonic()
    download = json.loads((LAB / 'model-discovery-v1/download-completion.json').read_text())
    assert download['complete']
    for name, expected in download['files_sha256'].items():
        assert digest(SOURCE / name) == expected, name
    print(json.dumps({'stage': 'source_files_verified', 'elapsed_s': round(time.monotonic()-started, 2)}), flush=True)
    tensors = {}
    for path in sorted(SOURCE.glob('*.safetensors')):
        header, offset = read_header(path)
        for name, info in header.items():
            if name == '__metadata__':
                continue
            assert name not in tensors
            tensors[name] = {'path': path, 'offset': offset, **info}
    modules = sorted({name.rsplit('.', 1)[0] for name in tensors
                      if name.endswith('.weight') and tensors[name]['dtype']=='U32'
                      and name not in {'language_model.model.embed_tokens.weight','language_model.lm_head.weight'}})
    assert len(modules) == plan['converted_matrices'] == 496
    converted = {module + '.' + suffix for module in modules for suffix in ('weight', 'scales', 'biases')}
    assert converted <= tensors.keys()
    DEST.mkdir()
    copies = {}
    for name in download['files_sha256']:
        if name.endswith('.safetensors') or name in ('config.json', 'model.safetensors.index.json', 'README.md'):
            continue
        shutil.copyfile(SOURCE / name, DEST / name)
        copies[name] = digest(DEST / name)
    config = json.loads((SOURCE / 'config.json').read_text())
    for module in modules:
        config['quantization'][module] = {'group_size': 64, 'bits': 2, 'mode': 'affine'}
    config['quantization_config'] = config['quantization'].copy()
    (DEST / 'config.json').write_text(json.dumps(config, indent=2)+'\n')
    (DEST / 'README.md').write_text(
        '# Local experimental mixed requantization\n\n'
        'Derived from RepublicOfKorokke/Qwen3.5-27B-mlx-lm-3bit at '
        + download['revision'] + '. All 496 quantized body projections were reconstructed '
        'to BF16 from the 3-bit checkpoint, then affine-quantized to 2-bit, group size 64. '
        'All other tensors are byte-identical. This is lossy secondary quantization; '
        'it is not an official model or a conversion from original BF16 weights. '
        'No classification quality is established by this conversion.\n')

    def array(name):
        info = tensors[name]
        dtype = {'U32': np.dtype('<u4'), 'BF16': np.dtype('<u2')}[info['dtype']]
        count = math.prod(info['shape'])
        with info['path'].open('rb') as f:
            f.seek(info['offset'] + info['data_offsets'][0])
            raw = np.fromfile(f, dtype=dtype, count=count).reshape(info['shape'])
        result = mx.array(raw)
        return result.view(mx.bfloat16) if info['dtype'] == 'BF16' else result

    # Small per-module files make conversion and subsequent integrity checks bounded.
    weight_map, changed_sha, unchanged_sha, errors = {}, {}, {}, []
    reuse_manifest=json.loads((REUSE/'derivation.json').read_text())
    reuse_index=json.loads((REUSE/'model.safetensors.index.json').read_text())['weight_map']
    reuse_errors={r['module']:r for r in reuse_manifest['sample_quantization_errors']}
    reused_modules=[]
    for i, module in enumerate(modules):
        if '.mlp.' in module:
            old_name=reuse_index[module+'.weight']
            assert {reuse_index[module+'.'+s] for s in ('weight','scales','biases')}=={old_name}
            assert digest(REUSE/old_name)==reuse_manifest['files_sha256'][old_name]
            name=f'model-body-{i:03d}.safetensors'
            os.link(REUSE/old_name,DEST/name)
            for suffix in ('weight','scales','biases'): weight_map[module+'.'+suffix]=name
            changed_sha[name]=reuse_manifest['files_sha256'][old_name]
            errors.append(reuse_errors[module]);reused_modules.append(module)
            continue
        original = [array(module+'.'+s) for s in ('weight', 'scales', 'biases')]
        full = mx.dequantize(*original, group_size=64, bits=3, dtype=mx.bfloat16, stream=mx.cpu)
        result = mx.quantize(full, group_size=64, bits=2, stream=mx.cpu)
        mx.eval(result)
        sample_before = full[:8].astype(mx.float32)
        sample_after = mx.dequantize(*[x[:8] for x in result], group_size=64, bits=2,
                                    dtype=mx.float32, stream=mx.cpu)
        mse = mx.mean((sample_after-sample_before)**2)
        energy = mx.mean(sample_before**2)
        mx.eval(mse, energy)
        errors.append({'module': module, 'first_8_rows_mse': mse.item(),
                       'first_8_rows_energy': energy.item()})
        name = f'model-body-{i:03d}.safetensors'
        data = {module+'.'+s: a for s, a in zip(('weight', 'scales', 'biases'), result)}
        mx.save_safetensors(DEST / name, data, metadata={'format': 'mlx'})
        actual, _ = read_header(DEST / name)
        for key, value in data.items():
            assert actual[key]['shape'] == list(value.shape)
            assert actual[key]['dtype'] == ('U32' if key.endswith('.weight') else 'BF16')
            weight_map[key] = name
        changed_sha[name] = digest(DEST / name)
        del original, full, result, data, sample_before, sample_after, mse, energy, value
        gc.collect()
        mx.clear_cache()
        if i % 12 == 0 or i == len(modules)-1:
            print(json.dumps({'stage': 'requantizing', 'completed': i+1, 'total': len(modules),
                              'elapsed_s': round(time.monotonic()-started, 2)}), flush=True)

    # Stream non-MLP tensors into <=2GB shards with no dtype reinterpretation.
    groups, group, size = [], [], 0
    for name in sorted(tensors.keys() - converted):
        info = tensors[name]; length = info['data_offsets'][1]-info['data_offsets'][0]
        if group and size+length > 2_000_000_000:
            groups.append(group); group=[]; size=0
        group.append(name); size+=length
    if group:
        groups.append(group)
    total_bytes = 0
    for i, group in enumerate(groups):
        name = f'model-unchanged-{i:03d}.safetensors'
        header, offset = {'__metadata__': {'format': 'mlx'}}, 0
        for key in group:
            info = tensors[key]; length = info['data_offsets'][1]-info['data_offsets'][0]
            header[key] = {'dtype': info['dtype'], 'shape': info['shape'], 'data_offsets': [offset, offset+length]}
            offset += length
        raw = json.dumps(header, separators=(',', ':')).encode()
        raw += b' ' * (-len(raw) % 8)
        with (DEST/name).open('xb') as output:
            output.write(struct.pack('<Q', len(raw))); output.write(raw)
            for key in group:
                info = tensors[key]; left = info['data_offsets'][1]-info['data_offsets'][0]
                hasher = hashlib.sha256()
                with info['path'].open('rb') as source:
                    source.seek(info['offset']+info['data_offsets'][0])
                    while left:
                        chunk = source.read(min(left, 4*1024**2))
                        assert chunk
                        output.write(chunk); hasher.update(chunk); left-=len(chunk)
                unchanged_sha[key] = hasher.hexdigest(); weight_map[key] = name
        print(json.dumps({'stage': 'copied_unchanged_shard', 'file': name, 'tensor_bytes': offset}), flush=True)
    assert set(weight_map) == set(tensors)
    # Re-read the output bytes; verify unchanged tensor hashes and total payload size.
    for path in sorted(DEST.glob('*.safetensors')):
        header, offset = read_header(path)
        with path.open('rb') as f:
            for key, info in header.items():
                if key == '__metadata__':
                    continue
                left = info['data_offsets'][1]-info['data_offsets'][0]; total_bytes+=left
                if key not in unchanged_sha:
                    continue
                hasher=hashlib.sha256(); f.seek(offset+info['data_offsets'][0])
                while left:
                    chunk=f.read(min(left, 4*1024**2)); assert chunk
                    hasher.update(chunk); left-=len(chunk)
                assert hasher.hexdigest() == unchanged_sha[key], key
    assert total_bytes == plan['expected_tensor_bytes'], (total_bytes, plan['expected_tensor_bytes'])
    (DEST/'model.safetensors.index.json').write_text(json.dumps(
        {'metadata': {'total_size': total_bytes}, 'weight_map': weight_map}, indent=2)+'\n')
    files = {p.name: digest(p) for p in sorted(DEST.iterdir()) if p.is_file()}
    record = {'complete': True, 'source_model': download['model'], 'source_revision': download['revision'],
              'source_files_sha256': download['files_sha256'], 'files_sha256': files,
              'converted_matrices': len(modules), 'unchanged_tensors': len(unchanged_sha),
              'reused_identical_mlp_modules': reused_modules,
              'parent_mlp_derivation_sha256': digest(REUSE/'derivation.json'),
              'unchanged_tensor_sha256': unchanged_sha, 'tensor_bytes': total_bytes,
              'sample_quantization_errors': errors, 'quality_evaluated': False,
              'protocol_sha256': digest(PROTOCOL), 'converter_sha256': digest(Path(__file__)),
              'elapsed_s': round(time.monotonic()-started, 2)}
    (DEST/'derivation.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k in {'complete','converted_matrices','unchanged_tensors','tensor_bytes','elapsed_s'}}),flush=True)


if __name__ == '__main__':
    main()
