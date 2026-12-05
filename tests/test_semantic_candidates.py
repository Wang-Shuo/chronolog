"""Candidate replay must preserve evidence, review precedence and atomic failure."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

import frontmatter
import pytest

from _scripts import pipeline
from _scripts.collect import normalize_release, source_result
from _scripts.extract import load_theme_vocabulary
from _scripts.history import read_history
from _scripts.semantic_candidates import (
    apply_candidates, bundle_from_run, classification_contract, load_candidate_bundle,
)
from _scripts.semantic_model import build_policy, prediction_record, prepare_request, write_new_json
from _scripts.run_layerwise_classification import completion_receipt
from _scripts.semantic_review import attach_theme_reviews, source_fingerprint, valid_theme_review
from _scripts.transaction import snapshot
from _scripts.writer import render_theme_markdown

ROOT = Path(__file__).resolve().parents[1]
THEMES = load_theme_vocabulary(ROOT / '_scripts/themes.yaml')
POLICY = build_policy(THEMES)
MODEL = {'name': 'test/stub', 'revision': 'test-revision', 'runtime': 'test-only; no accuracy claim'}


@pytest.fixture
def root(tmp_path):
    shutil.copytree(ROOT / '_scripts', tmp_path / '_scripts', ignore=shutil.ignore_patterns('__pycache__'))
    return tmp_path


def example(cid='example-one', theme='model-support', quote='The model picker now has larger buttons.'):
    card = {'card_id': cid, 'type': 'change', 'product': 'cursor', 'product_name': 'Cursor',
            'date': '2026-07-01', 'source_release': 'release-one', 'title': quote,
            'slug': cid, 'theme': theme, 'kind': 'change', 'impact': 'incremental',
            'evidence': [{'quote': quote, 'source_release': 'https://example.com/release'}]}
    release = {'release_id': 'release-one', 'product': 'cursor', 'date': '2026-07-01', 'title': 'UI improvements'}
    return card, release


def frozen_run(root, cards, releases, labels):
    by_release = {r['release_id']: r for r in releases}
    inputs = [{'id': i, **prepare_request(c, by_release[c['source_release']])} for i, c in enumerate(cards)]
    manifest = {'dry_run': False, 'purpose': 'development', 'inputs': inputs, 'policy': POLICY,
                'policy_sha256': hashlib.sha256(POLICY.encode()).hexdigest(), 'model': MODEL,
                'classification_contract_sha256': classification_contract(root)}
    batches = [{'predictions': [prediction_record(r, {'theme': label, 'reason': 'A stub result for replay safety testing.'}, POLICY, MODEL)]}
               for r, label in zip(inputs, labels)]
    return manifest, batches


def bundle(root, cards, releases, labels):
    return bundle_from_run(*frozen_run(root, cards, releases, labels), root, THEMES)


@pytest.mark.parametrize('defect', ['missing', 'failed', 'manifest', 'predictions', 'count',
                                   'supervisor', 'exit', 'watchdog'])
def test_layerwise_complete_rows_require_a_bound_successful_terminal_receipt(root, defect):
    card, release = example()
    manifest, batches = frozen_run(root, [card], [release], ['interface-experience'])
    manifest['completion_contract'] = 'source-bound-completion-v1'
    receipt = completion_receipt(manifest, batches, True)
    receipt['supervisor'] = {'exit_code': 0, 'watchdog_stop': None}
    if defect == 'missing':
        receipt = None
    elif defect == 'failed':
        receipt['complete'] = False
    elif defect == 'manifest':
        receipt['run_manifest_sha256'] = '0' * 64
    elif defect == 'predictions':
        receipt['run_predictions_sha256'] = '0' * 64
    elif defect == 'count':
        receipt['valid_predictions'] = 0
    elif defect == 'supervisor':
        receipt.pop('supervisor')
    elif defect == 'exit':
        receipt['supervisor']['exit_code'] = -15
    else:
        receipt['supervisor']['watchdog_stop'] = 'deadline exceeded'
    with pytest.raises(ValueError, match='completion receipt'):
        bundle_from_run(manifest, batches, root, THEMES, completion=receipt)


def test_bound_terminal_receipt_is_packaged_without_granting_review(root):
    card, release = example()
    manifest, batches = frozen_run(root, [card], [release], ['interface-experience'])
    manifest['completion_contract'] = 'source-bound-completion-v1'
    receipt = completion_receipt(manifest, batches, True)
    receipt['supervisor'] = {'exit_code': 0, 'watchdog_stop': None}
    result = bundle_from_run(manifest, batches, root, THEMES, completion=receipt)
    assert len(result['run_completion_sha256']) == 64
    assert result['predictions'][0]['classification_status'] == 'automated-candidate'


@pytest.mark.parametrize('defect', ['missing', 'duplicate', 'review', 'wrong-input', 'failed', 'contract', 'policy', 'previous-label', 'schema-type', 'preclassified-type'])
def test_incomplete_or_unbound_runs_cannot_be_packaged(root, defect):
    card, release = example(); manifest, batches = frozen_run(root, [card], [release], ['interface-experience'])
    if defect == 'missing':
        batches = []
    elif defect == 'duplicate':
        batches *= 2
    elif defect == 'review':
        batches[0]['predictions'][0]['reviewer'] = 'The model'
    elif defect == 'wrong-input':
        batches[0]['predictions'][0]['input_sha256'] = '0' * 64
    elif defect == 'failed':
        batches[0]['validation_error'] = 'No valid output'
    elif defect == 'contract':
        manifest['classification_contract_sha256'] = {}
    elif defect == 'policy':
        manifest['policy'] += 'Unfrozen change.'
    elif defect == 'previous-label':
        manifest['inputs'][0]['input']['theme'] = 'Leaked previous classification'
    elif defect == 'schema-type':
        batches[0]['predictions'][0]['schema_version'] = True
    else:
        manifest['inputs'][0]['preclassified'] = []
    with pytest.raises(ValueError):
        bundle_from_run(manifest, batches, root, THEMES)


def test_bundle_is_optional_explicit_and_invalidated_by_definition_changes(root):
    assert load_candidate_bundle(root, THEMES) is None
    with pytest.raises(FileNotFoundError):
        load_candidate_bundle(root, THEMES, root / 'missing.json')
    card, release = example(); payload = bundle(root, [card], [release], ['interface-experience'])
    dest = root / '_scripts/semantic_candidates.json'; write_new_json(dest, payload)
    loaded = load_candidate_bundle(root, THEMES)
    assert loaded['_bundle_sha256'] == hashlib.sha256(dest.read_bytes()).hexdigest()
    with (root / '_scripts/themes.yaml').open('a') as f:
        f.write('\n# Vocabulary revision must invalidate the frozen contract.\n')
    with pytest.raises(ValueError, match='classification contract'):
        load_candidate_bundle(root, THEMES)


@pytest.mark.parametrize('change', ['source', 'title', 'release-title', 'date', 'model', 'theme', 'duplicate', 'digest'])
def test_stale_or_invalid_candidates_fail_before_applying_changes(root, change):
    card, release = example(); payload = bundle(root, [card], [release], ['interface-experience'])
    if change == 'source':
        card['evidence'][0]['quote'] += ' More source evidence.'
    elif change == 'title':
        card['title'] = 'A different display title'
    elif change == 'release-title':
        release['title'] = 'A different release context'
    elif change == 'date':
        card['date'] = release['date'] = '2026-07-02'
    elif change == 'model':
        payload['predictions'][0]['model'] = {**MODEL, 'revision': 'other'}
    elif change == 'theme':
        payload['predictions'][0]['theme'] = 'invented'
    elif change == 'duplicate':
        payload['predictions'] *= 2
    else:
        card['kind'] = 'digest'
    before = deepcopy(card)
    with pytest.raises(ValueError):
        apply_candidates([card], [release], THEMES, {}, payload)
    assert card == before


def test_model_application_is_idempotent_and_never_grants_review(root):
    card, release = example(); before = deepcopy(card)
    payload = bundle(root, [card], [release], ['interface-experience'])
    current, changes, report = apply_candidates([card], [release], THEMES, {}, payload)
    assert card == before and current[0]['theme'] == 'interface-experience'
    assert source_fingerprint(current[0]) == source_fingerprint(card)
    assert current[0]['title'] == card['title'] and current[0]['slug'] == card['slug']
    assert report['applied'] == 1 and len(changes) == 1 and valid_theme_review(current[0]) is None
    again, changes, _ = apply_candidates(current, [release], THEMES, {}, payload)
    assert again == current and changes == []
    text = render_theme_markdown('interface-experience', current)
    assert 'No capability evidence has been verified' in text
    assert 'No classifications have been individually reviewed' in text
    assert 'Unreviewed archive candidates' in text


def test_valid_editorial_decisions_override_model_labels_and_retirement(root):
    card, release = example(); payload = bundle(root, [card], [release], ['skip'])
    review = {'theme': 'interface-experience', 'source_sha256': source_fingerprint(card),
              'reviewer': 'Test editor', 'reviewed_on': '2026-11-11', 'rationale': 'The picker layout changes.'}
    reviews = {card['card_id']: review}
    result, _, report = apply_candidates([card], [release], THEMES, reviews, payload)
    result = attach_theme_reviews(result, reviews)
    assert result[0]['theme'] == review['theme'] and valid_theme_review(result[0]) == review
    assert report['reviewed_overrides'] == 1 and report['applied'] == 0
    reviews[card['card_id']] = {**review, 'theme': 'skip'}
    result, changes, _ = apply_candidates([card], [release], THEMES, reviews, payload)
    assert not result and changes[0]['reason'] == 'evidence-bound editorial decision'


def test_missing_predictions_and_retired_ids_remain_explicit(root):
    card, release = example()
    other, _ = example('example-two', 'memory', 'Added maximum-memory limits for local models.')
    payload = bundle(root, [card], [release], ['skip'])
    result, changes, report = apply_candidates([card, other], [release], THEMES, {}, payload)
    assert len(result) == 1 and result[0]['theme'] == 'reliability-performance'
    assert report['retired'] == 1 and report['uncovered_ordinary_cards'] == 1
    assert changes[0]['to'] == 'retired' and source_fingerprint(other) == source_fingerprint(result[0])
    result, changes, report = apply_candidates([], [release], THEMES, {}, payload)
    assert result == changes == [] and report['unused_predictions'] == 1


def test_candidate_bundle_replays_transactionally_in_refresh_and_collection(root):
    # Stub classifications verify the application path, never classifier quality.
    releases = [normalize_release({'name': 'cursor', 'display_name': 'Cursor'},
        release_date=f'2026-07-0{i + 1}', version=str(i), title=f'Release {i}', body=body,
        source_url=f'https://example.com/{i}', source_type='github_releases')
        for i, body in enumerate(['- Added a model selection button.', '- Added a channel subscription lookup.'])]
    collection = {'source': 'live', 'mode': 'full', 'releases': releases, 'errors': [],
                  'sources': [source_result('cursor', releases, complete=True, coverage='available-endpoint')]}
    pipeline.run_pipeline(root, 'seed', collection=collection, today='2026-07-29')
    archived_releases, cards, _ = read_history(root, {'cursor'}); assert len(cards) == 2
    cards.sort(key=lambda c: c['date'])
    paths = {frontmatter.load(p)['card_id']: p for p in (root / 'Changes').rglob('*.md')}
    paths[cards[0]['card_id']].write_text(paths[cards[0]['card_id']].read_text() + '\n\nReader research note.\n')
    proof = {c['card_id']: source_fingerprint(c) for c in cards}
    payload = bundle(root, cards, archived_releases, ['interface-experience', 'skip'])
    write_new_json(root / '_scripts/semantic_candidates.json', payload)
    first = pipeline.run_pipeline(root, 'apply', refresh=True, today='2026-07-29')
    assert first['semantic_candidates']['applied'] == 2 and first['semantic_candidates']['retired'] == 1
    current = frontmatter.load(paths[cards[0]['card_id']])
    retired = frontmatter.load(paths[cards[1]['card_id']])
    assert current['theme'] == 'interface-experience' and 'Reader research note.' in current.content
    assert 'Unreviewed candidate' in current.content and 'theme_review' not in current['record']
    assert retired['superseded'] is True
    for cid, p in paths.items():
        assert source_fingerprint(frontmatter.load(p)['record']) == proof[cid]
    repeat = pipeline.run_pipeline(root, 'repeat', refresh=True, today='2026-07-29')
    assert repeat['status'] == 'no-change' and repeat['changed_files'] == 0
    assert repeat['semantic_candidates']['unused_predictions'] == 1
    replay = pipeline.run_pipeline(root, 'collect-again', collection=collection, today='2026-07-29')
    assert replay['merged_cards'] == 1 and replay['semantic_candidates']['retired'] == 1
    bad = deepcopy(payload); bad['predictions'][0]['input_sha256'] = '0' * 64
    bad_path = root / 'stale.json'; write_new_json(bad_path, bad)
    before = snapshot(root)
    with pytest.raises(ValueError, match='stale or conflicting'):
        pipeline.run_pipeline(root, 'reject-stale', refresh=True, semantic_candidates=bad_path, today='2026-07-29')
    assert snapshot(root) == before
