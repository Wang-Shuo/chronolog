#!/usr/bin/env python3
"""Offline semantic-classifier experiment; never writes published content.

Install the optional MLX runtime separately on Apple Silicon. A local model path
is required: this command never downloads weights or calls a model service.
Inputs and code/policy/model identities are frozen before inference. Previous
theme assignments and expected labels are never sent to the model.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from _scripts.common import read_yaml
from _scripts.semantic_candidates import classification_contract
from _scripts.semantic_model import (
    build_policy, prepare_request, parse_response, prediction_record, write_new_json,
)


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def input_cards(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get('cases'), list):
        return [case['card'] for case in payload['cases']]
    if isinstance(payload, dict) and isinstance(payload.get('change_cards'), list):
        return payload['change_cards']
    raise ValueError('input must contain cards, change_cards, or frozen sample cases')


def make_batches(requests: list[dict], batch_size: int, max_chars: int) -> list[list[dict]]:
    batches, batch, size = [], [], 0
    for request in requests:
        chars = len(json.dumps(request['input'], ensure_ascii=False))
        if chars > max_chars:
            raise ValueError(f'{request["card_id"]} exceeds the input limit; evidence must not be truncated')
        if batch and (len(batch) >= batch_size or size + chars > max_chars):
            batches.append(batch); batch, size = [], 0
        batch.append(request); size += chars
    if batch:
        batches.append(batch)
    return batches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--releases', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--model-name', required=True)
    parser.add_argument('--model-revision', required=True)
    parser.add_argument('--purpose', choices=['development', 'confirmatory', 'archive'], required=True)
    parser.add_argument('--examples', type=Path)
    parser.add_argument('--records-per-request', '--batch-size', dest='batch_size', type=int, default=1,
                        help='Cards sharing one model context; default 1 prevents cross-record influence. Larger groups are experimental.')
    parser.add_argument('--max-input-chars', type=int, default=20000)
    parser.add_argument('--thinking', action='store_true')
    parser.add_argument('--max-tokens-per-card', type=int, default=180)
    parser.add_argument('--max-invalid-batches', type=int, default=1)
    parser.add_argument('--sampling-preset', choices=['greedy', 'qwen35'], default='greedy')
    parser.add_argument('--seed', type=int, default=20261110)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    if min(args.batch_size, args.max_input_chars, args.max_tokens_per_card, args.max_invalid_batches) < 1 or (args.limit is not None and args.limit < 1):
        parser.error('batch size, input limit and optional card limit must be positive')
    if not args.model.is_dir():
        parser.error('--model must be an existing local model directory')
    if args.output.exists() or args.output.with_suffix('.manifest.json').exists():
        parser.error('refusing to overwrite an existing experiment')

    themes = {spec['slug']: spec for spec in read_yaml(ROOT / '_scripts/themes.yaml')['themes']}
    examples = read_yaml(args.examples)['examples'] if args.examples else None
    policy = build_policy(themes, examples)
    cards = input_cards(json.loads(args.input.read_text()))
    omitted_digests = sum(card.get('kind') == 'digest' for card in cards)
    if args.purpose == 'confirmatory' and (omitted_digests or args.limit is not None):
        parser.error('confirmatory runs must classify the complete frozen ordinary-card sample')
    cards = [card for card in cards if card.get('kind') != 'digest']
    if args.limit is not None:
        cards = cards[:args.limit]
    if not cards or len({c['card_id'] for c in cards}) != len(cards):
        parser.error('input must contain distinct ordinary cards')
    releases_payload = json.loads(args.releases.read_text())
    releases = {r['release_id']: r for r in (releases_payload['releases'] if isinstance(releases_payload, dict) else releases_payload)}
    requests = []
    for index, card in enumerate(cards):
        if card['source_release'] not in releases:
            raise ValueError(f'missing release context for {card["card_id"]}')
        requests.append({'id': index, **prepare_request(card, releases[card['source_release']])})
    batches = make_batches(requests, args.batch_size, args.max_input_chars)
    model_files = sorted(args.model.glob('*.safetensors')) + sorted(args.model.glob('*.json')) + sorted(args.model.glob('*.jinja'))
    if not args.dry_run and not any(p.suffix == '.safetensors' for p in model_files):
        parser.error('local model has no safetensors weights')
    runtime = 'not loaded (dry run)' if args.dry_run else '; '.join(
        f'{package} {importlib.metadata.version(package)}' for package in ['mlx-lm', 'mlx', 'transformers'])
    # Qwen3.5 model-card general-task recommendations. The seed is fixed before
    # evaluation; changing seeds to select a favorable score is not supported.
    decoding = {'preset': args.sampling_preset, 'seed': args.seed,
                'temperature': (1.0 if args.thinking else 0.7) if args.sampling_preset == 'qwen35' else 0,
                'top_p': (0.95 if args.thinking else 0.8) if args.sampling_preset == 'qwen35' else 1.0,
                'top_k': 20 if args.sampling_preset == 'qwen35' else 0,
                'presence_penalty': 1.5 if args.sampling_preset == 'qwen35' else 0,
                'presence_scope': 'generated_tokens_only'}
    model_identity = {'name': args.model_name, 'revision': args.model_revision,
                      'runtime': runtime + f'; thinking {args.thinking}', 'decoding': decoding}
    manifest = {
        'purpose': args.purpose,
        'classification_contract_sha256': classification_contract(ROOT),
        'scope': 'Ordinary-card candidate classifications; no editorial review status or publication writes.',
        'input_file_sha256': sha256_file(args.input), 'release_file_sha256': sha256_file(args.releases),
        'synthetic_examples_sha256': sha256_file(args.examples) if args.examples else None,
        'omitted_digests': omitted_digests,
        'policy': policy, 'policy_sha256': hashlib.sha256(policy.encode()).hexdigest(),
        'inputs': requests, 'model': model_identity,
        'model_files_sha256': {} if args.dry_run else {p.name: sha256_file(p) for p in model_files},
        'code_sha256': {str(p.relative_to(ROOT)): sha256_file(p) for p in [Path(__file__), ROOT / '_scripts/semantic_model.py', ROOT / '_scripts/semantic_text.py', ROOT / '_scripts/themes.yaml']},
        'sampling': {**decoding, 'thinking': args.thinking, 'batch_size': args.batch_size,
                     'max_input_chars': args.max_input_chars, 'max_tokens_per_card': args.max_tokens_per_card},
        'stop_after_invalid_batches': args.max_invalid_batches,
        'dry_run': args.dry_run,
    }
    write_new_json(args.output.with_suffix('.manifest.json'), manifest)
    if args.dry_run:
        print(json.dumps({'prepared': len(requests), 'batches': len(batches), 'manifest': str(args.output.with_suffix('.manifest.json'))}))
        return 0

    # Imported only for an explicit local inference run; normal pipelines/tests
    # remain independent of GPU availability and large model dependencies.
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler, make_presence_penalty
    from mlx_lm.models.cache import make_prompt_cache

    model, tokenizer = load(str(args.model), tokenizer_config={'local_files_only': True})
    prompts = [tokenizer.apply_chat_template(
        [{'role': 'system', 'content': policy}, {'role': 'user', 'content': json.dumps(
            [{'id': row['id'], **row['input']} for row in batch if not row['preclassified']], ensure_ascii=False)}],
        tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=args.thinking) for batch in batches]
    # Share policy tokens only. No other entry or model answer crosses batches.
    # Some chat templates require a user turn even when only the policy prefix
    # is being cached. A distinct sentinel finds the prefix before user content.
    sentinel = tokenizer.apply_chat_template(
        [{'role': 'system', 'content': policy}, {'role': 'user', 'content': 'CHRONOLOG_POLICY_CACHE_BOUNDARY'}],
        tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=args.thinking)
    prefix = []
    for index, token in enumerate(sentinel):
        if not all(index < len(prompt) and prompt[index] == token for prompt in prompts):
            break
        prefix.append(token)
    prefix_cache = make_prompt_cache(model)
    for offset in range(0, len(prefix), 256):
        logits = model(mx.array(prefix[offset:offset + 256])[None], cache=prefix_cache)
        mx.eval(logits)
    print(json.dumps({'loaded_model': args.model_name, 'shared_policy_tokens': len(prefix), 'batches': len(batches)}), flush=True)
    invalid_batches = 0
    with args.output.open('x') as output:
        for batch, prompt in zip(batches, prompts):
            started = time.monotonic()
            raw = ''; last = None
            requested_ids = [row['id'] for row in batch if not row['preclassified']]
            if requested_ids:
                mx.random.seed(args.seed + batch[0]['id'])
                processors = None
                if decoding['presence_penalty']:
                    penalty = make_presence_penalty(decoding['presence_penalty'], args.max_tokens_per_card * len(requested_ids))
                    # MLX includes the prompt suffix in processor history. The
                    # model-card/OpenAI presence penalty applies to output only.
                    prompt_length = len(prompt) - len(prefix)
                    processors = [lambda tokens, logits: penalty(tokens[prompt_length:], logits)]
                for token in stream_generate(model, tokenizer, prompt[len(prefix):], prompt_cache=copy.deepcopy(prefix_cache),
                                             max_tokens=args.max_tokens_per_card * len(requested_ids),
                                             sampler=make_sampler(temp=decoding['temperature'], top_p=decoding['top_p'], top_k=decoding['top_k']),
                                             logits_processors=processors, prefill_step_size=256):
                    raw += token.text; last = token
            else:
                raw = '[]'
            # Keep the final structured answer and a full-output checksum, not a
            # model's scratchpad. An unfinished reasoning budget is a failed batch.
            final_response = raw
            if args.thinking and requested_ids:
                final_response = raw.rsplit('</think>', 1)[-1].strip() if '</think>' in raw else ''
            row = {'ids': [r['id'] for r in batch], 'response': final_response,
                   'raw_output_sha256': hashlib.sha256(raw.encode()).hexdigest(),
                   'elapsed_s': round(time.monotonic() - started, 2),
                   'generation_tokens': last.generation_tokens if last else 0,
                   'generation_tps': last.generation_tps if last else 0,
                   'peak_memory': last.peak_memory if last else 0}
            try:
                results = parse_response(final_response, requested_ids, themes)
                by_id = {result['id']: result for result in results}
                row['predictions'] = [prediction_record(request, by_id.get(request['id'], {
                    'theme': 'skip', 'reason': 'Source contains only non-event markup or instructions.'}), policy, model_identity) for request in batch]
            except ValueError as exc:
                invalid_batches += 1
                row['validation_error'] = str(exc)
            output.write(json.dumps(row, ensure_ascii=False) + '\n'); output.flush()
            print(json.dumps({key: row[key] for key in ('ids', 'elapsed_s', 'generation_tokens', 'generation_tps', 'peak_memory')}), flush=True)
            mx.clear_cache()
            if invalid_batches >= args.max_invalid_batches:
                print(json.dumps({'stopped': 'invalid model output', 'invalid_batches': invalid_batches}), flush=True)
                break
    return 1 if invalid_batches else 0


if __name__ == '__main__':
    raise SystemExit(main())
