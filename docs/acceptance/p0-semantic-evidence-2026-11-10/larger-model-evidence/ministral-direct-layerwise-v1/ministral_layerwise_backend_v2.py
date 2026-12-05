"""Direct category logits using original Ministral tensors one native layer at a time.

This does not generate or repair reasoning. Native embedding, attention/MLP,
position scaling, mask, normalization and full vocabulary head are retained.
"""
import copy
import gc
import hashlib
import json
from pathlib import Path
import time

import mlx.core as mx
import mlx.nn as nn
import numpy as np
from mlx.utils import tree_flatten
from mlx_lm.models.base import create_attention_mask
from mlx_lm.models.cache import KVCache
from mlx_lm.models.mistral3 import ModelArgs as WrapperArgs
from mlx_lm.models.ministral3 import ModelArgs, TransformerBlock, _get_llama_4_attn_scale
from mlx_lm.utils import infer_quant_config

from ministral_uncached_loader_v1 import MODEL, RECOVERY, uncached_file, tensor_sha


class TensorReader:
    def __init__(self, expected_hashes):
        descriptor = json.loads((RECOVERY / 'tensor-verification.json').read_text())
        self.config = json.loads((MODEL / 'config.json').read_text())
        self.args = ModelArgs.from_dict(WrapperArgs.from_dict(copy.deepcopy(self.config)).text_config)
        self.quant = self.config['quantization']
        assert self.quant == {'bits': 4, 'group_size': 64, 'mode': 'affine'}
        assert self.args.num_hidden_layers == 40 and self.args.tie_word_embeddings is False
        assert set(self.args.layer_types) == {'full_attention'}
        self.tensors = {key: value for key, value in descriptor['tensor_descriptors'].items()
                        if key.startswith('language_model.')}
        self.headers = {name: value['header_bytes'] for name, value in descriptor['actual_shards'].items()}
        self.expected = expected_hashes
        assert set(self.expected) == set(self.tensors) and len(self.tensors) == 927
        self.checked, self.parameter_checked = set(), set()
        self.bytes_read = 0

    def read(self, key):
        info = self.tensors[key]
        start, end = info['data_offsets']
        with uncached_file(MODEL / info['shard']) as source:
            source.seek(8 + self.headers[info['shard']] + start)
            raw = bytearray(end - start)
            view = memoryview(raw)
            position = 0
            while position < len(raw):
                count = source.readinto(view[position:])
                assert count
                position += count
        assert hashlib.sha256(view).hexdigest() == self.expected[key], key
        dtype = {'U32': '<u4', 'BF16': '<u2', 'F16': '<f2', 'F32': '<f4'}[info['dtype']]
        data = np.frombuffer(raw, dtype=dtype).reshape(info['shape'])
        value = mx.array(data)
        if info['dtype'] == 'BF16':
            value = value.view(mx.bfloat16)
        mx.eval(value)
        assert tensor_sha(value) == self.expected[key], key
        self.bytes_read += len(raw)
        self.checked.add(key)
        return value

    def weights(self, prefix):
        return {key[len(prefix):]: self.read(key) for key in sorted(self.tensors)
                if key.startswith(prefix)}

    def initialize(self, module, weights, prefix):
        nn.quantize(module, **self.quant,
            class_predicate=lambda path, layer: infer_quant_config(path, layer, weights)
            if path + '.scales' in weights else False)
        module.load_weights(list(weights.items()), strict=True)
        module.eval()
        mx.eval(module.parameters())
        actual = dict(tree_flatten(module.parameters()))
        assert set(actual) == set(weights)
        for name, value in actual.items():
            assert tensor_sha(value) == self.expected[prefix + name], prefix + name
            self.parameter_checked.add(prefix + name)
        return module

    def embedding(self):
        prefix = 'language_model.model.embed_tokens.'
        weights = self.weights(prefix)
        # A tiny container lets the native quantization path process the root embedding.
        container = nn.Sequential(nn.Embedding(self.args.vocab_size, self.args.hidden_size))
        scoped = {'layers.0.' + key: value for key, value in weights.items()}
        nn.quantize(container, **self.quant,
            class_predicate=lambda path, layer: infer_quant_config(path, layer, scoped)
            if path + '.scales' in scoped else False)
        module = container.layers[0]
        module.load_weights(list(weights.items()), strict=True)
        module.eval()
        mx.eval(module.parameters())
        for name, value in tree_flatten(module.parameters()):
            assert tensor_sha(value) == self.expected[prefix + name]
            self.parameter_checked.add(prefix + name)
        return module

    def layer(self, number):
        prefix = f'language_model.model.layers.{number}.'
        return self.initialize(TransformerBlock(self.args, use_sliding=False), self.weights(prefix), prefix)

    def head(self):
        prefix = 'language_model.lm_head.'
        weights = self.weights(prefix)
        module = nn.QuantizedLinear(self.args.hidden_size, self.args.vocab_size,
                                   bias=False, **self.quant)
        module.load_weights(list(weights.items()), strict=True)
        module.eval()
        norm = nn.RMSNorm(self.args.hidden_size, eps=self.args.rms_norm_eps)
        norm.weight = self.read('language_model.model.norm.weight')
        norm.eval()
        mx.eval(norm.parameters(), module.parameters())
        for name, value in tree_flatten(module.parameters()):
            assert tensor_sha(value) == self.expected[prefix + name]
            self.parameter_checked.add(prefix + name)
        assert tensor_sha(norm.weight) == self.expected['language_model.model.norm.weight']
        self.parameter_checked.add('language_model.model.norm.weight')
        return norm, module


def cache_sha(cache):
    values = [[key, str(value.dtype), list(value.shape), tensor_sha(value)]
              if isinstance(value, mx.array) else [key, value]
              for key, value in tree_flatten(cache.state)]
    return hashlib.sha256(json.dumps([cache.offset, values], sort_keys=True).encode()).hexdigest()


def evaluate(reader, prefix_tokens, suffix_tokens, label_rows, *, chunk_tokens=32,
             max_chunk_seconds=45, max_layer_seconds=180, max_peak_bytes=3*1024**3,
             emit=lambda value: None, layer_order=None):
    assert prefix_tokens and suffix_tokens and all(suffix_tokens)
    assert len(set(label_rows)) == len(label_rows)
    order = list(range(reader.args.num_hidden_layers)) if layer_order is None else list(layer_order)
    assert all(0 <= number < reader.args.num_hidden_layers for number in order)
    began = time.monotonic()
    embedding = reader.embedding()
    prefix = embedding(mx.array(prefix_tokens)[None])
    bank = [embedding(mx.array(tokens)[None]) for tokens in suffix_tokens]
    mx.eval(prefix, bank)
    del embedding
    gc.collect()
    mx.clear_cache()
    emit({'stage': 'layerwise-embedded', 'records': len(bank), 'prefix_tokens': len(prefix_tokens),
          'suffix_tokens': sum(map(len, suffix_tokens)), 'peak_gpu_gib': mx.get_peak_memory()/1024**3})
    times, cache_checks, maximum_chunk = [], 0, 0.0

    def forward(module, hidden, cache):
        nonlocal maximum_chunk
        chunks = []
        for offset in range(0, hidden.shape[1], chunk_tokens):
            started = time.monotonic()
            x = hidden[:, offset:offset + chunk_tokens]
            mask = create_attention_mask(x, cache)
            scale = _get_llama_4_attn_scale(x.shape[1], cache.offset,
                reader.args.rope_parameters['llama_4_scaling_beta'],
                reader.args.rope_parameters['original_max_position_embeddings']).astype(x.dtype)
            y = module(x, scale, mask, cache=cache)
            mx.eval(y, cache.state)
            elapsed = time.monotonic() - started
            maximum_chunk = max(maximum_chunk, elapsed)
            assert elapsed <= max_chunk_seconds, 'fixed layerwise chunk deadline'
            assert time.monotonic() - layer_start <= max_layer_seconds, 'fixed layer deadline'
            assert mx.get_peak_memory() <= max_peak_bytes, 'fixed layerwise GPU bound'
            chunks.append(y)
        result = mx.concatenate(chunks, axis=1)
        mx.eval(result)
        return result

    for position, number in enumerate(order, 1):
        layer_start = time.monotonic()
        module = reader.layer(number)
        cache = KVCache()
        next_prefix = forward(module, prefix, cache)
        prefix_hash = cache_sha(cache)
        next_bank = []
        for index, hidden in enumerate(bank):
            active = copy.deepcopy(cache)
            if index == 0:
                assert cache_sha(active) == prefix_hash
            next_bank.append(forward(module, hidden, active))
            del active
            if (index + 1) % 32 == 0:
                emit({'stage': 'layerwise-suffixes', 'layer': number + 1,
                      'completed': index + 1, 'total': len(bank)})
        assert cache_sha(cache) == prefix_hash, 'suffix mutated the shared prefix cache'
        cache_checks += 1
        prefix, bank = next_prefix, next_bank
        del next_prefix, next_bank, cache, module, hidden
        gc.collect()
        mx.clear_cache()
        elapsed = time.monotonic() - layer_start
        assert elapsed <= max_layer_seconds
        times.append(elapsed)
        emit({'stage': 'layerwise-layer', 'completed': position, 'total': len(order),
              'source_layer': number, 'elapsed_s': round(elapsed, 3),
              'peak_gpu_gib': mx.get_peak_memory()/1024**3})
    norm, head = reader.head()
    scores = []
    for hidden, tokens in zip(bank, suffix_tokens):
        started = time.monotonic()
        tail = len(tokens) % chunk_tokens or chunk_tokens
        # Same complete last-chunk matrix shape and full-vocabulary native head.
        logits = head(norm(hidden[:, -tail:]))
        mx.eval(logits)
        score = logits[0, -1, mx.array(label_rows)].astype(mx.float32)
        mx.eval(score)
        assert time.monotonic() - started <= max_chunk_seconds
        assert mx.get_peak_memory() <= max_peak_bytes
        scores.append(score.tolist())
    if layer_order is None:
        assert reader.checked == reader.parameter_checked == set(reader.expected)
    report = {'complete': True, 'inputs': len(bank), 'layer_order': order,
              'elapsed_s': time.monotonic() - began, 'peak_gpu_gib': mx.get_peak_memory()/1024**3,
              'max_chunk_seconds': maximum_chunk, 'layer_seconds': times,
              'shared_prefix_cache_checks': cache_checks,
              'stored_tensors_verified': len(reader.checked),
              'native_parameters_verified': len(reader.parameter_checked),
              'tensor_bytes_read': reader.bytes_read, 'additional_quantization': False,
              'full_native_output_head': True, 'reasoning_generated': False}
    return scores, report
