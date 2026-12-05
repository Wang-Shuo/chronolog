"""Independently replay the fixed retrieval ranking and archive both attempts."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import hashlib

import numpy as np
import dense_retrieval_content_v1 as retrieval
from _scripts.semantic_model import fingerprint, write_new_json
from _scripts.semantic_review import source_fingerprint

ROOT, LAB, OUT = retrieval.ROOT, retrieval.LAB, retrieval.OUT
read, sha = retrieval.read, retrieval.sha
plan, receipt = retrieval.verified()
examples, queries = read(OUT / 'examples.json'), read(OUT / 'queries.json')
retrieved = read(OUT / 'retrieved-examples.json')
inputs = read(OUT / 'embedding-inputs.json')
vectors = np.load(OUT / 'vectors.npz', allow_pickle=False)['vectors']
assert vectors.shape == (820, 768) and np.isfinite(vectors).all()
assert np.allclose(np.linalg.norm(vectors, axis=1), 1, rtol=1e-5, atol=1e-5)
cards = {row['card_id']: row for row in read(ROOT / '_pipeline/p0-20261110/before-cards.json')}
assert len(examples) == 597 and len(queries) == len(retrieved) == 223
assert [row['card_id'] for row in inputs] == [row['card_id'] for row in examples+queries]
for row in inputs:
    assert hashlib.sha256(retrieval.full_text(row['input']).encode()).hexdigest() == row['embedding_text_sha256']
assert receipt['projected_title_and_evidence_token_coverage'] is True
diagnostic = read(OUT / 'diagnostic.json')
assert diagnostic['top_k_theme_coverage'] == {'1': 49, '2': 64, '3': 69}
assert diagnostic['classifier_trial_gate_passed'] is False
assert not (LAB / 'dense-example-content-classifier-v1').exists()
real_count, synthetic_count = 0, 0
for row in examples:
    assert fingerprint(row['input']) == row['input_sha256']
    if row['kind'] == 'synthetic':
        synthetic_count += 1
        assert not row.get('source_sha256')
    else:
        real_count += 1
        assert row['source_sha256'] == source_fingerprint(cards[row['card_id']])
        assert row['group'] == cards[row['card_id']]['source_release']
assert (real_count, synthetic_count) == (561, 36)
assert not {row['card_id'] for row in examples} & {row['card_id'] for row in queries}
assert not {row['group'] for row in examples} & {row['group'] for row in queries if row['split'] == 'validation'}
same_group_exclusions = same_quote_exclusions = selected_synthetic = 0
for index, (query, saved) in enumerate(zip(queries, retrieved)):
    assert all(query[key] == saved[key] for key in query)
    assert query['source_sha256'] == source_fingerprint(cards[query['card_id']])
    assert query['group'] == cards[query['card_id']]['source_release']
    query_key = retrieval.quote_key(query['input'])
    eligible = []
    for i, example in enumerate(examples):
        same_group = example['group'] == query['group']
        same_quote = retrieval.quote_key(example['input']) == query_key
        same_group_exclusions += same_group
        same_quote_exclusions += same_quote
        if not same_group and not same_quote and example['card_id'] != query['card_id']:
            eligible.append(i)
    # Compute each query independently of the original matrix multiplication.
    scores = np.asarray([np.dot(vectors[len(examples)+index].astype(np.float64),
                                vectors[i].astype(np.float64)) for i in range(len(examples))])
    selected = sorted(eligible, key=lambda i: (-scores[i], examples[i]['card_id']))[:3]
    assert [examples[i]['card_id'] for i in selected] == [row['card_id'] for row in saved['examples']]
    assert len(eligible) == saved['eligible_examples']
    for i, row in zip(selected, saved['examples']):
        assert abs(scores[i] - row['cosine_similarity']) < 1e-12
        assert all(row[key] == examples[i][key] for key in ('input', 'input_sha256', 'theme', 'group', 'kind'))
        assert row['source_sha256'] == examples[i].get('source_sha256')
        selected_synthetic += row['kind'] == 'synthetic'
failed = read(LAB / 'dense-retrieval-v1/completion.json')
assert failed['complete'] is False and failed['supervisor']['exit_code'] != 0
assert not (LAB / 'dense-retrieval-v1/retrieved-examples.json').exists()
assert examples == read(LAB / 'dense-retrieval-v1/examples.json')
assert queries == read(LAB / 'dense-retrieval-v1/queries.json')
verification = {
    'passed': True, 'checked_at': datetime.now(timezone.utc).isoformat(),
    'source_bound_real_training_examples': real_count, 'explicit_synthetic_examples': synthetic_count,
    'queries': len(queries), 'replayed_selections': len(queries)*3,
    'exact_card_and_order_replay': True, 'max_similarity_difference_tolerance': 1e-12,
    'same_release_exclusions_across_queries': same_group_exclusions,
    'same_quote_exclusions_across_queries': same_quote_exclusions,
    'selected_synthetic_examples_across_queries': selected_synthetic,
    'query_release_and_source_fingerprints_verified': True,
    'validation_release_groups_disjoint_from_training': True,
    'ranking_computed_without_query_labels': True,
    'v1_failure_preserved_and_original_inputs_unchanged': True,
    'classification_accuracy_claimed': False, 'new_independent_samples_selected': False,
    'all_original_four_field_inputs_retained': True,
    'all_projected_title_and_evidence_tokens_covered': True,
    'classifier_trial_gate_passed': False, 'new_classifier_trial_started': False,
    'top_k_theme_coverage': diagnostic['top_k_theme_coverage'],
    'protocol_sha256': sha(retrieval.PLAN), 'completion_sha256': sha(OUT / 'completion.json'),
    'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in
        [Path(__file__), OUT / 'vectors.npz', OUT / 'retrieved-examples.json']},
}
write_new_json(OUT / 'verification.json', verification)
dest = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/dense-retrieval-content-v1'
assert not dest.exists()
paths = [Path(__file__), LAB / 'dense_retrieval_content_v1.py', LAB / 'dense_retrieval_v1.py', LAB / 'dense_retrieval_v2.py', LAB / 'dense-retrieval-context-diagnostic-v1.json']
for folder in [LAB / 'dense-retrieval-v1', LAB / 'dense-retrieval-content-construction-v1', OUT]:
    paths.extend(path for path in sorted(folder.rglob('*')) if path.is_file())
sources, archived = {}, {}
for path in paths:
    target = dest / path.relative_to(LAB)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)
    digest = sha(path)
    assert sha(target) == digest
    sources[str(path.relative_to(ROOT))] = digest
    archived[str(target.relative_to(ROOT))] = digest
write_new_json(dest / 'evidence-manifest.json', {
    'source_files_sha256': sources, 'archived_files_sha256': archived,
    'copied_files_verified': len(archived), 'both_attempts_preserved': True,
    'quality_acceptance_claimed': False, 'candidate_installed': False,
    'new_independent_samples_selected': False,
})
retrieval.emit({**{key: value for key, value in verification.items() if key != 'artifacts_sha256'},
                'archived_files': len(archived)})
