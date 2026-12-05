"""Correct only existing product reviews supported by the frozen source audit."""
import hashlib
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.collect import load_sources
from _scripts.history import read_history
from _scripts.semantic_model import fingerprint, prepare_request, write_new_json
from _scripts.semantic_review import source_fingerprint, valid_theme_review

LAB = ROOT / '_pipeline/semantic-lab/training-label-audit-v2'
OUT = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/training-label-audit-v2'
REGISTRY = ROOT / '_scripts/semantic_reviews.yaml'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert not OUT.exists()
    plan = read(LAB / 'protocol.json')
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest
    comparison = read(LAB / 'comparison.json')
    assert comparison['complete'] and comparison['expand_full_training_audit']
    assert sha(LAB / 'source-only-labels.json') == comparison['source_only_labels_sha256']
    views = read(LAB / 'source-view.json')
    registry = yaml.safe_load(REGISTRY.read_text())
    before = yaml.safe_load(REGISTRY.read_text())
    products = {source['name'] for source in load_sources(ROOT / '_scripts/sources.yaml')}
    releases, cards, _ = read_history(ROOT, products)
    current = {card['card_id']: card for card in cards}
    by_release = {release['release_id']: release for release in releases}
    original = {card['card_id']: card for card in read(ROOT / '_pipeline/p0-20261110/before-cards.json')}
    corrections = []
    for case in comparison['cases']:
        if not (case['disagrees'] and case['status'] == 'clear'):
            continue
        cid = case['card_id']
        prior = registry['decisions'].get(cid)
        if prior is None:
            continue
        card = current[cid]
        assert valid_theme_review(card) == prior
        assert source_fingerprint(card) == source_fingerprint(original[cid]) == prior['source_sha256']
        view = views[case['index']]
        request = prepare_request(card, by_release[card['source_release']])
        assert request['input'] == view['input'] and request['input_sha256'] == view['input_sha256']
        assert prior['theme'] == case['old_theme'] != case['proposed_theme']
        updated = {**prior, 'theme': case['proposed_theme'], 'rationale': case['reason'], 'reviewed_on': '2026-11-11'}
        corrections.append({'audit_index': case['index'], 'card_id': cid, 'before': prior.copy(),
                            'after_theme': case['proposed_theme'], 'after': updated,
                            'source_sha256': source_fingerprint(card), 'input_sha256': request['input_sha256'],
                            'date': card['date'], 'slug': card['slug'], 'product': card['product'],
                            'scope': 'Archived-source editorial correction; training/validation labels remain unchanged.'})
        registry['decisions'][cid] = updated
    assert len(corrections) == 10
    changed = {case['card_id'] for case in corrections}
    assert set(registry['decisions']) == set(before['decisions'])
    assert all(registry['decisions'][cid] == review for cid, review in before['decisions'].items() if cid not in changed)
    OUT.mkdir()
    with (OUT / 'semantic-reviews-before.yaml').open('xb') as stream:
        stream.write(REGISTRY.read_bytes())
    write_new_json(OUT / 'production-corrections.json', {
        'purpose': 'Correct10 existing product reviews after source-only training-label diagnostic; not model acceptance.',
        'script_sha256': sha(Path(__file__)), 'source_audit_sha256': sha(LAB / 'comparison.json'),
        'taxonomy_sha256': sha(ROOT / '_scripts/themes.yaml'), 'registry_before_sha256': sha(REGISTRY),
        'corrections': corrections, 'original_training_or_validation_labels_changed': False,
        'new_holdout_selected': False, 'full_training_audit_required_before_retraining': True,
    })
    REGISTRY.write_text(yaml.safe_dump(registry, sort_keys=False, allow_unicode=True))
    assert yaml.safe_load(REGISTRY.read_text()) == registry
    write_new_json(OUT / 'registration.json', {'complete': True, 'corrected_existing_reviews': len(corrections),
        'other_review_values_unchanged': True, 'review_count': len(registry['decisions']),
        'before_sha256': sha(OUT / 'semantic-reviews-before.yaml'), 'after_sha256': sha(REGISTRY),
        'source_evidence_unchanged': True, 'refresh_not_yet_run': True,
        'original_training_or_validation_labels_changed': False, 'new_holdout_selected': False})
    print(json.dumps({'corrected_existing_reviews': len(corrections), 'total_review_decisions': len(registry['decisions']),
                      'source_evidence_unchanged': True, 'training_labels_unchanged': True}))


if __name__ == '__main__':
    main()
