"""Verify the source-only diagnostic and the10 production corrections."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import frontmatter
import yaml

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
EVIDENCE = OUT.parent
LAB = ROOT / '_pipeline/semantic-lab'
PILOT = LAB / 'training-label-audit-v2'
FULL = LAB / 'training-label-audit-full-v2'
sys.path.insert(0, str(ROOT))
from _scripts.operations import code_snapshot
from _scripts.semantic_model import fingerprint, prepare_request, write_new_json
from _scripts.semantic_review import source_fingerprint, valid_theme_review
from _scripts.transaction import snapshot


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(check):
    plan = read(PILOT / 'protocol.json')
    full_plan = read(FULL / 'protocol.json')
    for protocol in (plan, full_plan):
        for name, digest in protocol['artifacts_sha256'].items():
            assert sha(ROOT / name) == digest
    legacy = read(EVIDENCE / 'evaluation-tooling-v3/legacy-compatibility.json')
    for name, digest in legacy['artifacts_sha256'].items():
        if name.endswith(('confirmatory-sample.json', 'confirmatory-labels.json')):
            assert sha(ROOT / name) == digest
    manifest = read(LAB / 'expanded-training-v1/manifest.json')
    training_ids, validation_ids = set(manifest['training_ids']), set(manifest['validation_ids'])
    training = {row['card_id']: row for row in manifest['training_inputs']
                if row['card_id'] in training_ids and row['kind'] != 'synthetic'}
    assert len(training) == 561 and not training_ids & validation_ids
    groups = defaultdict(list)
    for row in training.values():
        groups[row['theme']].append(row['card_id'])
    selected = []
    for theme, ids in sorted(groups.items()):
        selected.extend(sorted(ids, key=lambda cid: hashlib.sha256((plan['selection_seed'] + '|' + cid).encode()).hexdigest())[:3])
    selected.sort(key=lambda cid: hashlib.sha256((plan['selection_seed'] + '|presentation|' + cid).encode()).hexdigest())
    assert selected == plan['selected_card_ids'] and len(selected) == 88
    views = read(PILOT / 'source-view.json')
    all_views = read(FULL / 'source-view.json')
    original = {row['card_id']: row for row in read(ROOT / '_pipeline/p0-20261110/before-cards.json')}
    releases = {row['release_id']: row for row in read(ROOT / '_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json')['releases']}
    assert all_views[:88] == views and {row['card_id'] for row in all_views} == set(training)
    assert [row['card_id'] for row in all_views] == full_plan['selected_card_ids']
    for row in all_views:
        card = original[row['card_id']]
        request = prepare_request(card, releases[card['source_release']])
        assert row['input'] == request['input']
        assert row['source_sha256'] == request['source_sha256'] == source_fingerprint(card)
        assert row['input_sha256'] == request['input_sha256'] == fingerprint(row['input'])
        assert row['date'] == card['date']
    labels = read(PILOT / 'source-only-labels.json')
    comparison = read(PILOT / 'comparison.json')
    assert sha(PILOT / 'protocol.json') == comparison['protocol_sha256']
    assert sha(PILOT / 'source-view.json') == comparison['source_view_sha256']
    assert sha(PILOT / 'source-only-labels.json') == comparison['source_only_labels_sha256']
    for name, digest in labels['judgment_parts_sha256'].items():
        assert sha(PILOT / name) == digest
    for source, judgment, compared in zip(views, labels['judgments'], comparison['cases']):
        assert all(compared[key] == value for key, value in judgment.items())
        assert compared['card_id'] == source['card_id']
        assert compared['old_theme'] == training[source['card_id']]['theme']
        assert compared['disagrees'] == (compared['old_theme'] != judgment['proposed_theme'])
    assert sum(row['disagrees'] and row['status'] == 'clear' for row in comparison['cases']) == 12
    assert sum(row['status'] != 'clear' for row in comparison['cases']) == 9
    assert comparison['expand_full_training_audit']
    full_source = OUT / 'full-audit-checkpoint' if check else FULL
    inherited = read(full_source / 'inherited-judgments.json')
    assert inherited == labels['judgments']
    judgments = inherited + [row for p in sorted(full_source.glob('judgments-*.json')) for row in read(p)]
    indices = [row['index'] for row in judgments]
    assert indices == list(range(len(judgments))) and len(judgments) <= 561
    assert all(row['proposed_theme'] in manifest['label_mapping'] and row['reason'].strip()
               and row['status'] in ('clear', 'needs-independent-adjudication') for row in judgments)
    before = yaml.safe_load((OUT / 'semantic-reviews-before.yaml').read_text())
    after = yaml.safe_load((ROOT / '_scripts/semantic_reviews.yaml').read_text())
    changes = read(OUT / 'production-corrections.json')['corrections']
    assert len(changes) == 10 and set(after['decisions']) == set(before['decisions'])
    changed_ids = {row['card_id'] for row in changes}
    assert all(after['decisions'][cid] == review for cid, review in before['decisions'].items() if cid not in changed_ids)
    cards = {row['card_id']: row for row in read(ROOT / '_pipeline/p0-refresh-20261111-r13-training-review/03-merged/cards.json')['change_cards']}
    for case in changes:
        card = cards[case['card_id']]
        assert case['before'] == before['decisions'][case['card_id']]
        assert case['after'] == after['decisions'][case['card_id']] == valid_theme_review(card)
        assert card['theme'] == case['after_theme']
        assert source_fingerprint(card) == case['source_sha256'] == source_fingerprint(original[case['card_id']])
        post = frontmatter.load(ROOT / 'Changes' / card['product_name'] / f"{card['date']}-{card['slug']}.md")
        assert post['record'] == card
    code = code_snapshot(ROOT)
    prior_code = read(EVIDENCE / 'evaluation-tooling-v3/verification.json')['current_code_sha256']
    assert set(code) == set(prior_code)
    assert [key for key in code if code[key] != prior_code[key]] == ['_scripts/semantic_reviews.yaml']
    archive = read(OUT / 'archive-verification-r13.json')
    assert not archive['errors'] and archive['source_identity_and_quotes_preserved'] and archive['tracked_archive_paths_preserved']
    assert archive['active_reviewed_classifications'] == 419 and sum(archive['capability_reviews'].values()) == 25
    refresh = read(OUT / 'refresh-r13-manifest.json')
    assert refresh['status'] == 'no-change' and refresh['changed_files'] == 0
    build = read(OUT / 'build-r13-verification.json')
    assert build['checks']['build-r13']['status'] == build['checks']['publication']['status'] == 'passed'
    assert code == build['code_sha256']
    vault = snapshot(ROOT)
    assert hashlib.sha256(json.dumps(vault, sort_keys=True).encode()).hexdigest() == build['vault_snapshot_sha256']
    assert read(OUT / 'corrected-html-r13.json')['corrected_cards_checked'] == 10
    assert read(OUT / 'rendered-r13-verification.json')['theme_pages_checked'] == 29
    assert '786 passed in 100.55s' in (OUT / 'tests-r12.log').read_text()
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    proof = {'verified': True, 'verifier_sha256': sha(Path(__file__)), 'training_source_inputs_checked': 561,
             'diagnostic_labels': 88, 'clear_diagnostic_disagreements': 12, 'ambiguous_diagnostic_judgments': 9,
             'full_audit_checkpoint_reviewed': len(judgments), 'full_audit_total': 561,
             'full_audit_remaining': 561-len(judgments), 'full_audit_complete': len(judgments) == 561,
             'full_audit_ambiguous_so_far': sum(row['status'] != 'clear' for row in judgments),
             'full_audit_remaining_old_labels_not_compared': True,
             'corrected_product_reviews': 10, 'other_review_values_unchanged': True,
             'full_tests_passed': 786, 'formal_archive_source_verification_passed': True,
             'r13_refresh_no_change': True, 'build_and_rendered_corrections_verified': True,
             'changed_production_code_or_config_since_previous_tested_snapshot': ['_scripts/semantic_reviews.yaml'],
             'vault_snapshot_sha256': build['vault_snapshot_sha256'], 'vault_file_count': len(vault),
             'original_training_and_validation_labels_unchanged': True, 'new_inference': False,
             'new_independent_holdout_selected': False, 'candidate_installed': False,
             'scope': 'Source-bound editorial corrections and development label-audit checkpoint; no new accuracy result, independent human signoff or P0 completion.'}
    if check:
        assert read(OUT / 'verification.json') == proof
        manifest = read(OUT / 'evidence-manifest.json')
        for name, digest in manifest['files_sha256'].items():
            assert sha(OUT / name) == digest
        for name, digest in manifest['references_sha256'].items():
            assert sha(ROOT / name) == digest
    else:
        write_new_json(OUT / 'verification.json', proof)
    print(json.dumps(proof, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    verify(parser.parse_args().check)
