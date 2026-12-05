"""Read pinned text tensors without filesystem caching; retain native strict model loading.

This is an execution experiment, not a new model or quantization. The replacement
mx.load exists only inside one isolated worker and only accepts the two pinned
checkpoint shards. Every returned tensor and every final native parameter is
checked against its exact stored bytes. The original checkpoint is read-only.
"""
from contextlib import contextmanager
import fcntl
import gc
import hashlib
import json
import math
from pathlib import Path
import resource
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / '_pipeline/semantic-lab'
MODEL = LAB / 'models/ministral-3-14b-reasoning-4bit'
RECOVERY = LAB / 'ministral-checkpoint-verification-v1'
# macOS SDK sys/fcntl.h: per-file-descriptor controls, no global cache purge.
F_RDAHEAD = 45
F_NOCACHE = 48
DTYPES = {'U32': '<u4', 'BF16': '<u2', 'F32': '<f4', 'F16': '<f2'}


@contextmanager
def uncached_file(path):
    assert sys.platform == 'darwin'
    with Path(path).open('rb', buffering=0) as handle:
        fcntl.fcntl(handle.fileno(), F_NOCACHE, 1)
        fcntl.fcntl(handle.fileno(), F_RDAHEAD, 0)
        yield handle


def sha_uncached(path):
    with uncached_file(path) as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def memory_metrics():
    import mlx.core as mx
    return {'process_peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'mlx_active_bytes': mx.get_active_memory(),
            'mlx_peak_bytes': mx.get_peak_memory(),
            'mlx_cache_bytes': mx.get_cache_memory()}


def tensor_sha(value):
    import mlx.core as mx
    import numpy as np
    mx.eval(value)
    raw = value.view(mx.uint16) if value.dtype == mx.bfloat16 else value
    array = np.array(raw, copy=False)
    assert array.flags.c_contiguous
    return hashlib.sha256(memoryview(array).cast('B')).hexdigest()


class TextTensorLoader:
    def __init__(self, *, emit, max_gpu_bytes):
        self.emit = emit
        self.max_gpu_bytes = max_gpu_bytes
        self.descriptor = json.loads((RECOVERY / 'tensor-verification.json').read_text())
        self.expected = {name: item for name, item in self.descriptor['tensor_descriptors'].items()
                         if name.startswith('language_model.')}
        assert len(self.expected) == self.descriptor['native_text_tensor_count'] == 927
        self.shards = {MODEL / name for name in self.descriptor['actual_shards']}
        assert len(self.shards) == 2
        self.seen_shards = set()
        self.hashes = {}
        self.bytes_read = 0
        self.last_emit = time.monotonic()

    def __call__(self, path, *args, **kwargs):
        import mlx.core as mx
        import numpy as np
        assert not args and not kwargs, 'Unexpected mx.load options'
        path = Path(path)
        assert path in self.shards and path not in self.seen_shards
        self.seen_shards.add(path)
        result = {}
        with uncached_file(path) as handle:
            header_size = struct.unpack('<Q', handle.read(8))[0]
            assert 0 < header_size < 10 * 1024**2
            header = json.loads(handle.read(header_size))
            assert header_size == self.descriptor['actual_shards'][path.name]['header_bytes']
            all_expected = {name: item for name, item in self.descriptor['tensor_descriptors'].items()
                            if item['shard'] == path.name}
            assert {name: item for name, item in header.items() if name != '__metadata__'} == {
                name: {key: value for key, value in item.items() if key != 'shard'}
                for name, item in all_expected.items()}
            for name in sorted(header, key=lambda key: header[key].get('data_offsets', [0])[0]):
                if name == '__metadata__':
                    continue
                info = header[name]
                if name not in self.expected:
                    assert 'vision_tower' in name or 'multi_modal_projector' in name
                    continue
                assert name not in self.hashes
                start, end = info['data_offsets']
                dtype = np.dtype(DTYPES[info['dtype']])
                assert end - start == math.prod(info['shape']) * dtype.itemsize
                handle.seek(8 + header_size + start)
                raw = bytearray(end - start)
                view = memoryview(raw)
                position = 0
                while position < len(raw):
                    got = handle.readinto(view[position:])
                    assert got, 'Unexpected checkpoint EOF'
                    position += got
                digest = hashlib.sha256(view).hexdigest()
                array = np.frombuffer(raw, dtype=dtype).reshape(info['shape'])
                value = mx.array(array)
                if info['dtype'] == 'BF16':
                    value = value.view(mx.bfloat16)
                mx.eval(value)
                assert tensor_sha(value) == digest, name
                result[name] = value
                self.hashes[name] = digest
                self.bytes_read += len(raw)
                del array, view, raw, value
                mx.clear_cache()
                assert mx.get_peak_memory() <= self.max_gpu_bytes
                if len(self.hashes) % 64 == 0 or time.monotonic() - self.last_emit > 10:
                    self.emit({'stage': 'uncached-text-tensors-loaded', 'count': len(self.hashes),
                               'bytes_read': self.bytes_read, **memory_metrics()})
                    self.last_emit = time.monotonic()
        return result

    def verify_native_parameters(self, model):
        import mlx.core as mx
        from mlx.utils import tree_flatten
        assert self.seen_shards == self.shards
        assert set(self.hashes) == set(self.expected)
        parameters = dict(tree_flatten(model.parameters()))
        assert set(parameters) == set(self.expected)
        for number, (name, value) in enumerate(parameters.items(), 1):
            assert list(value.shape) == self.expected[name]['shape'], name
            assert tensor_sha(value) == self.hashes[name], name
            if number % 128 == 0:
                self.emit({'stage': 'native-parameters-byte-verified', 'count': number,
                           **memory_metrics()})
        assert mx.get_peak_memory() <= self.max_gpu_bytes
        return {'all_text_tensors_byte_identical': True, 'native_parameters_byte_identical': True,
                'tensor_count': len(parameters), 'text_bytes_read': self.bytes_read,
                'tensor_sha256': self.hashes,
                'vision_tensors_not_loaded': self.descriptor['native_excluded_vision_or_projector_tensor_count'],
                'checkpoint_files_modified': False, 'read_only_uncached_descriptors': True,
                'native_strict_loader_used': True, 'mx_load_restored': True,
                'no_requantization_or_dtype_conversion': True, **memory_metrics()}


def load_native_uncached(*, emit, max_gpu_bytes):
    import mlx.core as mx
    from mlx_lm.utils import load_model
    loader = TextTensorLoader(emit=emit, max_gpu_bytes=max_gpu_bytes)
    original = mx.load
    try:
        mx.load = loader
        model, config = load_model(MODEL, lazy=False, strict=True)
    finally:
        mx.load = original
    assert mx.load is original
    assert type(model).__module__ == 'mlx_lm.models.mistral3'
    assert type(model.language_model).__module__ == 'mlx_lm.models.ministral3'
    assert len(model.layers) == 40
    gc.collect()
    mx.clear_cache()
    report = loader.verify_native_parameters(model)
    emit({'stage': 'uncached-native-load-verified', **{
        key: value for key, value in report.items() if key != 'tensor_sha256'}})
    return model, config, report
