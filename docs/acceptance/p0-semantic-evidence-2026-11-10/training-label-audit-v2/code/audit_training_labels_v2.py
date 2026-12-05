"""Source-only reannotation of a frozen diagnostic subset of known training data."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / '_pipeline/semantic-lab'
OUT = LAB / 'training-label-audit-v2'
EVIDENCE = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10'
SOURCE = LAB / 'expanded-training-v1/manifest.json'
TAXONOMY = ROOT / '_scripts/themes.yaml'
SEED = 'chronolog-known-training-label-source-audit-20261111-v2'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def prepare():
    assert not OUT.exists()
    manifest = read(SOURCE)
    train_ids, validation_ids = set(manifest['training_ids']), set(manifest['validation_ids'])
    rows = [row for row in manifest['training_inputs'] if row['card_id'] in train_ids and row['kind'] != 'synthetic']
    assert len(rows) == 561 and not train_ids & validation_ids
    exclusions = EVIDENCE / 'evaluation-tooling-v3/current-exclusion-ids.json'
    excluded = set(read(exclusions)['card_ids'])
    assert all(row['card_id'] in excluded for row in rows)
    by_theme = defaultdict(list)
    for row in rows:
        by_theme[row['theme']].append(row)
    selected = []
    for theme, group in sorted(by_theme.items()):
        selected.extend(sorted(group, key=lambda row: hashlib.sha256((SEED + '|' + row['card_id']).encode()).hexdigest())[:3])
    selected.sort(key=lambda row: hashlib.sha256((SEED + '|presentation|' + row['card_id']).encode()).hexdigest())
    assert len(selected) == 88 and all(row['card_id'] not in validation_ids for row in selected)
    OUT.mkdir()
    write(OUT / 'protocol.json', {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Check whether source-supported disagreement with existing training labels justifies a complete separately versioned training-label audit.',
        'population': 'The existing561 real archive training records only. No133 validation, old90 development, synthetic data, or unexposed records enter this audit.',
        'selection_seed': SEED, 'selection': 'At most3 per existing primary label, ordered by SHA256(seed|card_id); display reorders by SHA256(seed|presentation|card_id). No prediction-based selection.',
        'training_population_size': 561, 'sample_size': 88,
        'label_stratum_counts': dict(sorted(Counter(row['theme'] for row in rows).items())),
        'selected_card_ids': [row['card_id'] for row in selected],
        'view': 'Only product, date, original complete model-input title, release context and complete evidence. No existing theme, model output or rationale.',
        'rubric': 'Current public theme definitions plus existing single-primary-theme policy. Named-model availability stays Model Support; implementation benefit/context is not the primary event; generic interface controls stay Interface Experience; specific capability fixes retain the capability; no announced event is skip; genuinely insufficient or mixed evidence is uncategorized.',
        'review_record': 'Save exactly one proposed_theme, clear or needs-independent-adjudication status, and a source-based reason per row before comparing any existing labels. All judgments are agent-assisted; no independent human signoff.',
        'gate': {'minimum_clear_disagreements_to_expand_full_training_audit': 9,
                 'complete_sample_required': 88,
                 'decision': 'Only clear disagreements count. On pass, audit all561 real training labels under the same frozen rubric before considering a new training experiment; do not cherry-pick these88 into training or revise validation labels. Otherwise stop this diagnostic without retraining.'},
        'limitations': 'This is a development label-stratified diagnostic, not blind-to-history independent annotation or an unbiased overall label error rate. Previous agents created these labels; source-only display cannot erase that history.',
        'original_training_or_validation_labels_changed': False,
        'new_independent_holdout_selected': False, 'independent_holdout_selection_hashes_computed': False,
        'model_inference_or_candidate_installation': False,
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in
            [Path(__file__), SOURCE, TAXONOMY, ROOT / '_scripts/semantic_model.py', exclusions]},
    })
    original = {row['card_id']: row for row in read(ROOT / '_pipeline/p0-20261110/before-cards.json')}
    write(OUT / 'source-view.json', [{'index': i, 'card_id': row['card_id'], 'date': original[row['card_id']]['date'],
                                    'input': row['input'], 'input_sha256': row['input_sha256'],
                                    'source_sha256': row['source_sha256']} for i, row in enumerate(selected)])
    print(json.dumps({'frozen': True, 'known_training_population': 561, 'audit_size': 88,
                      'expansion_gate_clear_disagreements': 9, 'new_holdout_selected': False}))


def verify_inputs():
    plan = read(OUT / 'protocol.json')
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest
    return plan


def view(start, count):
    verify_inputs()
    rows = read(OUT / 'source-view.json')
    assert start >= 0 and 1 <= count <= 16 and start + count <= len(rows)
    print(json.dumps([{'index': row['index'], 'date': row['date'], **row['input']} for row in rows[start:start+count]],ensure_ascii=False,indent=2))


def compare():
    plan = verify_inputs()
    labels_path = OUT / 'source-only-labels.json'
    labels = read(labels_path)
    assert labels['review_type'] == 'agent-assisted source-only development judgment'
    rows = read(OUT / 'source-view.json')
    judgments = labels['judgments']
    assert len(judgments) == len(rows) == 88 and [row['index'] for row in judgments] == list(range(88))
    manifest = read(SOURCE)
    allowed = set(manifest['label_mapping'])
    old = {row['card_id']: row['theme'] for row in manifest['training_inputs']}
    for row in judgments:
        assert row['proposed_theme'] in allowed and row['status'] in {'clear', 'needs-independent-adjudication'}
        assert isinstance(row['reason'], str) and row['reason'].strip()
    compared = [{**judgment, 'card_id': source['card_id'], 'old_theme': old[source['card_id']],
                 'disagrees': judgment['proposed_theme'] != old[source['card_id']]}
                for judgment, source in zip(judgments, rows)]
    clear = sum(row['disagrees'] and row['status'] == 'clear' for row in compared)
    ambiguous = sum(row['status'] != 'clear' for row in compared)
    result = {'complete': True, 'sample_size': 88, 'clear_disagreements': clear,
              'needs_independent_adjudication': ambiguous,
              'expand_full_training_audit': clear >= plan['gate']['minimum_clear_disagreements_to_expand_full_training_audit'],
              'protocol_sha256': sha(OUT / 'protocol.json'), 'source_view_sha256': sha(OUT / 'source-view.json'),
              'source_only_labels_sha256': sha(labels_path), 'cases': compared,
              'original_training_or_validation_labels_changed': False, 'new_holdout_selected': False,
              'scope': 'Agent-assisted training-label disagreement diagnostic, not accepted corrected labels, model accuracy, or independent evaluation.'}
    write(OUT / 'comparison.json', result)
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'view', 'compare'])
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--count', type=int, default=11)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    elif args.action == 'view':
        view(args.start, args.count)
    else:
        compare()
