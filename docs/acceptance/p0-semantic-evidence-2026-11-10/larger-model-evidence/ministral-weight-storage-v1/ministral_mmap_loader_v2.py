"""File-backed weights with predeclared copies for unaligned stored uint32 tensors.

The checkpoint is opened read-only and privately mapped. Native model creation,
sanitization, quantization inference, strict loading, and forward calls remain
unchanged. Pointer checks reject unexpected copies. Only109 known misaligned uint32 tensors (2742026240 bytes) are explicitly copied; every tensor is byte-verified.
"""
import gc
import hashlib
import json
import mmap
from pathlib import Path
import struct

from ministral_uncached_loader_v1 import MODEL, RECOVERY, uncached_file, memory_metrics, tensor_sha


class MappedTextLoader:
    def __init__(self, *, emit, max_gpu_bytes):
        self.emit = emit
        self.max_gpu_bytes = max_gpu_bytes
        self.descriptor = json.loads((RECOVERY / 'tensor-verification.json').read_text())
        self.expected = {key: value for key, value in self.descriptor['tensor_descriptors'].items()
                         if key.startswith('language_model.')}
        assert len(self.expected) == 927
        self.paths = {MODEL / name for name in self.descriptor['actual_shards']}
        self.mappings, self.hashes, self.pointers = {}, {}, {}
        self.text_bytes = 0
        self.expected_copied = {}
        self.copied = {}
        sizes = {'U32': 4, 'BF16': 2, 'F16': 2, 'F32': 4}
        for key, info in self.expected.items():
            start = 8 + self.descriptor['actual_shards'][info['shard']]['header_bytes'] + info['data_offsets'][0]
            if start % sizes[info['dtype']]:
                assert info['dtype'] == 'U32'
                self.expected_copied[key] = info['data_offsets'][1] - info['data_offsets'][0]
        assert len(self.expected_copied) == 109
        assert sum(self.expected_copied.values()) == 2742026240

    def __call__(self, path, *args, **kwargs):
        import mlx.core as mx
        import numpy as np
        assert not args and not kwargs
        path = Path(path)
        assert path in self.paths and path not in self.mappings
        with uncached_file(path) as handle:
            header_size = struct.unpack('<Q', handle.read(8))[0]
            assert 0 < header_size < 10 * 1024**2
            header = json.loads(handle.read(header_size))
            assert header_size == self.descriptor['actual_shards'][path.name]['header_bytes']
            expected = {key: {k: v for k, v in value.items() if k != 'shard'}
                        for key, value in self.descriptor['tensor_descriptors'].items()
                        if value['shard'] == path.name}
            assert {k: v for k, v in header.items() if k != '__metadata__'} == expected
            # ACCESS_COPY never writes through to the original read-only file.
            # No code writes these mappings; native parameters are checked again.
            mapping = mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_COPY)
        self.mappings[path] = mapping
        result = {}
        dtype_map = {'U32': mx.uint32, 'BF16': mx.bfloat16, 'F16': mx.float16, 'F32': mx.float32}
        for key in sorted(expected, key=lambda key: expected[key]['data_offsets'][0]):
            info = header[key]
            if key not in self.expected:
                assert 'vision_tower' in key or 'multi_modal_projector' in key
                continue
            assert key not in self.hashes
            start, end = (8 + header_size + value for value in info['data_offsets'])
            page_start = start // mmap.PAGESIZE * mmap.PAGESIZE
            page_end = min(len(mapping), (end + mmap.PAGESIZE - 1) // mmap.PAGESIZE * mmap.PAGESIZE)
            data = np.frombuffer(mapping, dtype=np.uint8, count=page_end - page_start, offset=page_start)
            base_pointer = data.__array_interface__['data'][0]
            assert base_pointer % mmap.PAGESIZE == 0
            delta = start - page_start
            source_bytes = data[delta:delta + end - start]
            digest = hashlib.sha256(memoryview(source_bytes)).hexdigest()
            if key in self.expected_copied:
                # Second shard's data begins at byte46534 (2 mod4). Native uint32
                # views require alignment; copy exactly this predeclared subset.
                assert (base_pointer + delta) % 4 == 2
                unaligned = np.frombuffer(mapping, dtype='<u4', count=(end - start)//4, offset=start).reshape(info['shape'])
                value = mx.array(unaligned)
                mx.eval(value)
                pointer = np.array(value, copy=False).__array_interface__['data'][0]
                assert pointer != base_pointer + delta and pointer % 4 == 0
                assert not np.shares_memory(data, np.array(value, copy=False))
                self.copied[key] = end - start
                del unaligned
            else:
                base = mx.from_dlpack(data, copy=False)
                mx.eval(base)
                assert np.array(base, copy=False).__array_interface__['data'][0] == base_pointer
                value = base[delta:delta + end - start].view(dtype_map[info['dtype']]).reshape(info['shape'])
                mx.eval(value)
                raw_view = value.view(mx.uint16) if value.dtype == mx.bfloat16 else value
                converted = np.array(raw_view, copy=False)
                pointer = converted.__array_interface__['data'][0]
                assert pointer == base_pointer + delta, key
                assert np.shares_memory(data, converted), key
                del base, raw_view, converted
            assert tensor_sha(value) == digest, key
            result[key] = value
            self.hashes[key] = digest
            self.pointers[key] = pointer
            self.text_bytes += end - start
            del data, source_bytes, value
            mx.clear_cache()
            assert mx.get_peak_memory() <= self.max_gpu_bytes
            if len(self.hashes) % 64 == 0:
                self.emit({'stage': 'file-backed-text-tensors-mapped', 'count': len(self.hashes),
                           'text_bytes': self.text_bytes, **memory_metrics()})
        return result

    def verify_native_parameters(self, model):
        import mlx.core as mx
        import numpy as np
        from mlx.utils import tree_flatten
        assert set(self.mappings) == self.paths
        assert set(self.hashes) == set(self.expected)
        assert self.copied == self.expected_copied
        parameters = dict(tree_flatten(model.parameters()))
        assert set(parameters) == set(self.expected)
        for number, (key, value) in enumerate(parameters.items(), 1):
            assert list(value.shape) == self.expected[key]['shape'], key
            raw = value.view(mx.uint16) if value.dtype == mx.bfloat16 else value
            pointer = np.array(raw, copy=False).__array_interface__['data'][0]
            assert pointer == self.pointers[key], key
            assert tensor_sha(value) == self.hashes[key], key
            if number % 128 == 0:
                self.emit({'stage': 'mapped-native-parameters-byte-verified', 'count': number,
                           **memory_metrics()})
        return {'all_text_tensors_byte_identical': True, 'native_parameters_byte_identical': True,
                'all_native_parameter_pointers_match_verified_storage': True,
                'mapped_tensor_count': len(parameters) - len(self.copied),
                'alignment_copy_tensor_count': len(self.copied),
                'alignment_copy_bytes': sum(self.copied.values()),
                'alignment_copy_names_and_bytes': self.copied,
                'tensor_count': len(parameters), 'text_bytes': self.text_bytes,
                'tensor_sha256': self.hashes,
                'vision_tensors_not_loaded': self.descriptor['native_excluded_vision_or_projector_tensor_count'],
                'file_descriptors_read_only_private_mappings': True,
                'checkpoint_files_modified': False, 'native_strict_loader_used': True,
                'mx_load_restored': True, 'no_requantization_or_dtype_conversion': True,
                **memory_metrics()}


def load_native_mapped(*, emit, max_gpu_bytes):
    import mlx.core as mx
    from mlx_lm.utils import load_model
    loader = MappedTextLoader(emit=emit, max_gpu_bytes=max_gpu_bytes)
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
    emit({'stage': 'mapped-native-load-verified', **{
        key: value for key, value in report.items() if key not in ('tensor_sha256', 'alignment_copy_names_and_bytes')}})
    return model, config, report, loader
