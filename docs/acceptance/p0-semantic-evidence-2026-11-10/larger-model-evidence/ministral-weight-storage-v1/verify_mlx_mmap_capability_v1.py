"""Small synthetic test of the installed, documented zero-copy DLPack import API."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import mmap
from pathlib import Path
import resource
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '_pipeline/semantic-lab/ministral-mmap-preflight-v1'
sys.path.insert(0, str(ROOT))
from _scripts.semantic_model import write_new_json


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    assert not (OUT / 'protocol.json').exists()
    write_new_json(OUT / 'protocol.json', {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Only test documented zero-copy DLPack support on a synthetic private mapping; no model loading or classification.',
        'source_sha256': sha(Path(__file__)),
        'scratch_bytes': 4 * 1024**2, 'disk_file_never_modified_after_creation': True,
        'original_models_read': False, 'versions': {name: importlib.metadata.version(name) for name in ('mlx', 'numpy')},
        'required': ['copy=False must succeed', 'CPU pointers must be identical',
                     'unaligned tensor slices and BF16 views must share memory',
                     'GPU arithmetic must match its CPU equivalent', 'file hash unchanged'],
    })
    result = {'complete': False}
    try:
        import mlx.core as mx
        import numpy as np
        mx.set_memory_limit(256 * 1024**2)
        mx.set_cache_limit(8 * 1024**2)
        path = OUT / 'synthetic.bin'
        values = np.arange(1024**2, dtype=np.uint32)
        with path.open('xb') as handle:
            handle.write(values.tobytes())
        original = sha(path)
        with path.open('rb') as handle:
            mapping = mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_COPY)
        data = np.frombuffer(mapping, dtype=np.uint8)
        base = mx.from_dlpack(data, copy=False)
        mx.eval(base)
        pointer = data.__array_interface__['data'][0]
        assert np.array(base, copy=False).__array_interface__['data'][0] == pointer
        assert np.shares_memory(data, np.array(base, copy=False))
        assert pointer % mmap.PAGESIZE == 0
        # Simulate a stored tensor whose start is not a virtual-memory page boundary.
        sliced = base[136:136 + 4096].view(mx.uint32).reshape(32, 32)
        mx.eval(sliced)
        assert np.array(sliced, copy=False).__array_interface__['data'][0] == pointer + 136
        assert np.shares_memory(data, np.array(sliced, copy=False))
        product = sliced + mx.array(3, dtype=mx.uint32)
        mx.eval(product)
        assert np.array_equal(np.array(product), values[34:1058].reshape(32, 32) + 3)
        bf16 = base[144:144 + 2048].view(mx.bfloat16).reshape(32, 32)
        mx.eval(bf16)
        assert np.array(bf16.view(mx.uint16), copy=False).__array_interface__['data'][0] == pointer + 144
        assert sha(path) == original
        result.update(complete=True, zero_copy_cpu_pointer_identical=True,
            tensor_slice_pointer_identical=True, bf16_bit_view_pointer_identical=True,
            gpu_arithmetic_matches_cpu=True, read_only_file_private_mapping=True,
            original_file_unchanged=True, synthetic_file_sha256=original,
            process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            mlx_peak_bytes=mx.get_peak_memory(), inference_performed=False)
    except Exception as exc:
        result['stop'] = type(exc).__name__ + ': ' + str(exc)
    write_new_json(OUT / 'completion.json', result)
    print(json.dumps(result), flush=True)
    return 0 if result['complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
