"""Revalidate pinned public bytes and the native text loader after a stale-index failure.

Never modifies the checkpoint or rewrites the original failed download receipt.
"""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import struct
import sys

from ministral_reasoning_v1 import ROOT, LAB, DISCOVERY, MODEL, read, sha, emit, supervise
from _scripts.semantic_model import write_new_json

OUT = LAB / 'ministral-checkpoint-verification-v1'
PLAN = OUT / 'protocol.json'


def checked_plan():
    plan = read(PLAN)
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    return plan


def work():
    plan = checked_plan()
    public = read(DISCOVERY / 'download-plan.json')
    expected_files = {item['name'] for item in public['files']}
    assert {p.name for p in MODEL.iterdir() if p.is_file()} == expected_files
    hashes, blob_checks = {}, {}
    for item in public['files']:
        name = item['name']
        path = MODEL / name
        emit({'stage': 'rehashing-pinned-public-file', 'file': name})
        assert path.stat().st_size == item['size'], name
        digest = sha(path)
        if item.get('lfs'):
            assert digest == item['lfs']['sha256'], name
        else:
            raw = path.read_bytes()
            blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            assert blob == item['blobId'], name
            blob_checks[name] = blob
        hashes[name] = digest
    index = read(MODEL / 'model.safetensors.index.json')
    declared_shards = set(index['weight_map'].values())
    actual_shards = {name for name in expected_files if name.endswith('.safetensors')}
    assert declared_shards != actual_shards
    tensors, shards = {}, {}
    dtype_bytes = {'BOOL': 1, 'U8': 1, 'I8': 1, 'I16': 2, 'U16': 2,
                   'F16': 2, 'BF16': 2, 'F32': 4, 'I32': 4, 'U32': 4,
                   'F64': 8, 'I64': 8, 'U64': 8}
    for name in sorted(actual_shards):
        path = MODEL / name
        with path.open('rb') as handle:
            header_bytes = struct.unpack('<Q', handle.read(8))[0]
            assert 0 < header_bytes < 10 * 1024**2
            header = json.loads(handle.read(header_bytes))
        intervals = []
        for key, value in header.items():
            if key == '__metadata__':
                continue
            assert key not in tensors, key
            start, end = value['data_offsets']
            assert end-start == math.prod(value['shape']) * dtype_bytes[value['dtype']], key
            tensors[key] = {**value, 'shard': name}
            intervals.append((start, end))
        previous = 0
        for start, end in sorted(intervals):
            assert start == previous and end >= start
            previous = end
        assert previous + 8 + header_bytes == path.stat().st_size
        shards[name] = {'tensor_count': len(intervals), 'header_bytes': header_bytes,
                        'all_byte_ranges_contiguous': True, 'data_bytes': previous}

    config = read(MODEL / 'config.json')
    text = config['text_config']
    quant = config['quantization']
    assert text['model_type'] == 'ministral3'
    assert quant == {'group_size': 64, 'bits': 4, 'mode': 'affine'}
    hidden, intermediate = text['hidden_size'], text['intermediate_size']
    head, heads, kv = text['head_dim'], text['num_attention_heads'], text['num_key_value_heads']
    expected = {}

    def quantized(name, output_size, input_size):
        expected[name + '.weight'] = ([output_size, input_size // 8], {'U32'})
        for suffix in ('.scales', '.biases'):
            expected[name + suffix] = ([output_size, input_size // 64], {'BF16', 'F16', 'F32'})

    quantized('language_model.model.embed_tokens', text['vocab_size'], hidden)
    quantized('language_model.lm_head', text['vocab_size'], hidden)
    expected['language_model.model.norm.weight'] = ([hidden], {'BF16', 'F16', 'F32'})
    for number in range(text['num_hidden_layers']):
        prefix = f'language_model.model.layers.{number}.'
        for norm in ('input_layernorm', 'post_attention_layernorm'):
            expected[prefix + norm + '.weight'] = ([hidden], {'BF16', 'F16', 'F32'})
        for projection, out_dim, in_dim in [
            ('self_attn.q_proj', heads * head, hidden),
            ('self_attn.k_proj', kv * head, hidden),
            ('self_attn.v_proj', kv * head, hidden),
            ('self_attn.o_proj', hidden, heads * head),
            ('mlp.gate_proj', intermediate, hidden),
            ('mlp.up_proj', intermediate, hidden),
            ('mlp.down_proj', hidden, intermediate),
        ]:
            quantized(prefix + projection, out_dim, in_dim)
    actual_text = {key for key in tensors if key.startswith('language_model.')}
    assert set(expected) == actual_text
    for key, (shape, dtypes) in expected.items():
        assert tensors[key]['shape'] == shape and tensors[key]['dtype'] in dtypes, key
    index_text = {key for key in index['weight_map'] if key.startswith('language_model.')}
    assert index_text == {key for key in actual_text if key.endswith('.weight')}
    excluded = sorted(set(tensors) - actual_text)
    assert all('vision_tower' in key or 'multi_modal_projector' in key for key in excluded)
    descriptor = {'actual_shards': shards, 'tensor_descriptors': tensors,
        'public_index_shards': sorted(declared_shards),
        'public_index_tensor_count': len(index['weight_map']),
        'public_index_metadata': index['metadata'],
        'native_text_tensor_count': len(actual_text), 'native_text_layer_count': text['num_hidden_layers'],
        'all_native_text_shapes_and_quantization_groups_match': True,
        'all_indexed_text_base_weights_present': True,
        'extra_conversion_quantization_tensors': len(actual_text) - len(index_text),
        'native_excluded_vision_or_projector_tensor_count': len(excluded),
        'native_excluded_tensor_names': excluded,
        'no_visual_completeness_claim': True,
        'interpretation': 'Public index describes six original non-quantized shards. Native MLX loader enumerates the two actual model*.safetensors files, sanitizes unused visual/projector tensors, and loads all required quantized text parameters strictly.',
    }
    write_new_json(OUT / 'tensor-verification.json', descriptor)
    emit({'stage': 'native-text-schema-verified', 'text_tensors': len(actual_text),
          'excluded_visual_or_projector_tensors': len(excluded)})

    import mlx.core as mx
    from mlx.utils import tree_flatten
    from mlx_lm.utils import load_model
    mx.set_memory_limit(plan['resources']['max_gpu_peak_bytes'])
    mx.set_cache_limit(128 * 1024**2)
    model, loaded_config = load_model(MODEL, lazy=False, strict=True)
    assert type(model).__module__ == 'mlx_lm.models.mistral3'
    assert type(model.language_model).__module__ == 'mlx_lm.models.ministral3'
    assert len(model.layers) == text['num_hidden_layers'] == 40
    parameters = dict(tree_flatten(model.parameters()))
    assert set(parameters) == actual_text
    assert all(list(parameters[key].shape) == expected[key][0] for key in parameters)
    assert mx.get_peak_memory() <= plan['resources']['max_gpu_peak_bytes']
    checked_plan()
    result = {'complete': True, 'verification_kind': 'Pinned public bytes plus complete strict native text loading',
        'model': public['model'], 'revision': public['revision'], 'files_sha256': hashes,
        'non_lfs_git_blob_checks': blob_checks, 'plan_sha256': sha(DISCOVERY / 'download-plan.json'),
        'verification_protocol_sha256': sha(PLAN),
        'tensor_verification_sha256': sha(OUT / 'tensor-verification.json'),
        'all_public_files_rehashed': True, 'native_text_model_loaded_strictly': True,
        'native_text_tensor_count': len(parameters), 'native_text_layer_count': len(model.layers),
        'peak_gpu_gib': mx.get_peak_memory()/1024**3,
        'public_index_valid_for_conversion': False, 'original_failed_receipt_preserved': True,
        'checkpoint_files_modified': False, 'extra_downloads': False,
        'all_visual_bytes_preserved_but_not_validated_for_visual_inference': True,
        'classification_inference_performed': False, 'archive_content_uploaded': False}
    write_new_json(OUT / 'worker-completion.json', result)
    emit({key: value for key, value in result.items() if key not in ('files_sha256', 'non_lfs_git_blob_checks')})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        work()
        return 0
    OUT.mkdir(exist_ok=True)
    assert read(DISCOVERY / 'download-completion.json')['complete'] is False
    assert not (OUT / 'completion.json').exists()
    assert not (OUT / 'worker-completion.json').exists()
    runtime = LAB / 'venv/lib/python3.11/site-packages'
    paths = [Path(__file__), LAB / 'ministral_reasoning_v1.py',
             DISCOVERY / 'download-plan.json', DISCOVERY / 'download-completion.json',
             runtime / 'mlx_lm/utils.py', runtime / 'mlx_lm/models/mistral3.py',
             runtime / 'mlx_lm/models/ministral3.py']
    limits = {'max_gpu_peak_bytes': 10*1024**3, 'minimum_disk_reserve_bytes': 5*1024**3,
              'heartbeat_seconds': 120, 'probe_total_seconds': 600}
    write_new_json(PLAN, {'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Do not bypass the stale-index failure: independently verify every public file, safetensors byte span, required text weight, quantization shape and native strict loader.',
        'original_failed_download_retained': True, 'model_files_modified': False,
        'no_network_or_additional_download': True, 'resources': limits,
        'runtime_versions': {name: importlib.metadata.version(name) for name in ('mlx', 'mlx-lm')},
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in paths}})
    status = supervise([sys.executable, str(Path(__file__)), '--worker'], limits, 'probe')
    write_new_json(OUT / 'supervisor.json', status)
    result = read(OUT / 'worker-completion.json') if (OUT / 'worker-completion.json').exists() else {'complete': False}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        result.update(complete=False, stop=status['watchdog_stop'] or 'verification worker failed')
    result['supervisor'] = status
    write_new_json(OUT / 'completion.json', result)
    emit({'complete': result['complete'], **status})
    return 0 if result['complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
