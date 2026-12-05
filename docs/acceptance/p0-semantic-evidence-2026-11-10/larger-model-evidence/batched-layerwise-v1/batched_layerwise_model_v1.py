"""Experimental batched evaluation of unchanged Qwen3.5 tensors, development only.

All inputs share only the frozen system prefix. Each suffix has its own cache.
Intermediate activations stay in memory; only one layer's parameters are loaded.
The caller freezes inputs and model files; this backend never publishes content.
"""
import copy
import gc
import hashlib
import json
import struct
import time
from pathlib import Path

import mlx.core as mx
import mlx.nn as nn
import numpy as np
from mlx.utils import tree_flatten, tree_map
from mlx_lm.models.base import create_attention_mask, create_ssm_mask
from mlx_lm.models.cache import ArraysCache, KVCache
from mlx_lm.models.qwen3_5 import DecoderLayer, TextModelArgs
from mlx_lm.utils import infer_quant_config


def sha(path):
    with Path(path).open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def array_bytes(value):
    mx.eval(value)
    raw = value.view(mx.uint16) if value.dtype == mx.bfloat16 else value
    return np.ascontiguousarray(np.array(raw, copy=False)).tobytes()


def cache_fingerprint(cache):
    items = []
    for name, value in tree_flatten(cache.state):
        if isinstance(value, mx.array):
            items.append([name, str(value.dtype), list(value.shape),
                          hashlib.sha256(array_bytes(value)).hexdigest()])
        else:
            items.append([name, value])
    # State and offset determine attention positions; include both.
    return hashlib.sha256(json.dumps([type(cache).__name__, getattr(cache, 'offset', None),
                                     items], sort_keys=True).encode()).hexdigest()


class TensorReader:
    """Read only requested stored values; no reconstruction/requantization."""
    def __init__(self, directory, expected_tensor_hashes=None):
        self.directory = Path(directory)
        self.config = json.loads((self.directory / 'config.json').read_text())
        self.quant = self.config['quantization']
        assert set(self.quant) <= {'bits', 'group_size', 'mode'}
        assert self.quant.get('mode', 'affine') == 'affine'
        self.args = TextModelArgs.from_dict(self.config['text_config'])
        self.tensors = {}
        self.ignored_non_text_tensors = []
        self.expected = expected_tensor_hashes or {}
        self.checked = set()
        self.bytes_read = 0
        for path in sorted(self.directory.glob('model*.safetensors')):
            with path.open('rb') as source:
                size = struct.unpack('<Q', source.read(8))[0]
                header = json.loads(source.read(size))
            for key, value in header.items():
                if key != '__metadata__':
                    if key.startswith(('vision_tower.', 'model.visual.')):
                        self.ignored_non_text_tensors.append(key)
                        continue
                    assert key.startswith('language_model.'), key
                    assert key not in self.tensors
                    self.tensors[key] = (path, 8 + size, value)
        assert self.tensors
        # Both existing checkpoints have already been sanitized by mlx-lm.
        assert all(info['shape'][-1] == 1 for _, _, info in
                   [v for k, v in self.tensors.items() if k.endswith('conv1d.weight')])

    def read(self, key, rows=None):
        path, offset, info = self.tensors[key]
        dtype = {'U32': '<u4', 'BF16': '<u2', 'F32': '<f4', 'F16': '<f2'}[info['dtype']]
        mapped = np.memmap(path, mode='r', dtype=dtype, shape=tuple(info['shape']),
                           offset=offset + info['data_offsets'][0])
        if key in self.expected and key not in self.checked:
            assert hashlib.sha256(memoryview(mapped).cast('B')).hexdigest() == self.expected[key], key
            self.checked.add(key)
        data = np.array(mapped if rows is None else mapped[rows], copy=True, order='C')
        self.bytes_read += data.nbytes
        value = mx.array(data)
        if info['dtype'] == 'BF16':
            value = value.view(mx.bfloat16)
        del mapped, data
        return value

    def module_weights(self, prefix):
        return {key[len(prefix):]: self.read(key) for key in sorted(self.tensors)
                if key.startswith(prefix)}

    def embedding(self, rows):
        values = {suffix:self.read('language_model.model.embed_tokens.' + suffix, rows)
                  for suffix in ('weight', 'scales', 'biases')}
        shape_module = nn.Embedding(len(rows), self.args.hidden_size)
        quant = infer_quant_config('embedding', shape_module,
                                   {'embedding.'+key:value for key,value in values.items()})
        module = nn.QuantizedEmbedding(len(rows), self.args.hidden_size, **quant)
        for suffix,value in values.items():
            setattr(module, suffix, value)
        mx.eval(module.parameters())
        return module

    def layer(self, number):
        weights = self.module_weights(f'language_model.model.layers.{number}.')
        module = DecoderLayer(self.args, number)
        nn.quantize(module, **self.quant,
                    class_predicate=lambda path, layer: infer_quant_config(path, layer, weights)
                    if path + '.scales' in weights else False)
        module.load_weights(list(weights.items()), strict=True)
        module.eval()
        assert not module.training
        mx.eval(module.parameters())
        return module

    def head(self, rows):
        values = {suffix:self.read('language_model.lm_head.' + suffix, rows)
                  for suffix in ('weight', 'scales', 'biases')}
        shape_module = nn.Linear(self.args.hidden_size, len(rows), bias=False)
        quant = infer_quant_config('head', shape_module,
                                   {'head.'+key:value for key,value in values.items()})
        module = nn.QuantizedLinear(self.args.hidden_size, len(rows), bias=False, **quant)
        for suffix,value in values.items():
            setattr(module, suffix, value)
        norm = nn.RMSNorm(self.args.hidden_size, eps=self.args.rms_norm_eps)
        norm.weight = self.read('language_model.model.norm.weight')
        mx.eval(module.parameters(), norm.parameters())
        return norm, module


def evaluate(reader, prefix_tokens, suffix_tokens, label_rows, *, chunk_tokens=32,
             max_chunk_seconds=45, max_layer_seconds=60,
             max_peak_bytes=3 * 1024**3, microbatch_size=8, emit=lambda _: None):
    """Inputs use this checkpoint's stored embedding-row IDs, never labels."""
    assert prefix_tokens and suffix_tokens and all(suffix_tokens)
    assert isinstance(microbatch_size, int) and microbatch_size > 0
    began = time.monotonic()
    vocabulary = sorted(set(prefix_tokens).union(*(set(p) for p in suffix_tokens)))
    lookup = {token: index for index, token in enumerate(vocabulary)}
    embed = reader.embedding(vocabulary)
    prefix = embed(mx.array([lookup[t] for t in prefix_tokens])[None])
    bank = [embed(mx.array([lookup[t] for t in suffix])[None]) for suffix in suffix_tokens]
    mx.eval(prefix, bank)
    del embed
    mx.clear_cache()
    emit({'stage': 'layerwise-embedding', 'inputs': len(bank), 'prefix_tokens': len(prefix_tokens),
          'suffix_tokens': sum(map(len, suffix_tokens)), 'active_gib': mx.get_active_memory()/1024**3})
    maximum_chunk = 0.0
    layer_times = []
    cache_checks = 0
    order = sorted(range(len(bank)), key=lambda i: (len(suffix_tokens[i]), i))
    groups = [order[start:start+microbatch_size] for start in range(0,len(order),microbatch_size)]

    def cloned_batch(cache, count):
        active = copy.deepcopy(cache)
        def expand(value):
            if isinstance(value, mx.array):
                assert value.ndim and value.shape[0] == 1
                return mx.repeat(value, count, axis=0)
            return value
        active.state = tree_map(expand, cache.state)
        mx.eval(active.state)
        first = copy.deepcopy(active)
        first.state = tree_map(lambda value: value[:1] if isinstance(value,mx.array) else value, active.state)
        assert cache_fingerprint(first) == cache_fingerprint(cache)
        return active

    def forward(module, hidden, cache):
        nonlocal maximum_chunk
        chunks = []
        for offset in range(0, hidden.shape[1], chunk_tokens):
            started = time.monotonic()
            x = hidden[:, offset:offset + chunk_tokens]
            mask = create_ssm_mask(x, cache) if module.is_linear else create_attention_mask(x, cache)
            y = module(x, mask=mask, cache=cache)
            mx.eval(y, cache.state)
            elapsed = time.monotonic() - started
            maximum_chunk = max(maximum_chunk, elapsed)
            if elapsed > max_chunk_seconds or mx.get_peak_memory() > max_peak_bytes:
                raise RuntimeError('layerwise chunk exceeded frozen time or memory bound')
            if time.monotonic() - layer_start > max_layer_seconds:
                raise RuntimeError('layer runtime exceeded the frozen limit')
            chunks.append(y)
        result = mx.concatenate(chunks, axis=1)
        mx.eval(result)
        return result

    for number in range(reader.args.num_hidden_layers):
        layer_start = time.monotonic()
        module = reader.layer(number)
        cache = ArraysCache(size=2) if module.is_linear else KVCache()
        next_prefix = forward(module, prefix, cache)
        cache_hash = cache_fingerprint(cache)
        next_bank = [None] * len(bank)
        completed = 0
        for group in groups:
            active = cloned_batch(cache,len(group))
            length = max(bank[index].shape[1] for index in group)
            # Right padding occurs strictly after each input's real tokens. The
            # decoder is causal; only the original valid prefix of each output
            # is retained, and no padded state is reused by another input/layer.
            padded = [mx.pad(bank[index],[(0,0),(0,length-bank[index].shape[1]),(0,0)]) for index in group]
            batched = mx.concatenate(padded,axis=0)
            group_output = forward(module,batched,active)
            for row,index in enumerate(group):
                next_bank[index] = group_output[row:row+1,:bank[index].shape[1]]
            mx.eval([next_bank[index] for index in group])
            del active,padded,batched,group_output
            completed += len(group)
            if completed % 32 == 0 or completed == len(bank):
                emit({'stage':'layerwise-suffixes','layer':number+1,'completed':completed,'total':len(bank)})
        assert cache_fingerprint(cache) == cache_hash, 'suffix mutated the shared layer prefix'
        cache_checks += 1
        prefix, bank = next_prefix, next_bank
        del next_prefix, next_bank, cache, module
        gc.collect()
        mx.clear_cache()
        elapsed = time.monotonic() - layer_start
        if elapsed > max_layer_seconds:
            raise RuntimeError('layer runtime exceeded the frozen limit')
        layer_times.append(elapsed)
        emit({'stage': 'layerwise-layer', 'completed': number + 1,
              'total': reader.args.num_hidden_layers, 'elapsed_s': round(elapsed, 3),
              'active_gib': mx.get_active_memory()/1024**3,
              'peak_gib': mx.get_peak_memory()/1024**3})
    norm, head = reader.head(label_rows)
    logits = []
    for hidden in bank:
        started = time.monotonic()
        score = head(norm(hidden[:, -1]))[0]
        mx.eval(score)
        if time.monotonic() - started > max_chunk_seconds or mx.get_peak_memory() > max_peak_bytes:
            raise RuntimeError('output head exceeded frozen time or memory bound')
        logits.append(score.astype(mx.float32).tolist())
    result = {'complete': True, 'inputs': len(bank), 'elapsed_s': time.monotonic()-began,
              'max_chunk_seconds': maximum_chunk, 'peak_gpu_gib': mx.get_peak_memory()/1024**3,
              'layer_seconds': layer_times, 'shared_cache_integrity_checks': cache_checks,
              'tensor_bytes_read': reader.bytes_read, 'tensor_hashes_checked': len(reader.checked),
              'ignored_non_text_tensor_count': len(reader.ignored_non_text_tensors),
              'suffix_microbatch_size':microbatch_size,'suffix_microbatches':len(groups),
              'right_padding_only':True,'batch_arithmetic_may_differ':True,
              'additional_quantization': False}
    return logits, result
