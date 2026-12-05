"""Compare bounded native and layerwise execution on a two-layer diagnostic model."""
from datetime import datetime, timezone
import copy
import gc
import importlib.metadata
from pathlib import Path
import sys

from ministral_reasoning_v5 import ROOT, LAB, MODEL, RECOVERY, MAPPED, read, sha, emit, supervise
from _scripts.semantic_model import write_new_json

OUT = LAB / 'ministral-layerwise-equivalence-v2'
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
    import mlx.nn as nn
    import numpy as np
    from mlx.utils import tree_flatten
    from mlx_lm.models.ministral3 import Model, ModelArgs
    from mlx_lm.models.cache import make_prompt_cache
    from mlx_lm.utils import infer_quant_config
    from ministral_layerwise_backend_v2 import TensorReader, evaluate, cache_sha
    from ministral_uncached_loader_v1 import tensor_sha
    plan = checked_plan()
    ready = read(MAPPED / 'completion.json')
    assert ready['complete'] is True and ready['supervisor']['exit_code'] == 0
    hashes = read(MAPPED / 'tensor-byte-verification.json')['tensor_sha256']
    for name, digest in ready['files_sha256'].items():
        emit({'stage': 'verifying-pinned-file', 'file': name})
        assert sha(MODEL / name) == digest
    mx.set_memory_limit(plan['resources']['max_gpu_peak_bytes'])
    mx.set_cache_limit(128 * 1024**2)
    reader = TensorReader(hashes)
    args = copy.deepcopy(reader.args)
    args.num_hidden_layers = len(plan['source_layer_order'])
    args.layer_types = ['full_attention'] * args.num_hidden_layers
    native = Model(args)
    source_names = {}
    for name in reader.tensors:
        if '.layers.' not in name:
            source_names[name.removeprefix('language_model.')] = name
    for target_layer, source_layer in enumerate(plan['source_layer_order']):
        prefix = f'language_model.model.layers.{source_layer}.'
        for name in reader.tensors:
            if name.startswith(prefix):
                source_names[f'model.layers.{target_layer}.' + name[len(prefix):]] = name
    weights = {name: reader.read(source) for name, source in source_names.items()}
    nn.quantize(native, **reader.quant,
        class_predicate=lambda path, module: infer_quant_config(path, module, weights)
        if path + '.scales' in weights else False)
    native.load_weights(list(weights.items()), strict=True)
    native.eval()
    mx.eval(native.parameters())
    assert set(dict(tree_flatten(native.parameters()))) == set(source_names)
    for name, value in tree_flatten(native.parameters()):
        assert tensor_sha(value) == hashes[source_names[name]]
    emit({'stage': 'native-diagnostic-loaded', 'layers': args.num_hidden_layers,
          'parameters': len(source_names), 'peak_gpu_gib': mx.get_peak_memory()/1024**3})
    cache = make_prompt_cache(native)

    def forward(tokens, active):
        for start in range(0, len(tokens), plan['chunk_tokens']):
            logits = native(mx.array(tokens[start:start + plan['chunk_tokens']])[None], cache=active)
            mx.eval(logits, [item.state for item in active])
        return logits[0, -1].astype(mx.float32)

    forward(plan['prefix_tokens'], cache)
    before = [cache_sha(item) for item in cache]
    expected = []
    for tokens in plan['suffix_tokens']:
        active = copy.deepcopy(cache)
        output = forward(tokens, active)
        mx.eval(output)
        expected.append(np.array(output, copy=True))
        del active, output
    assert [cache_sha(item) for item in cache] == before
    expected = np.stack(expected)
    np.save(OUT / 'native-logits.npy', expected)
    del native, weights, cache
    gc.collect()
    mx.clear_cache()
    reader = TensorReader(hashes)
    actual, report = evaluate(reader, plan['prefix_tokens'], plan['suffix_tokens'],
        list(range(reader.args.vocab_size)), chunk_tokens=plan['chunk_tokens'],
        max_chunk_seconds=45, max_layer_seconds=180,
        max_peak_bytes=plan['resources']['max_gpu_peak_bytes'], emit=emit,
        layer_order=plan['source_layer_order'])
    actual = np.asarray(actual, dtype=np.float32)
    np.save(OUT / 'layerwise-logits.npy', actual)
    summary = {'bitwise_equal': bool(np.array_equal(actual, expected)),
               'maximum_absolute_error': float(np.max(np.abs(actual - expected))),
               'values_compared': int(actual.size), 'shape': list(actual.shape),
               'native_logits_sha256': sha(OUT / 'native-logits.npy'),
               'layerwise_logits_sha256': sha(OUT / 'layerwise-logits.npy'),
               'layerwise_report': report}
    write_new_json(OUT / 'comparison.json', summary)
    assert summary['bitwise_equal'], 'predeclared bitwise native-logit check failed'
    checked_plan()
    result = {'complete': True, 'protocol_sha256': sha(PLAN),
              'comparison_sha256': sha(OUT / 'comparison.json'),
              'all262144_full_vocabulary_logits_bitwise_equal': True,
              'diagnostic_only_two_original_layers': plan['source_layer_order'],
              'full40_layer_equivalence_not_claimed': True,
              'original_text_tensors_unmodified': True,
              'quality_score_not_computed': True, 'candidate_installed': False,
              'peak_gpu_gib': mx.get_peak_memory()/1024**3}
    write_new_json(OUT / 'worker-completion.json', result)
    emit(result)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker()
        return 0
    OUT.mkdir(exist_ok=True)
    assert not PLAN.exists()
    runtime = LAB / 'venv/lib/python3.11/site-packages'
    files = [Path(__file__), LAB / 'ministral_layerwise_backend_v2.py',
        LAB / 'ministral_layerwise_backend_v1.py', LAB / 'verify_ministral_layerwise_v1.py',
        LAB / 'ministral-layerwise-equivalence-v1/completion.json',
        LAB / 'ministral-layerwise-equivalence-v1/run.log',
        LAB / 'ministral_uncached_loader_v1.py', LAB / 'ministral_reasoning_v5.py',
        MAPPED / 'completion.json', MAPPED / 'tensor-byte-verification.json',
        RECOVERY / 'tensor-verification.json', LAB / 'ministral-reasoning-v5/resource-failure-conclusion.json',
        runtime / 'mlx_lm/models/ministral3.py', runtime / 'mlx_lm/models/mistral3.py',
        runtime / 'mlx_lm/models/base.py', runtime / 'mlx_lm/models/cache.py',
        runtime / 'mlx_lm/models/rope_utils.py', runtime / 'mlx_lm/utils.py']
    limits = {'max_gpu_peak_bytes': 3 * 1024**3, 'minimum_disk_reserve_bytes': 5 * 1024**3,
              'heartbeat_seconds': 120, 'probe_total_seconds': 600}
    write_new_json(PLAN, {'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Bounded numerical diagnostic for a separate direct-logit method, never a continuation or repair of incomplete reasoning.',
        'method': 'Compare the original native architecture with a two-layer instance containing unchanged original layers0 and39, original full embedding, norm and full131072-token output head, against sequential layer execution of exactly those components.',
        'prior_attempt_preserved': 'v1 native diagnostic loaded, then cache hashing rejected scalar metadata. v2 only includes those scalars in the fingerprint; model arithmetic and exact comparison criterion unchanged.',
        'source_layer_order': [0, 39], 'prefix_tokens': [1] + list(range(1100, 1164)),
        'suffix_tokens': [list(range(5012, 5049)), list(range(6012, 6017))],
        'chunk_tokens': 32, 'acceptance': 'Both full vocabulary logit vectors must be bitwise equal. No tolerance relaxation in this run.',
        'limitations': 'This verifies native chunking, masks, position scaling, shared cache isolation, strict stored weights and full output-head arithmetic on two layers; it cannot prove full40-layer model quality.',
        'resources': limits, 'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in files},
        'runtime_versions': {name: importlib.metadata.version(name) for name in ('mlx', 'mlx-lm', 'numpy')},
    })
    status = supervise([sys.executable, str(Path(__file__)), '--worker'], limits, 'probe')
    write_new_json(OUT / 'supervisor.json', status)
    result = read(OUT / 'worker-completion.json') if (OUT / 'worker-completion.json').exists() else {'complete': False}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        result.update(complete=False, stop=status['watchdog_stop'] or 'numerical verification worker failed')
    result['supervisor'] = status
    write_new_json(OUT / 'completion.json', result)
    emit({'complete': result['complete'], **status})
    return 0 if result['complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
