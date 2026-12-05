"""Freeze and execute local, source-only semantic exemplar retrieval.

All known133 evaluation labels remain untouched. Retrieval ranks complete input
texts, never label matches, and excludes the query, its release and quote twins.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / '_pipeline/semantic-lab'
OUT = LAB / 'dense-retrieval-content-v1'
PLAN = OUT / 'protocol.json'
MODEL = Path('/Users/wangshuo/.cache/huggingface/hub/models--BAAI--bge-base-en-v1.5/snapshots/a5beb1e3e68b9ab74eb54cfd186867f64f240e1a')
sys.path.insert(0, str(ROOT))
from _scripts.semantic_model import fingerprint, write_new_json
from ministral_reasoning_v5 import supervise


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def emit(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def full_text(value):
    assert set(value) == {'product', 'title', 'release_context', 'evidence'}
    return ('Title: ' + value['title'] + '\nEvidence:\n' + '\n'.join(value['evidence']))


def quote_key(value):
    return re.sub(r'\W+', ' ', ' '.join(value['evidence'])).lower().strip()


def check():
    plan = read(PLAN)
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    for name, version in plan['versions'].items():
        assert importlib.metadata.version(name) == version, name
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    return plan


def prepare():
    assert not OUT.exists()
    OUT.mkdir()
    training_path = LAB / 'expanded-training-v1/manifest.json'
    training = read(training_path)
    pool_ids, validation_ids = set(training['training_ids']), set(training['validation_ids'])
    assert len(pool_ids) == 597 and len(validation_ids) == 133 and not pool_ids & validation_ids
    examples = sorted([row for row in training['training_inputs'] if row['card_id'] in pool_ids], key=lambda row: row['card_id'])
    validation = [row for row in training['training_inputs'] if row['card_id'] in validation_ids]
    assert not {row['group'] for row in examples} & {row['group'] for row in validation}
    boundary_path = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/training-label-boundary-audit-v1.json'
    conflicts = {row['card_id'] for row in read(boundary_path)['findings']}
    assert not pool_ids & conflicts
    original_cards_path = ROOT / '_pipeline/p0-20261110/before-cards.json'
    original_cards = {row['card_id']: row for row in read(original_cards_path)}
    sources = {'validation': LAB / 'generic-layerwise-full-v1/predictions.manifest.json',
               'development': LAB / 'development-v31-layerwise.manifest.json'}
    queries = {}
    for split, source in sources.items():
        requests = read(source)['inputs']
        assert len(requests) == (133 if split == 'validation' else 90)
        for request in requests:
            assert fingerprint(request['input']) == request['input_sha256']
            assert request['card_id'] not in pool_ids
            row = {'card_id': request['card_id'], 'input': request['input'],
                   'input_sha256': request['input_sha256'], 'source_sha256': request['source_sha256'],
                   'group': original_cards[request['card_id']]['source_release'], 'split': split}
            assert row['card_id'] not in queries
            queries[row['card_id']] = row
    for row in examples:
        assert fingerprint(row['input']) == row['input_sha256']
        if row['kind'] != 'synthetic':
            assert row['source_sha256'] and row['group'] == original_cards[row['card_id']]['source_release']
    assert examples == read(LAB / 'dense-retrieval-v1/examples.json')
    assert list(queries.values()) == read(LAB / 'dense-retrieval-v1/queries.json')
    model_files = {path.name: sha(path) for path in sorted(MODEL.iterdir())
                   if path.is_file() and path.suffix in {'.safetensors', '.json', '.txt'}}
    assert 'model.safetensors' in model_files
    write_new_json(OUT / 'examples.json', examples)
    write_new_json(OUT / 'queries.json', list(queries.values()))
    rows = [{'role': 'example', **{key: row[key] for key in ('card_id', 'input', 'input_sha256')}} for row in examples]
    rows += [{'role': 'query', **{key: row[key] for key in ('card_id', 'input', 'input_sha256')}} for row in queries.values()]
    for row in rows:
        row['embedding_text_sha256'] = hashlib.sha256(full_text(row['input']).encode()).hexdigest()
    write_new_json(OUT / 'embedding-inputs.json', rows)
    artifacts = [Path(__file__), LAB / 'dense_retrieval_v2.py', LAB / 'dense-retrieval-v2/protocol.json', LAB / 'dense-retrieval-v2/completion.json', LAB / 'dense-retrieval-v2/diagnostic.json', LAB / 'dense-retrieval-context-diagnostic-v1.json', LAB / 'dense_retrieval_v1.py', LAB / 'dense-retrieval-v1/protocol.json', LAB / 'dense-retrieval-v1/completion.json', training_path, boundary_path, original_cards_path, *sources.values(),
                 OUT / 'examples.json', OUT / 'queries.json', OUT / 'embedding-inputs.json',
                 ROOT / '_scripts/semantic_model.py', LAB / 'ministral_reasoning_v5.py']
    write_new_json(PLAN, {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Controlled retrieval projection ablation on known development data before any new classifier trial',
        'prior_attempts': 'Preserve v1 failed metadata export and v2 successful full-field retrieval. Synthetic provenance remains explicit. This is a new retrieval projection, not a correction of old results.',
        'model': {'name': 'BAAI/bge-base-en-v1.5', 'revision': MODEL.name,
                  'path': str(MODEL), 'files_sha256': model_files},
        'versions': {name: importlib.metadata.version(name) for name in ('torch', 'transformers', 'numpy', 'tokenizers')},
        'pool_size': 597, 'query_count': 223, 'validation_queries': 133, 'development_queries': 90,
        'method': 'CPU float32 normalized CLS embeddings of complete title and evidence; cover every projected-text token using nonoverlapping480-token chunks; token-count-weighted mean then normalize; rank eligible examples by cosine descending then card_id ascending; take exactly3. Labels are attached only after ranking.',
        'embedding_projection': 'Title and complete evidence only; product and release context remain in the unchanged four-field source records supplied to any later classifier.',
        'all_original_four_field_inputs_retained': True,
        'classifier_trial_gate': {'top1_minimum': 50, 'top3_minimum': 90, 'denominator': 133, 'prior_top1': 45, 'prior_top3': 75},,
        'query_label_used_for_retrieval': False,
        'query_exclusions': ['same card_id', 'same source release group', 'same normalized complete evidence'],
        'all_known_label_conflicts_absent_from_training_pool': True,
        'max_content_tokens_per_chunk': 480, 'batch_size': 8, 'cpu_threads': 4, 'top_k': 3,
        'full_evidence_truncation': False,
        'downstream': 'Only if top1 theme coverage is at least50 and top3 at least90 on original133 may this projection advance to a classifier trial. This is a development feasibility gate, never classification accuracy or P0 acceptance. Keep k and ranking fixed. Any classifier must retain all four input fields, pass the resource probe, then exceed96/133 plus production replay before old90.',
        'resources': {'heartbeat_seconds': 120, 'minimum_disk_reserve_bytes': 5*1024**3,
                      'probe_total_seconds': 1200},
        'old_labels_changed': False, 'new_independent_samples_selected': False,
        'candidate_installed': False,
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in artifacts},
    })
    emit({'frozen': True, 'examples': len(examples), 'queries': len(queries), 'top_k': 3})


def worker():
    plan = check()
    for name, digest in plan['model']['files_sha256'].items():
        assert sha(MODEL / name) == digest, name
    import numpy as np
    import torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(plan['cpu_threads'])
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True, trust_remote_code=False)
    model = AutoModel.from_pretrained(MODEL, local_files_only=True, trust_remote_code=False,
        attn_implementation='eager', dtype=torch.float32).eval().to('cpu')
    rows = read(OUT / 'embedding-inputs.json')
    chunks, counts = [], []
    for index, row in enumerate(rows):
        assert fingerprint(row['input']) == row['input_sha256']
        assert hashlib.sha256(full_text(row['input']).encode()).hexdigest() == row['embedding_text_sha256']
        tokens = tokenizer.encode(full_text(row['input']), add_special_tokens=False, truncation=False)
        assert tokens
        counts.append(len(tokens))
        for start in range(0, len(tokens), plan['max_content_tokens_per_chunk']):
            chunk = tokens[start:start+plan['max_content_tokens_per_chunk']]
            chunks.append((index, len(chunk), [tokenizer.cls_token_id, *chunk, tokenizer.sep_token_id]))
    chunks.sort(key=lambda row: len(row[2]))
    vectors = np.zeros((len(rows), model.config.hidden_size), dtype=np.float32)
    totals = np.zeros(len(rows), dtype=np.int64)
    started = time.monotonic()
    emit({'stage': 'embedding', 'rows': len(rows), 'chunks': len(chunks), 'max_tokens': max(counts)})
    with torch.inference_mode():
        for offset in range(0, len(chunks), plan['batch_size']):
            batch = chunks[offset:offset+plan['batch_size']]
            length = max(len(row[2]) for row in batch)
            ids = torch.full((len(batch), length), tokenizer.pad_token_id, dtype=torch.long)
            mask = torch.zeros_like(ids)
            for j, (_, _, tokens) in enumerate(batch):
                ids[j, :len(tokens)] = torch.tensor(tokens, dtype=torch.long)
                mask[j, :len(tokens)] = 1
            hidden = model(input_ids=ids, attention_mask=mask).last_hidden_state[:, 0]
            embedded = torch.nn.functional.normalize(hidden, p=2, dim=1).cpu().numpy()
            for (index, weight, _), vector in zip(batch, embedded):
                vectors[index] += weight*vector
                totals[index] += weight
            if offset % 80 == 0:
                emit({'stage': 'embedding-progress', 'chunks_completed': min(offset+len(batch), len(chunks))})
    assert np.array_equal(totals, np.array(counts))
    vectors /= totals[:, None]
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    assert np.isfinite(vectors).all()
    assert not (OUT / 'vectors.npz').exists()
    np.savez(OUT / 'vectors.npz', vectors=vectors)
    examples, queries = read(OUT / 'examples.json'), read(OUT / 'queries.json')
    assert len(examples) == plan['pool_size'] and len(queries) == plan['query_count']
    assert [r['card_id'] for r in rows] == [r['card_id'] for r in examples + queries]
    similarities = vectors[len(examples):].astype(np.float64) @ vectors[:len(examples)].astype(np.float64).T
    retrieved = []
    for index, query in enumerate(queries):
        eligible = [i for i, example in enumerate(examples)
            if example['card_id'] != query['card_id'] and example['group'] != query['group']
            and quote_key(example['input']) != quote_key(query['input'])]
        selected = sorted(eligible, key=lambda i: (-similarities[index, i], examples[i]['card_id']))[:plan['top_k']]
        assert len(selected) == 3
        retrieved.append({**query, 'examples': [
            {'card_id': examples[i]['card_id'], 'input_sha256': examples[i]['input_sha256'],
             'source_sha256': examples[i].get('source_sha256'), 'kind': examples[i]['kind'], 'input': examples[i]['input'],
             'theme': examples[i]['theme'], 'group': examples[i]['group'],
             'cosine_similarity': float(similarities[index, i])} for i in selected],
             'eligible_examples': len(eligible)})
    write_new_json(OUT / 'retrieved-examples.json', retrieved)
    check()
    for name, digest in plan['model']['files_sha256'].items():
        assert sha(MODEL / name) == digest, name
    write_new_json(OUT / 'worker-completion.json', {
        'complete': True, 'protocol_sha256': sha(PLAN), 'rows': len(rows), 'chunks': len(chunks),
        'max_projected_text_tokens': max(counts), 'projected_title_and_evidence_token_coverage': True,
        'vectors_sha256': sha(OUT / 'vectors.npz'),
        'retrieved_examples_sha256': sha(OUT / 'retrieved-examples.json'),
        'elapsed_s': round(time.monotonic()-started, 3), 'all_model_files_verified_before_and_after': True,
        'ranking_uses_no_query_labels': True, 'new_independent_samples_selected': False,
    })
    emit({'complete': True, 'queries': len(retrieved), 'elapsed_s': round(time.monotonic()-started, 3)})


def run():
    plan = check()
    assert not (OUT / 'completion.json').exists() and not (OUT / 'vectors.npz').exists()
    status = supervise([sys.executable, str(Path(__file__)), 'worker'], plan['resources'], 'probe')
    write_new_json(OUT / 'supervisor.json', status)
    path = OUT / 'worker-completion.json'
    receipt = read(path) if path.exists() else {'complete': False, 'stop': 'worker exited without receipt'}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        receipt.update(complete=False, stop=status['watchdog_stop'] or 'worker failure')
    receipt['supervisor'] = status
    write_new_json(OUT / 'completion.json', receipt)
    emit({'complete': receipt['complete'], **status})
    return 0 if receipt['complete'] else 2


def verified():
    plan = check()
    receipt = read(OUT / 'completion.json')
    assert receipt['complete'] and receipt['protocol_sha256'] == sha(PLAN)
    assert receipt['supervisor'] == read(OUT / 'supervisor.json')
    assert receipt['supervisor']['exit_code'] == 0 and receipt['supervisor']['watchdog_stop'] is None
    assert receipt['projected_title_and_evidence_token_coverage'] and receipt['ranking_uses_no_query_labels']
    assert receipt['vectors_sha256'] == sha(OUT / 'vectors.npz')
    assert receipt['retrieved_examples_sha256'] == sha(OUT / 'retrieved-examples.json')
    return plan, receipt


def diagnose():
    plan, _ = verified()
    # Evaluation labels are first used after retrieval is immutable and complete.
    base = read(LAB / 'expanded-training-v1/manifest.json')
    expected = {row['card_id']: row['theme'] for row in base['training_inputs']
                if row['card_id'] in set(base['validation_ids'])}
    rows = [row for row in read(OUT / 'retrieved-examples.json') if row['split'] == 'validation']
    assert len(rows) == len(expected) == 133
    top_k = {str(k): sum(expected[row['card_id']] in [x['theme'] for x in row['examples'][:k]]
                        for row in rows) for k in (1, 2, 3)}
    result = {'purpose': 'Known grouped-development projection diagnostic; a predeclared gate for a classifier trial, not classifier accuracy',
              'sample_size': 133, 'top_k_theme_coverage': top_k,
              'prior_full_field_coverage': {'1': 45, '2': 62, '3': 75},
              'classifier_trial_gate': plan['classifier_trial_gate'],
              'classifier_trial_gate_passed': top_k['1'] >= plan['classifier_trial_gate']['top1_minimum'] and top_k['3'] >= plan['classifier_trial_gate']['top3_minimum'],
              'retrieval_fixed_before_reading_query_labels': True,
              'ranking_or_k_changed_after_diagnostics': False,
              'old_labels_changed': False, 'new_independent_samples_selected': False,
              'protocol_sha256': sha(PLAN)}
    write_new_json(OUT / 'diagnostic.json', result)
    emit(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'run', 'worker', 'diagnose'])
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    elif args.action == 'run':
        raise SystemExit(run())
    elif args.action == 'worker':
        worker()
    else:
        diagnose()
