"""Pinned, offline Ministral reasoning experiment; never installs a candidate."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / '_pipeline/semantic-lab'
OUT = LAB / 'ministral-reasoning-v5'
MAPPED = LAB / 'ministral-mapped-verification-v2'
RECOVERY = LAB / 'ministral-checkpoint-verification-v1'
PLAN = OUT / 'protocol.json'
TOKENIZER_INSPECTION = OUT / 'tokenizer-inspection.json'
DISCOVERY = LAB / 'model-discovery-v3'
MODEL = LAB / 'models/ministral-3-14b-reasoning-4bit'
sys.path.insert(0, str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import completion_receipt, output_batches
from _scripts.semantic_candidates import bundle_from_run, classification_contract
from _scripts.semantic_model import fingerprint, prediction_record, write_new_json
from ministral_uncached_loader_v1 import sha_uncached, memory_metrics
from ministral_mmap_loader_v2 import load_native_mapped

FORMER_INSTRUCTION = 'Choose exactly one letter-coded category below. Return ONLY its single letter, preserving case, without explanation or punctuation.'
INSTRUCTION = """Choose exactly one letter-coded category below. Your assistant turn
already begins with the native [THINK] token. Continue focused reasoning about the
actual changed object and competing categories using only the supplied evidence
and definitions. Do not repeat the opening token. When ready, emit [/THINK] once,
then ONLY the selected single letter, preserving case, without explanation or
punctuation. Do not output a JSON object, Markdown, or a category name."""
SOURCES = {
    'probe': LAB / 'generic-layerwise-v1/predictions.manifest.json',
    'validation': LAB / 'generic-layerwise-full-v1/predictions.manifest.json',
    'development': LAB / 'development-v31-layerwise.manifest.json',
}
COUNTS = {'probe': 6, 'validation': 133, 'development': 90}
PACKAGES = ('mlx', 'mlx-lm', 'transformers', 'tokenizers', 'numpy')


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return sha_uncached(path)


def emit(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def policy():
    base = read(SOURCES['validation'])
    assert base['policy'].count(FORMER_INSTRUCTION) == 1
    return base['policy'].replace(FORMER_INSTRUCTION, INSTRUCTION), base['label_mapping']


def template(tokenizer, instructions, value):
    tokens = tokenizer.apply_chat_template([
        {'role': 'system', 'content': instructions},
        {'role': 'user', 'content': json.dumps(value, ensure_ascii=False)},
    ], tokenize=True, return_dict=False, add_generation_prompt=True)
    return tokens + tokenizer.encode('[THINK]', add_special_tokens=False)


def tokenizer_inspection():
    """Inspect public tokenizer metadata before weights finish; no model inference."""
    from transformers import AutoTokenizer
    OUT.mkdir(exist_ok=True)
    instructions, mapping = policy()
    raw = read(MODEL / 'tokenizer.json')
    tekken = read(MODEL / 'tekken.json')
    raw_pattern = raw['pre_tokenizer']['pretokenizers'][0]['pattern']['Regex']
    assert raw_pattern == tekken['config']['pattern']
    # The installed Transformers warning is version-based. Its published patch
    # is the same regex already present in this checkpoint's HF and Tekken files.
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True,
                                              fix_mistral_regex=True)
    backend = json.loads(tokenizer.backend_tokenizer.to_str())
    assert backend['pre_tokenizer'] == raw['pre_tokenizer']
    assert tokenizer.eos_token_id == read(MODEL / 'generation_config.json')['eos_token_id'] == 2
    assert tokenizer.encode('[THINK]', add_special_tokens=False) == [34]
    assert tokenizer.encode('[/THINK]', add_special_tokens=False) == [35]
    sentinel = [{'role': 'system', 'content': 'POLICY_SENTINEL'},
                {'role': 'user', 'content': 'SOURCE_SENTINEL'}]
    rendered = tokenizer.apply_chat_template(sentinel, tokenize=False, add_generation_prompt=True)
    assert rendered == '<s>[SYSTEM_PROMPT]POLICY_SENTINEL[/SYSTEM_PROMPT][INST]SOURCE_SENTINEL[/INST]'
    lengths, prompt_hashes = {}, {}
    for split, path in SOURCES.items():
        requests = read(path)['inputs']
        assert len(requests) == COUNTS[split]
        tokens = [template(tokenizer, instructions, request['input']) for request in requests]
        lengths[split] = {'count': len(tokens), 'minimum': min(map(len, tokens)),
                          'maximum': max(map(len, tokens)), 'sum': sum(map(len, tokens))}
        prompt_hashes[split] = fingerprint(tokens)
        for request, prompt in zip(requests, tokens):
            assert fingerprint(request['input']) == request['input_sha256']
            text = tokenizer.apply_chat_template([
                {'role': 'system', 'content': instructions},
                {'role': 'user', 'content': json.dumps(request['input'], ensure_ascii=False)},
            ], tokenize=False, add_generation_prompt=True)
            assert tokenizer.decode(prompt, skip_special_tokens=False) == text + '[THINK]'
    result = {
        'complete': True, 'inference_performed': False,
        'metadata_only_while_download_may_be_running': True,
        'tokenizer_class': type(tokenizer).__name__, 'eos_token_ids': [2],
        'native_thinking_start_ids': [34], 'native_thinking_end_ids': [35],
        'tokenizer_config': {'local_files_only': True, 'fix_mistral_regex': True},
        'hf_regex_matches_native_tekken': True,
        'explicit_regex_fix_leaves_pretokenizer_unchanged': True,
        'all_frozen_prompts_roundtrip_exactly': True,
        'full_prompt_token_lengths': lengths, 'full_prompt_tokens_sha256': prompt_hashes,
        'category_tokens': {name: tokenizer.encode(code, add_special_tokens=False)
                            for name, code in mapping.items()},
        'versions': {name: importlib.metadata.version(name) for name in PACKAGES},
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in
            [Path(__file__), *SOURCES.values(), *[MODEL / name for name in
                ('tokenizer.json', 'tokenizer_config.json', 'tekken.json', 'chat_template.jinja',
                 'config.json', 'generation_config.json', 'special_tokens_map.json')]]},
    }
    write_new_json(TOKENIZER_INSPECTION, result)
    emit({key: value for key, value in result.items() if key not in
          ('artifacts_sha256', 'category_tokens', 'full_prompt_tokens_sha256')})


def check_files():
    plan = read(PLAN)
    assert classification_contract(ROOT) == plan['classification_contract_sha256']
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    for name, version in plan['runtime_versions'].items():
        assert importlib.metadata.version(name) == version, name
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    return plan


def check_model(spec):
    existing = {p.name for p in MODEL.iterdir() if p.is_file()}
    assert existing == set(spec['files_sha256']), 'unexpected or missing model file'
    for name, digest in spec['files_sha256'].items():
        assert sha(MODEL / name) == digest, name
    return {name: ((MODEL / name).stat().st_size, (MODEL / name).stat().st_mtime_ns)
            for name in spec['files_sha256']}


def prepare():
    assert not PLAN.exists()
    mapped = read(MAPPED / 'completion.json')
    assert mapped['complete'] is True
    assert mapped['supervisor']['exit_code'] == 0 and mapped['supervisor']['watchdog_stop'] is None
    assert mapped['all927_stored_text_tensors_and_native_parameters_byte_identical'] is True
    assert mapped['all_native_parameter_pointers_match_verified_storage'] is True
    assert mapped['alignment_copy_tensor_count'] == 109
    assert mapped['alignment_copy_bytes'] == 2742026240
    assert mapped['verification_protocol_sha256'] == sha(MAPPED / 'protocol.json')
    assert mapped['tensor_byte_verification_sha256'] == sha(MAPPED / 'tensor-byte-verification.json')
    downloaded = read(RECOVERY / 'completion.json')
    download_plan = read(DISCOVERY / 'download-plan.json')
    assert downloaded['complete'] is True
    assert downloaded['native_text_model_loaded_strictly'] is True
    assert downloaded['all_public_files_rehashed'] is True
    assert downloaded['verification_protocol_sha256'] == sha(RECOVERY / 'protocol.json')
    assert downloaded['tensor_verification_sha256'] == sha(RECOVERY / 'tensor-verification.json')
    assert downloaded['supervisor']['exit_code'] == 0
    assert downloaded['supervisor']['watchdog_stop'] is None
    assert downloaded['plan_sha256'] == sha(DISCOVERY / 'download-plan.json')
    assert downloaded['model'] == download_plan['model']
    assert downloaded['revision'] == download_plan['revision']
    spec = {'name': downloaded['model'], 'revision': downloaded['revision'],
            'path': str(MODEL), 'files_sha256': downloaded['files_sha256']}
    check_model(spec)
    inspection = read(TOKENIZER_INSPECTION)
    for name, digest in inspection['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    assert inspection['complete'] is True
    instructions, mapping = policy()
    inputs = {}
    artifacts = [Path(__file__), TOKENIZER_INSPECTION,
        DISCOVERY / 'download-plan.json', DISCOVERY / 'download-completion.json',
        RECOVERY / 'completion.json', RECOVERY / 'protocol.json', RECOVERY / 'tensor-verification.json',
        LAB / 'verify_ministral_checkpoint_v1.py',
        LAB / 'ministral_reasoning_v2.py',
        LAB / 'ministral-reasoning-v2/protocol.json',
        LAB / 'ministral-reasoning-v2/probe-predictions.completion.json',
        LAB / 'ministral-reasoning-v2/probe-predictions.jsonl',
        LAB / 'ministral-reasoning-v2/pipeline-completion.json',
        LAB / 'ministral_reasoning_v3.py',
        LAB / 'ministral-reasoning-v3/protocol.json',
        LAB / 'ministral-reasoning-v3/probe-predictions.jsonl',
        LAB / 'ministral-reasoning-v3/probe-predictions.tokens.jsonl',
        LAB / 'ministral-reasoning-v3/probe-predictions.manifest.json',
        LAB / 'ministral-reasoning-v3/probe-predictions.completion.json',
        LAB / 'ministral-reasoning-v3/completed-prefix-reference.json',
        LAB / 'ministral_reasoning_v4.py',
        LAB / 'ministral-reasoning-v4/protocol.json',
        LAB / 'ministral-reasoning-v4/probe-predictions.completion.json',
        LAB / 'ministral_uncached_loader_v1.py', LAB / 'ministral_mmap_loader_v2.py',
        LAB / 'verify_ministral_mapped_v2.py',
        MAPPED / 'protocol.json', MAPPED / 'completion.json',
        MAPPED / 'tensor-byte-verification.json',
        LAB / 'ministral-mmap-preflight-v1/completion.json',
        LAB / 'ministral-mapped-verification-v1/completion.json',
        LAB / 'ministral-uncached-verification-v2/completion.json',
        LAB / 'replay_frozen_candidates.py', LAB / 'expanded-training-v1/manifest.json',
        ROOT / '_scripts/semantic_candidates.py', ROOT / '_scripts/semantic_model.py',
        ROOT / '_scripts/run_layerwise_classification.py',
        ROOT / '_scripts/score_semantic_classification.py']
    for split, source in SOURCES.items():
        requests = read(source)['inputs']
        assert len(requests) == COUNTS[split]
        assert all(set(r['input']) == {'product', 'title', 'release_context', 'evidence'} for r in requests)
        target = OUT / (split + '-inputs.json')
        write_new_json(target, requests)
        inputs[split] = str(target.relative_to(ROOT))
        artifacts.extend([source, target])
    runtime = LAB / 'venv/lib/python3.11/site-packages'
    artifacts.extend(runtime / name for name in [
        'mlx_lm/utils.py', 'mlx_lm/models/mistral3.py', 'mlx_lm/models/ministral3.py',
        'mlx_lm/models/base.py', 'mlx_lm/models/cache.py', 'mlx_lm/models/rope_utils.py',
        'mlx_lm/tokenizer_utils.py', 'mlx_lm/sample_utils.py',
        'transformers/tokenization_utils_tokenizers.py',
    ])
    plan = {
        'version': 5, 'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Different model-family development experiment, not independent acceptance',
        'checkpoint_verification': {'receipt': str((RECOVERY / 'completion.json').relative_to(ROOT)), 'receipt_sha256': sha(RECOVERY / 'completion.json'), 'public_index_valid_for_conversion': False, 'native_text_model_loaded_strictly': True, 'original_failed_download_receipt_preserved': True, 'checkpoint_files_modified': False},
        'method': 'Native MLX Ministral3 text execution with program-supplied native assistant [THINK] prefix; model must generate nonempty reasoning, its closing boundary, one final category and EOS. Taxonomy, original evidence, rules and synthetic examples remain unchanged.',
        'prior_failure_preserved': 'v3 completed one reasoning response before the disk reserve; v4 failed after loading; uncached copied loading also crossed the reserve; strict zero-copy failed on a misaligned tensor. All failures remain intact.',
        'weight_storage': 'Read-only checkpoint files privately mapped through documented mx.from_dlpack(copy=False) for818 tensors; copy only the predeclared109 misaligned uint32 tensors (2742026240 bytes). All927 stored tensors and native parameters must retain identical raw bytes and verified storage pointers before and after inference. Native strict creation and forward unchanged; no precision conversion or extra copy.',
        'mapped_loader_receipt_sha256': sha(MAPPED / 'completion.json'),
        'cache_strategy': 'Keep only one record cache; recompute the identical full policy prefix with identical chunk boundaries per record, then discard all cache and temporary logits before the next record. No evidence truncation or cache quantization.',
        'execution_comparison': 'The first fully completed probe row must reproduce all1237 generated tokens of the completed v3 row; this is only a numerical execution check on a failed resource run, not a semantic quality gate.',
        'policy': instructions, 'label_mapping': mapping, 'model': spec, 'inputs': inputs,
        'classification_contract_sha256': classification_contract(ROOT),
        'runtime_versions': inspection['versions'],
        'tokenizer_config': inspection['tokenizer_config'],
        'decoding': {'temperature': 1.0, 'top_p': 0.95, 'top_k': 0, 'min_p': 0.0,
            'seed_method': 'First eight SHA256 hex digits of ministral-reasoning-v1: plus input_sha256, reseeded per input',
            'eos_token_ids': [2], 'thinking_tokens': [34, 35],
            'assistant_generation_prefix': '[THINK]', 'assistant_generation_prefix_ids': [34],
            'prefix_provenance': 'The opening native token is supplied in the prompt, not claimed as generated. raw_output and token stream contain only model-generated continuation.',
            'acceptance': 'Model EOS required; continuation must complete nonempty native reasoning with exactly one closing [/THINK] and then exactly one category code. No forced closing token, code forcing, output repair, retries, or truncated reasoning acceptance.'},
        'resources': {'chunk_tokens': 32, 'max_chunk_seconds': 45, 'max_output_tokens': 3072,
            'record_seconds': 300, 'max_gpu_peak_bytes': 10 * 1024**3,
            'cache_limit_bytes': 128 * 1024**2, 'heartbeat_seconds': 120,
            'minimum_disk_reserve_bytes': 5 * 1024**3,
            'probe_total_seconds': 2100, 'validation_total_seconds': 40500,
            'development_total_seconds': 27600},
        'probe_gate': 'All six original resource samples must finish at EOS, parse validly, and pass final parent receipt plus production packaging/application replay. No label-based probe selection.',
        'expansion_minimum_exclusive': 96,
        'old90_gate': 'Only complete original133 with strictly more than96 exact agreements and valid application replay may extend to old90 using identical method.',
        'preclassified_rule': 'Retain the existing deterministic non-event branch; report its count separately from model EOS completions. It is not a failed-output fallback.',
        'failure_rule': 'Preserve all outputs, with every sampled token flushed to a source-bound supplementary stream. Any invalid or missing record makes the run incomplete; failed inputs stay in the full scoring denominator. Resource failures stop the child.',
        'all_original_sources_preserved': True, 'old_labels_changed': False,
        'new_independent_samples_selected': False, 'candidate_installed': False,
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in artifacts},
    }
    write_new_json(PLAN, plan)
    emit({'protocol_frozen': True, 'expansion_minimum_exclusive': 96,
          'model': spec['name'], 'protocol_sha256': sha(PLAN)})


def parse_final(raw, mapping):
    # Interpret continuation of the explicitly prefilled native assistant turn.
    # raw_output remains the exact generated continuation; no generated text is repaired.
    final = '[THINK]' + raw.strip()
    thought = False
    if final.startswith('[THINK]'):
        if final.count('[THINK]') != 1 or final.count('[/THINK]') != 1:
            raise ValueError('malformed native reasoning boundary')
        reasoning, final = final[len('[THINK]'):].split('[/THINK]')
        if not reasoning.strip():
            raise ValueError('empty native reasoning block')
        thought = True
        final = final.strip()
    reverse = {code: name for name, code in mapping.items()}
    if final not in reverse:
        raise ValueError('final answer is not exactly one allowed category code')
    return reverse[final], thought


def infer(manifest):
    import mlx.core as mx
    from mlx_lm.utils import load_tokenizer
    from mlx_lm.models.cache import make_prompt_cache
    from mlx_lm.sample_utils import make_sampler

    plan = check_files()
    spec, limits = plan['model'], plan['resources']
    emit({'stage': 'verifying-pinned-checkpoint'})
    stats = check_model(spec)
    mx.set_memory_limit(limits['max_gpu_peak_bytes'])
    mx.set_cache_limit(limits['cache_limit_bytes'])
    model, config, load_report, mapping_owner = load_native_mapped(emit=emit,
        max_gpu_bytes=limits['max_gpu_peak_bytes'])
    reference = read(MAPPED / 'tensor-byte-verification.json')
    assert load_report['tensor_sha256'] == reference['tensor_sha256']
    assert load_report['alignment_copy_names_and_bytes'] == reference['alignment_copy_names_and_bytes']
    tokenizer = load_tokenizer(MODEL, plan['tokenizer_config'], eos_token_ids=config.get('eos_token_id'))
    write_new_json(Path(manifest['output_path']).with_suffix('.load-verification.json'), load_report)
    assert type(model).__module__ == 'mlx_lm.models.mistral3'
    assert type(model.language_model).__module__ == 'mlx_lm.models.ministral3'
    assert len(model.layers) == 40
    assert set(tokenizer.eos_token_ids) == set(plan['decoding']['eos_token_ids'])
    assert mx.get_peak_memory() <= limits['max_gpu_peak_bytes']
    emit({'stage': 'model-loaded', 'active_gpu_gib': mx.get_active_memory()/1024**3})
    sampler = make_sampler(temp=plan['decoding']['temperature'], top_p=plan['decoding']['top_p'])
    requests = manifest['inputs']
    prompts = [template(tokenizer, manifest['policy'], r['input']) for r in requests]
    assert fingerprint(prompts) == read(TOKENIZER_INSPECTION)['full_prompt_tokens_sha256'][manifest['split']]
    sentinel = template(tokenizer, manifest['policy'], {'sentinel': 'CHRONOLOG_POLICY_BOUNDARY'})
    prefix = []
    for offset, token in enumerate(sentinel):
        if not all(offset < len(prompt) and prompt[offset] == token for prompt in prompts):
            break
        prefix.append(token)
    assert prefix and all(len(prompt) > len(prefix) for prompt in prompts)

    def forward(tokens, cache, deadline=None):
        assert tokens
        for start in range(0, len(tokens), limits['chunk_tokens']):
            began = time.monotonic()
            # Use the unmodified native model call, including its own final head.
            logits = model(mx.array(tokens[start:start+limits['chunk_tokens']])[None], cache=cache)[0, -1]
            mx.eval(logits, [entry.state for entry in cache])
            if time.monotonic()-began > limits['max_chunk_seconds']:
                raise TimeoutError('fixed native forward deadline')
            if deadline is not None and time.monotonic() > deadline:
                raise TimeoutError('fixed per-record deadline')
            if mx.get_peak_memory() > limits['max_gpu_peak_bytes']:
                raise MemoryError('fixed GPU peak bound')
            if len(tokens) > limits['chunk_tokens'] and (start // limits['chunk_tokens']) % 32 == 0:
                emit({'stage': 'prefilling', 'tokens_done': min(start+limits['chunk_tokens'], len(tokens)),
                      'tokens_total': len(tokens)})
        return logits

    emit({'stage': 'prefix-plan-ready', 'tokens': len(prefix),
          'cache_strategy': 'recompute full prefix per record; one cache only'})
    eos = set(plan['decoding']['eos_token_ids'])
    with Path(manifest['output_path']).open('x') as output, Path(manifest['output_path']).with_suffix('.tokens.jsonl').open('x') as token_stream:
        token_stream.write(json.dumps({'run_manifest_sha256': fingerprint(manifest),
            'purpose': 'Supplementary raw sampled token log, never a prediction or completion receipt'}) + '\n')
        token_stream.flush()
        for number, (request, prompt) in enumerate(zip(requests, prompts), 1):
            began = time.monotonic()
            tokens, predictions = [], []
            termination, error, used_thinking = None, None, False
            resource_error = None
            seed = int(hashlib.sha256(('ministral-reasoning-v1:' + request['input_sha256']).encode()).hexdigest()[:8], 16)
            if request['preclassified'] == 'skip':
                theme = 'skip'
                termination = 'deterministic-non-event'
            else:
                mx.random.seed(seed)
                active = make_prompt_cache(model)
                logits = logprobs = chosen = None
                try:
                    forward(prefix, active, began + limits['record_seconds'])
                    assert [entry.offset for entry in active] == [len(prefix)] * 40
                    logits = forward(prompt[len(prefix):], active, began + limits['record_seconds'])
                    for offset in range(limits['max_output_tokens'] + 1):
                        logprobs = logits - mx.logsumexp(logits)
                        chosen = sampler(logprobs)
                        mx.eval(chosen)
                        token = int(chosen.item())
                        token_stream.write(json.dumps({'id': request['id'], 'position': offset, 'token': token}) + '\n')
                        token_stream.flush()
                        if time.monotonic()-began > limits['record_seconds']:
                            raise TimeoutError('fixed per-record deadline')
                        if token in eos:
                            termination = 'eos'
                            break
                        if offset == limits['max_output_tokens']:
                            break
                        tokens.append(token)
                        if len(tokens) % 32 == 0:
                            emit({'stage': 'generating', 'record': number, 'total': len(requests),
                                  'tokens': len(tokens), 'elapsed_s': round(time.monotonic()-began, 1)})
                        logits = forward([token], active, began + limits['record_seconds'])
                except Exception as exc:
                    resource_error = exc
                    error = type(exc).__name__ + ': ' + str(exc)
                finally:
                    del active, logits, logprobs, chosen
                    mx.clear_cache()
                if termination != 'eos' and not error:
                    error = 'output budget exhausted before model EOS'
            raw = tokenizer.decode(tokens, skip_special_tokens=False)
            if not error and termination == 'eos':
                try:
                    theme, used_thinking = parse_final(raw, manifest['label_mapping'])
                except ValueError as exc:
                    error = str(exc)
            if not error:
                reason = ('Existing deterministic non-event contract; not a model prediction.'
                          if termination == 'deterministic-non-event' else
                          'Native EOS-complete model reasoning and exact final category; automated candidate only.')
                predictions = [prediction_record(request, {'theme': theme, 'reason': reason},
                                                 manifest['policy'], manifest['model'])]
            row = {'ids': [request['id']], 'card_id': request['card_id'],
                'source_sha256': request['source_sha256'], 'input_sha256': request['input_sha256'],
                'raw_output': raw, 'output_token_ids': tokens, 'predictions': predictions,
                'validation_error': error, 'termination': termination, 'used_native_thinking': used_thinking,
                'generated_tokens': len(tokens), 'seed': seed,
                'elapsed_s': round(time.monotonic()-began, 3)}
            output.write(json.dumps(row, ensure_ascii=False) + '\n')
            output.flush()
            emit({'stage': 'record-complete', 'completed': number, 'total': len(requests),
                  'valid': not error, 'termination': termination, 'tokens': len(tokens),
                  'elapsed_s': row['elapsed_s'], 'error': error,
                  'active_gpu_gib_after_cache_release': mx.get_active_memory()/1024**3})
            if resource_error is not None:
                raise resource_error
    final_parameters = mapping_owner.verify_native_parameters(model)
    assert final_parameters['tensor_sha256'] == load_report['tensor_sha256']
    for name, stat in stats.items():
        assert ((MODEL / name).stat().st_size, (MODEL / name).stat().st_mtime_ns) == stat
        assert sha(MODEL / name) == plan['model']['files_sha256'][name]
    write_new_json(Path(manifest['output_path']).with_suffix('.final-weight-verification.json'), final_parameters)
    return {'peak_gpu_gib': mx.get_peak_memory()/1024**3,
            'native_layer_count': len(model.layers), 'prefix_cache_reused': False,
            'one_record_cache_at_a_time': True,
            'native_weights_byte_identical_before_after': True,
            'all927_native_parameter_pointers_match_verified_storage_before_after': True,
            **memory_metrics()}


def worker(path):
    plan = check_files()
    manifest = read(path)
    assert manifest['protocol_sha256'] == sha(PLAN)
    assert manifest['inputs'] == read(ROOT / plan['inputs'][manifest['split']])
    assert manifest['policy'] == plan['policy'] and manifest['label_mapping'] == plan['label_mapping']
    assert manifest['resources'] == plan['resources']
    target = Path(manifest['output_path'])
    assert target == OUT / (manifest['split'] + '-predictions.jsonl')
    assert not target.exists()
    stop, metrics = None, {}
    try:
        metrics = infer(manifest)
    except Exception as exc:
        stop = type(exc).__name__ + ': ' + str(exc)
        emit({'stage': 'worker-stopped', 'stop': stop})
    rows = output_batches(target)
    valid = sum(len(row['predictions']) for row in rows)
    complete = valid == len(manifest['inputs']) and not stop
    receipt = completion_receipt(manifest, rows, complete,
        stop or (None if complete else 'invalid or missing predictions'),
        modeled_eos_completions=sum(row['termination'] == 'eos' for row in rows),
        deterministic_non_events=sum(row['termination'] == 'deterministic-non-event' for row in rows),
        native_thinking_completions=sum(row['used_native_thinking'] for row in rows), **metrics)
    stream = target.with_suffix('.tokens.jsonl')
    receipt['sampled_token_stream_sha256'] = sha(stream) if stream.exists() else None
    write_new_json(target.with_suffix('.worker-completion.json'), receipt)
    emit(receipt)
    return 0 if complete else 2


def supervise(command, limits, split):
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ)
    began = last = time.monotonic()
    stop = None
    while process.poll() is None:
        for key, _ in selector.select(timeout=1):
            data = os.read(key.fileobj.fileno(), 65536)
            if data:
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
                last = time.monotonic()
        if time.monotonic()-last > limits['heartbeat_seconds']:
            stop = 'fixed worker heartbeat deadline'
        if time.monotonic()-began > limits[split + '_total_seconds']:
            stop = 'fixed total inference deadline'
        if shutil.disk_usage(LAB).free < limits['minimum_disk_reserve_bytes']:
            stop = 'fixed free-disk reserve crossed'
        if stop:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            break
    remaining = process.stdout.read()
    if remaining:
        sys.stdout.buffer.write(remaining)
        sys.stdout.buffer.flush()
    selector.close()
    process.stdout.close()
    return {'exit_code': process.returncode, 'watchdog_stop': stop,
            'elapsed_s': round(time.monotonic()-began, 3),
            'free_disk_bytes': shutil.disk_usage(LAB).free}


def run(split):
    plan = check_files()
    if split != 'probe':
        previous = 'probe' if split == 'validation' else 'validation'
        gate = read(OUT / (previous + '-verification.json'))
        assert gate['passed'] is True and gate['protocol_sha256'] == sha(PLAN)
    if split == 'development':
        result = read(OUT / 'validation-result.json')
        assert result['complete'] is True and result['predeclared_expansion_gate_passed'] is True
        assert result['protocol_sha256'] == sha(PLAN)
    target = OUT / (split + '-predictions.jsonl')
    for suffix in ('.jsonl', '.manifest.json', '.worker-completion.json', '.completion.json', '.supervisor.json', '.tokens.jsonl'):
        assert not target.with_suffix(suffix).exists()
    identity = {key: plan['model'][key] for key in ('name', 'revision')}
    identity.update(runtime='; '.join(f'{name} {version}' for name, version in plan['runtime_versions'].items()) + '; native unmodified model forward; no additional quantization',
                    decoding=plan['decoding'], method_protocol_sha256=sha(PLAN))
    manifest = {'purpose': 'development', 'split': split, 'protocol_sha256': sha(PLAN),
        'output_path': str(target), 'completion_contract': 'source-bound-completion-v1',
        'classification_contract_sha256': plan['classification_contract_sha256'],
        'input_file_sha256': read(SOURCES[split])['input_file_sha256'],
        'inputs': read(ROOT / plan['inputs'][split]), 'policy': plan['policy'],
        'policy_sha256': hashlib.sha256(plan['policy'].encode()).hexdigest(),
        'label_mapping': plan['label_mapping'], 'model': identity,
        'model_files_sha256': plan['model']['files_sha256'], 'resources': plan['resources'],
        'dry_run': False, 'scope': 'Automatic development candidate only; no review grants or installation'}
    path = target.with_suffix('.manifest.json')
    write_new_json(path, manifest)
    status = supervise([sys.executable, str(Path(__file__)), 'worker', '--manifest', str(path)],
                       plan['resources'], split)
    write_new_json(target.with_suffix('.supervisor.json'), status)
    receipt_path = target.with_suffix('.worker-completion.json')
    receipt = read(receipt_path) if receipt_path.exists() else {'complete': False, 'stop': 'worker exited without receipt'}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        receipt.update(complete=False, stop=status['watchdog_stop'] or receipt.get('stop') or 'worker failure')
    receipt['supervisor'] = status
    write_new_json(target.with_suffix('.completion.json'), receipt)
    emit({'complete': receipt['complete'], **status})
    return 0 if receipt['complete'] else 2


def verify(split):
    plan = check_files()
    target = OUT / (split + '-predictions.jsonl')
    manifest = read(target.with_suffix('.manifest.json'))
    receipt = read(target.with_suffix('.completion.json'))
    rows = output_batches(target)
    assert receipt['sampled_token_stream_sha256'] == sha(target.with_suffix('.tokens.jsonl'))
    assert receipt['native_weights_byte_identical_before_after'] is True
    assert receipt['all927_native_parameter_pointers_match_verified_storage_before_after'] is True
    initial_weights = read(target.with_suffix('.load-verification.json'))
    final_weights = read(target.with_suffix('.final-weight-verification.json'))
    assert initial_weights['tensor_sha256'] == final_weights['tensor_sha256'] == read(MAPPED / 'tensor-byte-verification.json')['tensor_sha256']
    assert initial_weights['alignment_copy_names_and_bytes'] == final_weights['alignment_copy_names_and_bytes'] == read(MAPPED / 'tensor-byte-verification.json')['alignment_copy_names_and_bytes']
    token_rows = output_batches(target.with_suffix('.tokens.jsonl'))
    assert token_rows[0]['run_manifest_sha256'] == fingerprint(manifest)
    by_id = {request['id']: [] for request in manifest['inputs']}
    for row in token_rows[1:]:
        assert row['position'] == len(by_id[row['id']])
        by_id[row['id']].append(row['token'])
    bundle = bundle_from_run(manifest, rows, ROOT, load_theme_vocabulary(ROOT / '_scripts/themes.yaml'), completion=receipt)
    assert len(bundle['predictions']) == COUNTS[split]
    for request, row in zip(manifest['inputs'], rows):
        assert row['source_sha256'] == request['source_sha256']
        assert row['input_sha256'] == request['input_sha256']
        assert not row['validation_error']
        if request['preclassified']:
            assert row['termination'] == 'deterministic-non-event' and row['generated_tokens'] == 0
            assert not by_id[request['id']]
        else:
            assert row['termination'] == 'eos'
            assert by_id[request['id']] == row['output_token_ids'] + [2]
            theme, thought = parse_final(row['raw_output'], manifest['label_mapping'])
            assert theme == row['predictions'][0]['theme'] and thought == row['used_native_thinking']
    if split == 'probe':
        reference = read(LAB / 'ministral-reasoning-v3/completed-prefix-reference.json')
        assert manifest['policy_sha256'] == reference['policy_sha256']
        first = next(row for row in rows if row['card_id'] == reference['card_id'])
        assert first['input_sha256'] == reference['input_sha256']
        assert fingerprint(first['output_token_ids']) == reference['generated_token_ids_sha256']
        assert first['generated_tokens'] == reference['generated_tokens'] == 1237
    app = read(OUT / (split + '-application.json'))
    assert app['exact_output_replay'] is True and app['source_fingerprints_preserved'] is True
    assert app['editorial_reviews_supplied'] == 0 and app['production_bundle_installed'] is False
    write_new_json(OUT / (split + '-verification.json'), {
        'passed': True, 'purpose': 'Resource execution, source binding and application fidelity, not quality acceptance',
        'count': COUNTS[split], 'all_model_outputs_ended_at_eos': True,
        'single_cache_strategy': True,
        'native_weights_byte_identical_before_after': True,
        'all927_native_parameter_pointers_match_verified_storage_before_after': True,
        'probe_reference1237_tokens_exact': True if split == 'probe' else None,
        'modeled_eos_completions': receipt['modeled_eos_completions'],
        'deterministic_non_events': receipt['deterministic_non_events'],
        'native_thinking_completions': receipt['native_thinking_completions'],
        'production_application_replay_passed': True, 'editorial_reviews_supplied': 0,
        'protocol_sha256': sha(PLAN), 'completion_sha256': sha(target.with_suffix('.completion.json')),
        'application_sha256': sha(OUT / (split + '-application.json')),
        'candidate_installed': False, 'new_independent_samples_selected': False,
    })
    emit({'verified': split, 'count': COUNTS[split]})


def score_validation():
    plan = check_files()
    target = OUT / 'validation-predictions.jsonl'
    manifest = read(target.with_suffix('.manifest.json'))
    rows = output_batches(target)
    complete, rejection = True, None
    try:
        bundle = bundle_from_run(manifest, rows, ROOT, load_theme_vocabulary(ROOT / '_scripts/themes.yaml'),
                                 completion=read(target.with_suffix('.completion.json')))
    except ValueError as exc:
        complete, rejection, bundle = False, str(exc), {'predictions': []}
    base = read(LAB / 'expanded-training-v1/manifest.json')
    ids = set(base['validation_ids'])
    expected = {row['card_id']: row for row in base['training_inputs'] if row['card_id'] in ids}
    assert len(expected) == len(manifest['inputs']) == 133
    for request in manifest['inputs']:
        assert all(request[key] == expected[request['card_id']][key] for key in ('input', 'source_sha256', 'input_sha256'))
    predictions = {row['card_id']: row['theme'] for row in bundle['predictions']}
    cases = [{'card_id': cid, 'expected': row['theme'], 'prediction': predictions.get(cid),
              'correct': row['theme'] == predictions.get(cid)} for cid, row in expected.items()]
    correct = sum(row['correct'] for row in cases)
    result = {'purpose': 'Grouped development; not independent quality acceptance',
        'complete': complete, 'sample_size': 133, 'valid_predictions': len(predictions),
        'correct': correct, 'agreement_over_full_validation': correct/133, 'application_rejection': rejection,
        'predeclared_expansion_gate_passed': complete and correct > plan['expansion_minimum_exclusive'],
        'expansion_minimum_exclusive': plan['expansion_minimum_exclusive'],
        'cases': cases, 'protocol_sha256': sha(PLAN), 'old_labels_changed': False,
        'new_independent_samples_selected': False, 'candidate_installed': False}
    write_new_json(OUT / 'validation-result.json', result)
    emit({key: value for key, value in result.items() if key != 'cases'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inspect-tokenizer', 'prepare', 'run', 'worker', 'verify', 'score-validation'])
    parser.add_argument('--split', choices=list(COUNTS))
    parser.add_argument('--manifest', type=Path)
    args = parser.parse_args()
    if args.action == 'inspect-tokenizer':
        tokenizer_inspection()
    elif args.action == 'prepare':
        prepare()
    elif args.action == 'worker':
        return worker(args.manifest)
    elif args.action == 'score-validation':
        score_validation()
    else:
        if not args.split:
            parser.error('--split required')
        return run(args.split) if args.action == 'run' else verify(args.split)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
