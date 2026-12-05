"""Finish source-only review of the existing561 real training records."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.semantic_model import prepare_request, write_new_json

LAB = ROOT / '_pipeline/semantic-lab'
PILOT = LAB / 'training-label-audit-v2'
OUT = LAB / 'training-label-audit-full-v2'
SOURCE = LAB / 'expanded-training-v1/manifest.json'
SEED = 'chronolog-known-training-full-source-audit-20261111-v2'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    assert not OUT.exists()
    pilot = read(PILOT / 'comparison.json')
    assert pilot['complete'] and pilot['expand_full_training_audit'] and pilot['clear_disagreements'] >= 9
    assert sha(PILOT / 'source-only-labels.json') == pilot['source_only_labels_sha256']
    source = read(SOURCE)
    train_ids = set(source['training_ids'])
    training = {r['card_id']: r for r in source['training_inputs'] if r['card_id'] in train_ids and r['kind'] != 'synthetic'}
    initial = read(PILOT / 'source-view.json')
    initial_ids = [r['card_id'] for r in initial]
    remainder = sorted(set(training) - set(initial_ids),
                       key=lambda cid: hashlib.sha256((SEED + '|' + cid).encode()).hexdigest())
    ordered_ids = initial_ids + remainder
    assert len(ordered_ids) == len(training) == 561 and len(initial_ids) == 88 and len(remainder) == 473
    exclusions = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/evaluation-tooling-v3/current-exclusion-ids.json'
    assert set(training) <= set(read(exclusions)['card_ids'])
    population = ROOT / '_pipeline/p0-20261110/before-cards.json'
    release_path = ROOT / '_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json'
    original = {row['card_id']: row for row in read(population)}
    releases = {row['release_id']: row for row in read(release_path)['releases']}
    views = []
    for index, cid in enumerate(ordered_ids):
        row = training[cid]; card = original[cid]
        request = prepare_request(card, releases[card['source_release']])
        assert all(request[key] == row[key] for key in ('input', 'input_sha256', 'source_sha256'))
        views.append({'index': index, 'card_id': cid, 'date': card['date'], 'input': row['input'],
                      'input_sha256': row['input_sha256'], 'source_sha256': row['source_sha256']})
    assert views[:88] == initial
    OUT.mkdir()
    paths = [Path(__file__), SOURCE, ROOT / '_scripts/themes.yaml', ROOT / '_scripts/semantic_model.py',
             population, release_path, exclusions, PILOT / 'protocol.json', PILOT / 'comparison.json',
             PILOT / 'source-only-labels.json', PILOT / 'source-view.json']
    write_new_json(OUT / 'protocol.json', {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Complete a separately versioned source-only audit of all561 known real training labels after the88-record diagnostic passed its expansion gate.',
        'gate_evidence': {'clear_disagreements': 12, 'diagnostic_records': 88, 'required': 9},
        'population': 'All561 existing real training records. The36 synthetic rows and133 validation rows are excluded; no new archive material is selected.',
        'source_fidelity_verified_before_review': 561,
        'presentation_order': 'First preserve the88 frozen diagnostic judgments, then all473 remaining real training records ordered by SHA256(seed|card_id). No predictions select or order the records.',
        'presentation_seed': SEED, 'selected_card_ids': ordered_ids,
        'rubric': read(PILOT / 'protocol.json')['rubric'],
        'review': 'For each remaining row save one proposed_theme, clear/needs-independent-adjudication status, and source reason. Hide old labels and predictions until all561 judgments are frozen. Preserve the original88 judgments without post-comparison rewriting.',
        'ambiguity': 'Keep ambiguous judgments separate; a proposed label is not automatically accepted truth. Do not adopt a partial correction subset or retrain from this audit before all561 are reviewed and a separate training/ambiguity protocol is frozen.',
        'limitations': 'Agent-assisted development judgments; no independent human signoff or population-accuracy estimate. The88 diagnostic comparisons are already known; later source-only display does not erase earlier labeling history.',
        'original_training_or_validation_labels_changed': False, 'new_independent_holdout_selected': False,
        'independent_holdout_selection_hashes_computed': False, 'model_inference_or_candidate_installation': False,
        'artifacts_sha256': {str(p.relative_to(ROOT)): sha(p) for p in paths},
    })
    write_new_json(OUT / 'source-view.json', views)
    write_new_json(OUT / 'inherited-judgments.json', read(PILOT / 'source-only-labels.json')['judgments'])
    print(json.dumps({'known_training_records': 561, 'inherited_frozen_judgments': 88,
                      'remaining_source_reviews': 473, 'new_holdout_selected': False}))


def verify():
    plan = read(OUT / 'protocol.json')
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest
    return plan


def view(start, count):
    verify()
    rows = read(OUT / 'source-view.json')
    assert start >= 88 and 1 <= count <= 16 and start + count <= 561
    print(json.dumps([{'index': row['index'], 'date': row['date'], **row['input']}
                      for row in rows[start:start+count]], ensure_ascii=False, indent=2))


def progress():
    verify()
    judgments = read(OUT / 'inherited-judgments.json')
    for path in sorted(OUT.glob('judgments-*.json')):
        judgments.extend(read(path))
    ids = [row['index'] for row in judgments]
    assert len(ids) == len(set(ids)) and all(0 <= index < 561 for index in ids)
    allowed = set(read(SOURCE)['label_mapping'])
    assert all(row['proposed_theme'] in allowed and row['status'] in ('clear', 'needs-independent-adjudication')
               and row['reason'].strip() for row in judgments)
    print(json.dumps({'reviewed': len(judgments), 'total': 561, 'remaining': 561-len(judgments),
                      'needs_independent_adjudication': sum(row['status'] != 'clear' for row in judgments),
                      'complete': len(judgments) == 561, 'old_labels_not_compared_for_remaining_records': True,
                      'new_holdout_selected': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'view', 'progress'])
    parser.add_argument('--start', type=int, default=88)
    parser.add_argument('--count', type=int, default=11)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    elif args.action == 'view':
        view(args.start, args.count)
    else:
        progress()
