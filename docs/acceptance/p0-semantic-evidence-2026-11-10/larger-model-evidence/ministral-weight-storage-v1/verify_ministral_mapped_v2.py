"""Freeze and supervise an isolated, bitwise-checked uncached native model load."""
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import sys

from ministral_reasoning_v4 import ROOT, LAB, MODEL, RECOVERY, DISCOVERY, read, sha, emit, supervise
from ministral_uncached_loader_v1 import sha_uncached, memory_metrics
from ministral_mmap_loader_v2 import load_native_mapped
from _scripts.semantic_model import write_new_json

OUT = LAB / 'ministral-mapped-verification-v2'
PLAN = OUT / 'protocol.json'


def checked_plan():
    plan = read(PLAN)
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    for name, version in plan['runtime_versions'].items():
        assert importlib.metadata.version(name) == version, name
    return plan


def worker():
    import mlx.core as mx
    plan = checked_plan()
    original = read(RECOVERY / 'completion.json')
    public = read(DISCOVERY / 'download-plan.json')
    assert original['complete'] is True and original['supervisor']['exit_code'] == 0
    assert original['supervisor']['watchdog_stop'] is None
    assert original['tensor_verification_sha256'] == sha(RECOVERY / 'tensor-verification.json')
    assert {p.name for p in MODEL.iterdir() if p.is_file()} == set(original['files_sha256'])
    stats = {}
    for item in public['files']:
        name = item['name']
        path = MODEL / name
        emit({'stage': 'uncached-public-file-hash', 'file': name})
        assert path.stat().st_size == item['size']
        assert sha_uncached(path) == original['files_sha256'][name]
        if item.get('lfs'):
            assert original['files_sha256'][name] == item['lfs']['sha256']
        stats[name] = (path.stat().st_size, path.stat().st_mtime_ns)
    mx.set_memory_limit(plan['resources']['max_gpu_peak_bytes'])
    mx.set_cache_limit(128 * 1024**2)
    emit({'stage': 'before-model-load', **memory_metrics()})
    model, config, report, mapping_owner = load_native_mapped(emit=emit,
        max_gpu_bytes=plan['resources']['max_gpu_peak_bytes'])
    assert len(model.layers) == 40
    assert config['quantization'] == {'bits': 4, 'group_size': 64, 'mode': 'affine'}
    for name, value in stats.items():
        assert ((MODEL / name).stat().st_size, (MODEL / name).stat().st_mtime_ns) == value
    write_new_json(OUT / 'tensor-byte-verification.json', report)
    checked_plan()
    result = {
        'complete': True, 'verification_protocol_sha256': sha(PLAN),
        'model': original['model'], 'revision': original['revision'],
        'files_sha256': original['files_sha256'], 'all_public_files_rehashed_uncached': True,
        'native_text_model_loaded_strictly': True,
        'all927_stored_text_tensors_and_native_parameters_byte_identical': True,
        'all_native_parameter_pointers_match_verified_storage': True,
        'alignment_copy_tensor_count': report['alignment_copy_tensor_count'],
        'alignment_copy_bytes': report['alignment_copy_bytes'],
        'mapped_tensor_count': report['mapped_tensor_count'],
        'tensor_byte_verification_sha256': sha(OUT / 'tensor-byte-verification.json'),
        'native_text_tensor_count': 927, 'native_text_layer_count': 40,
        'checkpoint_files_modified': False, 'no_visual_inference_claim': True,
        'classification_inference_performed': False, 'candidate_installed': False,
        'no_network_or_archive_upload': True, **memory_metrics(),
    }
    write_new_json(OUT / 'worker-completion.json', result)
    emit({key: value for key, value in result.items() if key != 'files_sha256'})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker()
        return 0
    OUT.mkdir(exist_ok=True)
    assert not PLAN.exists()
    assert not (OUT / 'completion.json').exists()
    runtime = LAB / 'venv/lib/python3.11/site-packages'
    paths = [Path(__file__), LAB / 'ministral_mmap_loader_v2.py',
        LAB / 'ministral_mmap_loader_v1.py', LAB / 'verify_ministral_mapped_v1.py',
        LAB / 'ministral-mapped-verification-v1/completion.json',
        LAB / 'ministral-mapped-verification-v1/run.log',
        LAB / 'verify_mlx_mmap_capability_v1.py',
        LAB / 'ministral-mmap-preflight-v1/protocol.json',
        LAB / 'ministral-mmap-preflight-v1/completion.json',
        LAB / 'verify_ministral_uncached_v2.py',
        LAB / 'ministral-uncached-verification-v2/completion.json',
        LAB / 'ministral-uncached-verification-v2/run.log',
        LAB / 'verify_ministral_uncached_v1.py',
        LAB / 'ministral-uncached-verification-v1/completion.json',
        LAB / 'ministral-uncached-verification-v1/run.log',
        LAB / 'ministral_uncached_loader_v1.py',
        LAB / 'ministral_reasoning_v4.py', RECOVERY / 'completion.json',
        RECOVERY / 'tensor-verification.json', DISCOVERY / 'download-plan.json',
        LAB / 'ministral-reasoning-v3/archive-conclusion-v1.json',
        LAB / 'ministral-reasoning-v4/archive-conclusion-v1.json',
        runtime / 'mlx_lm/utils.py', runtime / 'mlx_lm/models/mistral3.py',
        runtime / 'mlx_lm/models/ministral3.py']
    limits = {'max_gpu_peak_bytes': 10*1024**3, 'minimum_disk_reserve_bytes': 5*1024**3,
              'heartbeat_seconds': 120, 'probe_total_seconds': 600}
    write_new_json(PLAN, {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Test file-backed native weights with an explicitly bounded alignment-copy subset after strict zero-copy correctly rejected a misaligned uint32 tensor. No classification or quality claims.',
        'method': 'Use documented mx.from_dlpack(copy=False) for818 aligned text tensors; explicitly copy only109 uint32 tensors (2742026240 bytes) whose second-shard storage starts2 bytes off uint32 alignment. Preserve native strict model loading. All927 native parameters must retain their verified pointers and original raw-byte SHA256; reject any extra copy or precision change.',
        'limitations': 'Private mappings preserve the checkpoint; no writes are performed. File-backed pages may still create memory pressure during GPU execution. Successful loading alone does not prove sustained generation or classification quality.',
        'resources': limits,
        'runtime_versions': {name: importlib.metadata.version(name) for name in ('mlx', 'mlx-lm', 'numpy')},
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in paths},
        'model_files_modified': False, 'old_failed_runs_preserved': True,
        'prior_attempt': 'Uncached-copy v1 failed before weight reads due to sandbox Metal unavailability; v2 loaded at least832 tensors then crossed5GiB disk reserve. Both failures are preserved. Synthetic4MiB checks passed. Full mapped v1 failed its pointer assertion on the first unaligned U32 tensor in the second shard, with no disk watchdog stop; preserve that failure.',
        'original_native_forward_preserved': True,
    })
    status = supervise([sys.executable, str(Path(__file__)), '--worker'], limits, 'probe')
    write_new_json(OUT / 'supervisor.json', status)
    result = read(OUT / 'worker-completion.json') if (OUT / 'worker-completion.json').exists() else {'complete': False}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        result.update(complete=False, stop=status['watchdog_stop'] or 'mapped verification worker failed')
    result['supervisor'] = status
    write_new_json(OUT / 'completion.json', result)
    emit({'complete': result['complete'], **status})
    return 0 if result['complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
