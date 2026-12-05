#!/usr/bin/env python3
"""Run source-bound offline theme classification with a local Qwen3.5 model.

Weights stay unchanged and are loaded one layer at a time. Every input retains
its full evidence and an independent cache. This command never downloads a
model, installs a candidate bundle, grants review, or changes published cards.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import selectors
import string
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from _scripts.common import read_yaml
from _scripts.run_semantic_classification import input_cards, sha256_file
from _scripts.semantic_candidates import classification_contract
from _scripts.semantic_model import (
    RUBRIC, build_policy, fingerprint, prediction_record, prepare_request, write_new_json,
)


def symbol_policy(themes, examples):
    build_policy(themes, examples)  # Validate the shared public vocabulary/examples.
    names = [*themes, 'skip']
    if 'skip' in themes or len(names) > len(string.ascii_letters):
        raise ValueError('symbolic vocabulary requires distinct single-letter labels')
    letters = string.ascii_uppercase + string.ascii_lowercase
    mapping = {name: letters[i] for i, name in enumerate(names)}
    definitions = [f'{mapping[slug]} ({spec["display_name"]}): {spec["definition"]} '
                   f'Exclude: {spec.get("excludes", "")} {spec.get("primary_boundary", "")}'
                   for slug, spec in themes.items()]
    definitions.append(f'{mapping["skip"]} (Non-event): No standalone change, as defined above.')
    policy = RUBRIC.split('Return a JSON array', 1)[0]
    policy += '\nChoose exactly one letter-coded category below. Return ONLY its single letter, preserving case, without explanation or punctuation.\n'
    policy += '\n'.join(definitions)
    policy += '\nSynthetic examples, not archive evidence:\n'
    policy += '\n'.join(json.dumps({'text': row['text'], 'category': mapping[row['theme']]},
                                   ensure_ascii=False) for row in examples)
    policy += (ROOT/'_pipeline/semantic-lab/boundary-policy-v1/decision-guidance.txt').read_text()
    return policy, mapping


def prepare_inputs(cards, releases, purpose, max_input_chars):
    if max_input_chars < 1:
        raise ValueError('input limit must be positive')
    omitted = sum(card.get('kind') == 'digest' for card in cards)
    if purpose == 'confirmatory' and omitted:
        raise ValueError('confirmatory runs cannot omit mixed digests from the supplied sample')
    ordinary = [card for card in cards if card.get('kind') != 'digest']
    if not ordinary or len({card['card_id'] for card in ordinary}) != len(ordinary):
        raise ValueError('input must contain distinct ordinary cards')
    if len({release['release_id'] for release in releases}) != len(releases):
        raise ValueError('duplicate source release')
    by_release = {release['release_id']: release for release in releases}
    requests = []
    for index, card in enumerate(ordinary):
        if card['source_release'] not in by_release:
            raise ValueError(f'missing release context: {card["card_id"]}')
        request = {'id': index, **prepare_request(card, by_release[card['source_release']])}
        if len(json.dumps(request['input'], ensure_ascii=False)) > max_input_chars:
            raise ValueError(f'{card["card_id"]} exceeds the input limit; evidence must not be truncated')
        requests.append(request)
    return requests, omitted


def token_batches(prompts, max_records, max_tokens):
    if min(max_records, max_tokens) < 1:
        raise ValueError('batch limits must be positive')
    groups, group, total = [], [], 0
    for index, prompt in enumerate(prompts):
        if not prompt or len(prompt) > max_tokens:
            raise ValueError('one complete prompt exceeds the token budget; evidence must not be truncated')
        if group and (len(group) == max_records or total + len(prompt) > max_tokens):
            groups.append(group)
            group, total = [], 0
        group.append(index)
        total += len(prompt)
    if group:
        groups.append(group)
    return groups


def freeze_model_files(directory, expected_path, model_name, revision):
    """Hash every inference file and, when supplied, all pinned download files."""
    index = json.loads((directory/'model.safetensors.index.json').read_text())
    required = set(index['weight_map'].values())
    if (not required or any(not isinstance(name, str) or Path(name).name != name
                           or not name.endswith('.safetensors') or not (directory/name).is_file()
                           for name in required)):
        raise ValueError('checkpoint has missing weight shards')
    selected = {path.name for pattern in ('*.safetensors', '*.json', '*.jinja')
                for path in directory.glob(pattern) if path.is_file()}
    expected = None
    if expected_path:
        expected = json.loads(expected_path.read_text())
        if (expected.get('complete') is not True or expected.get('model') != model_name
                or expected.get('revision') != revision):
            raise ValueError('expected model manifest is incomplete or has a different model/revision')
        pinned = expected.get('files_sha256')
        if (not isinstance(pinned, dict) or not pinned or not selected <= pinned.keys()
                or any(not isinstance(name, str) or Path(name).name != name
                       or name in ('', '.', '..') or not (directory/name).is_file()
                       for name in pinned)):
            raise ValueError('expected model manifest must cover every inference file with safe filenames')
        selected.update(pinned)
    emit({'stage': 'freezing-model-files', 'files': len(selected)})
    files = {name: sha256_file(directory/name) for name in sorted(selected)}
    if expected and any(files[name] != digest for name, digest in expected['files_sha256'].items()):
        raise ValueError('checkpoint differs from the pinned model manifest')
    return files


def emit(value):
    print(json.dumps(value), flush=True)


def output_batches(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def completion_receipt(manifest, batches, complete, stop=None, **details):
    count = sum(len(batch.get('predictions', [])) for batch in batches)
    return {'version': 1, 'complete': bool(complete), 'requested': len(manifest['inputs']),
            'valid_predictions': count, 'stop': stop,
            'run_manifest_sha256': fingerprint(manifest),
            'run_predictions_sha256': fingerprint(batches), **details}


def supervise(command, heartbeat_seconds, total_seconds):
    """Bound only our child process; report stdout activity without buffering it all."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ)
    started = last = time.monotonic()
    reason = None
    while process.poll() is None:
        for key, _ in selector.select(timeout=min(1.0, heartbeat_seconds)):
            data = os.read(key.fileobj.fileno(), 65536)
            if data:
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
                last = time.monotonic()
        if time.monotonic() - last > heartbeat_seconds:
            reason = 'worker heartbeat deadline exceeded'
        if time.monotonic() - started > total_seconds:
            reason = 'worker total runtime deadline exceeded'
        if reason:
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
    return {'exit_code': process.returncode, 'watchdog_stop': reason,
            'elapsed_s': round(time.monotonic() - started, 3)}


def worker(manifest_path):
    manifest = json.loads(manifest_path.read_text())
    target = Path(manifest['output_path'])
    if target.exists() or manifest['dry_run']:
        raise ValueError('worker requires a fresh non-dry run')
    for name, expected in manifest['code_sha256'].items():
        if sha256_file(ROOT / name) != expected:
            raise ValueError('classifier code changed after freezing')
    if classification_contract(ROOT) != manifest['classification_contract_sha256']:
        raise ValueError('input contract changed after freezing')
    policy, requests = manifest['policy'], manifest['inputs']
    names = list(manifest['label_mapping'])
    resource = manifest['resources']
    model_path = Path(manifest['model_path'])
    metrics, stop = [], None
    try:
        emit({'stage': 'verifying-model-files', 'requested': len(requests)})
        for name, expected in manifest['model_files_sha256'].items():
            if sha256_file(model_path / name) != expected:
                raise ValueError(f'model file changed after freezing: {name}')
        stats = {name: ((model_path/name).stat().st_size, (model_path/name).stat().st_mtime_ns)
                 for name in manifest['model_files_sha256']}
        import mlx.core as mx
        import numpy as np
        from transformers import AutoTokenizer
        from _scripts.semantic_layerwise import TensorReader, evaluate

        mx.set_memory_limit(resource['max_gpu_peak_bytes'])
        mx.set_cache_limit(128 * 1024**2)
        tokenizer = AutoTokenizer.from_pretrained(str(model_path), local_files_only=True)
        def template(value):
            return tokenizer.apply_chat_template([{'role': 'system', 'content': policy},
                {'role': 'user', 'content': json.dumps(value, ensure_ascii=False)}],
                tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=False)
        prompts = [template(row['input']) for row in requests]
        sentinel = template({'sentinel': 'CHRONOLOG_POLICY_BOUNDARY'})
        prefix = []
        for index, token in enumerate(sentinel):
            if not all(index < len(prompt) and prompt[index] == token for prompt in prompts):
                break
            prefix.append(token)
        if not prefix:
            raise ValueError('chat template has no reusable policy prefix')
        suffixes = [prompt[len(prefix):] for prompt in prompts]
        groups = token_batches(suffixes, resource['max_batch_records'], resource['max_batch_tokens'])
        label_tokens = [tokenizer.encode(code, add_special_tokens=False)
                        for code in manifest['label_mapping'].values()]
        if (any(len(tokens) != 1 for tokens in label_tokens)
                or len({tokens[0] for tokens in label_tokens}) != len(names)):
            raise ValueError('model tokenizer does not support the frozen single-token labels')
        reader = TensorReader(model_path)
        with target.open('x') as output:
            for group_number, group in enumerate(groups):
                modeled = [i for i in group if not requests[i]['preclassified']]
                scores = []
                if modeled:
                    scores, report = evaluate(reader, prefix, [suffixes[i] for i in modeled],
                        [tokens[0] for tokens in label_tokens], chunk_tokens=resource['chunk_tokens'],
                        max_chunk_seconds=resource['max_chunk_seconds'],
                        max_layer_seconds=resource['max_layer_seconds'],
                        max_peak_bytes=resource['max_gpu_peak_bytes'], emit=emit)
                    metrics.append(report)
                by_index = dict(zip(modeled, scores))
                for index in group:
                    request = requests[index]
                    probabilities = []
                    if request['preclassified']:
                        theme = 'skip'
                        reason = 'Frozen deterministic non-event handling; automated candidate only.'
                    else:
                        logits = np.asarray(by_index[index], dtype=np.float64)
                        if logits.shape != (len(names),) or not np.isfinite(logits).all():
                            raise ValueError('invalid category scores')
                        probabilities = np.exp(logits - logits.max())
                        probabilities = (probabilities / probabilities.sum()).tolist()
                        theme = names[int(logits.argmax())]
                        reason = 'Frozen layerwise model evaluated complete evidence; automated candidate only.'
                    record = prediction_record(request, {'theme': theme, 'reason': reason}, policy, manifest['model'])
                    output.write(json.dumps({'ids': [request['id']], 'predictions': [record],
                        'conditional_category_probabilities': probabilities}, ensure_ascii=False) + '\n')
                    output.flush()
                emit({'stage': 'batch-complete', 'completed': group_number + 1, 'total': len(groups)})
        if any(((model_path/name).stat().st_size, (model_path/name).stat().st_mtime_ns) != stamp
               for name, stamp in stats.items()):
            raise ValueError('model files changed during inference')
    except Exception as exc:
        stop = type(exc).__name__ + ': ' + str(exc)
        emit({'stage': 'stopped', 'reason': stop})
    batches = output_batches(target)
    complete = not stop and sum(len(row['predictions']) for row in batches) == len(requests)
    receipt = completion_receipt(manifest, batches, complete, stop, batch_metrics=metrics)
    write_new_json(target.with_suffix('.worker-completion.json'), receipt)
    emit({'complete': complete, 'valid_predictions': receipt['valid_predictions'], 'stop': stop})
    return 0 if complete else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('input', 'releases', 'output', 'model'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--model-name', required=True)
    parser.add_argument('--model-revision', required=True)
    parser.add_argument('--expected-model-files', type=Path)
    parser.add_argument('--purpose', choices=['development', 'confirmatory', 'archive'], required=True)
    parser.add_argument('--examples', type=Path, default=ROOT/'_scripts/theme_examples.yaml')
    parser.add_argument('--max-input-chars', type=int, default=200000)
    parser.add_argument('--max-batch-records', type=int, default=128)
    parser.add_argument('--max-batch-tokens', type=int, default=32000)
    parser.add_argument('--max-gpu-gib', type=float, default=3.0)
    parser.add_argument('--max-total-seconds', type=float, default=3600)
    parser.add_argument('--heartbeat-seconds', type=float, default=90)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    if (not all(math.isfinite(value) for value in (args.max_gpu_gib, args.max_total_seconds, args.heartbeat_seconds))
            or min(args.max_input_chars, args.max_batch_records, args.max_batch_tokens,
                   args.max_gpu_gib, args.max_total_seconds, args.heartbeat_seconds) <= 0):
        parser.error('resource limits must be positive')
    if not args.model.is_dir() or (args.model/'token-remap.json').exists():
        parser.error('use a complete native local checkpoint, without a development-only token remap')
    target = args.output.resolve()
    manifest_path = target.with_suffix('.manifest.json')
    if any(path.exists() for path in [target, manifest_path, target.with_suffix('.completion.json'),
                                     target.with_suffix('.worker-completion.json'), target.with_suffix('.supervisor.json')]):
        parser.error('refusing to overwrite a prior run')
    themes = {row['slug']: row for row in read_yaml(ROOT/'_scripts/themes.yaml')['themes']}
    examples = read_yaml(args.examples)['examples']
    policy, mapping = symbol_policy(themes, examples)
    releases = json.loads(args.releases.read_text())
    releases = releases['releases'] if isinstance(releases, dict) else releases
    requests, omitted = prepare_inputs(input_cards(json.loads(args.input.read_text())),
                                       releases, args.purpose, args.max_input_chars)
    files, runtime = {}, 'not loaded (dry run)'
    if not args.dry_run:
        try:
            files = freeze_model_files(args.model, args.expected_model_files, args.model_name, args.model_revision)
        except ValueError as exc:
            parser.error(str(exc))
        runtime = '; '.join(f'{name} {importlib.metadata.version(name)}'
                            for name in ['mlx', 'mlx-lm', 'transformers'])
    code_paths = [Path(__file__), ROOT/'_pipeline/semantic-lab/boundary-policy-v1/decision-guidance.txt', ROOT/'_scripts/semantic_layerwise.py',
                  ROOT/'_scripts/run_semantic_classification.py', ROOT/'_scripts/semantic_model.py',
                  ROOT/'_scripts/semantic_text.py', ROOT/'_scripts/semantic_candidates.py']
    manifest = {'purpose': args.purpose, 'completion_contract': 'source-bound-completion-v1',
        'output_path': str(target), 'model_path': str(args.model.resolve()),
        'classification_contract_sha256': classification_contract(ROOT), 'omitted_digests': omitted,
        'input_file_sha256': sha256_file(args.input), 'release_file_sha256': sha256_file(args.releases),
        'expected_model_manifest_sha256': sha256_file(args.expected_model_files) if args.expected_model_files else None,
        'synthetic_examples_sha256': sha256_file(args.examples), 'policy': policy,
        'policy_sha256': hashlib.sha256(policy.encode()).hexdigest(), 'label_mapping': mapping,
        'inputs': requests, 'model_files_sha256': files,
        'code_sha256': {str(path.relative_to(ROOT)): sha256_file(path) for path in code_paths},
        'model': {'name': args.model_name, 'revision': args.model_revision,
                  'runtime': runtime + '; unchanged stored tensors, native arithmetic, layerwise, independent complete inputs',
                  'decoding': {'thinking': False, 'temperature': 0, 'decision': 'maximum single-token category logit'}},
        'resources': {'chunk_tokens': 32, 'max_chunk_seconds': 45, 'max_layer_seconds': 60,
                      'max_gpu_peak_bytes': int(args.max_gpu_gib*1024**3),
                      'max_batch_records': args.max_batch_records, 'max_batch_tokens': args.max_batch_tokens,
                      'heartbeat_seconds': args.heartbeat_seconds, 'total_seconds': args.max_total_seconds},
        'dry_run': args.dry_run,
        'scope': 'Automated candidates only. No editorial review, candidate installation or publication.'}
    write_new_json(manifest_path, manifest)
    if args.dry_run:
        emit({'prepared': len(requests), 'dry_run': True, 'manifest': str(manifest_path)})
        return 0
    status = supervise([sys.executable, str(Path(__file__).resolve()), '--worker', str(manifest_path)],
                       args.heartbeat_seconds, args.max_total_seconds)
    write_new_json(target.with_suffix('.supervisor.json'), status)
    worker_receipt_path = target.with_suffix('.worker-completion.json')
    if not worker_receipt_path.exists():
        try:
            batches = output_batches(target)
        except ValueError:
            batches = []
        receipt = completion_receipt(manifest, batches, False,
            status['watchdog_stop'] or 'worker exited without a completion receipt')
    else:
        receipt = json.loads(worker_receipt_path.read_text())
    if status['exit_code'] != 0 or status['watchdog_stop']:
        receipt.update(complete=False, stop=status['watchdog_stop'] or 'worker returned an unsuccessful exit code')
    receipt['supervisor'] = status
    write_new_json(target.with_suffix('.completion.json'), receipt)
    emit({'complete': receipt['complete'], 'valid_predictions': receipt['valid_predictions'], **status})
    return 0 if receipt['complete'] and status['exit_code'] == 0 and not status['watchdog_stop'] else 2


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--worker':
        raise SystemExit(worker(Path(sys.argv[2])))
    raise SystemExit(main())
