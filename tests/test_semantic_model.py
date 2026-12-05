"""A model candidate must be attributable, source-bound, and never a review."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from _scripts.extract import load_theme_vocabulary
from _scripts.common import read_yaml
from _scripts.semantic_model import (
    build_policy, prepare_request, parse_response, prediction_record,
    prediction_matches, write_new_json,
)
from _scripts.semantic_review import valid_theme_review
from _scripts.run_semantic_classification import make_batches
from _scripts.score_semantic_classification import score

THEMES = load_theme_vocabulary(Path(__file__).resolve().parents[1] / '_scripts/themes.yaml')
POLICY = build_policy(THEMES)
MODEL = {'name': 'local/test-model', 'revision': 'frozen-revision', 'runtime': 'test-runtime'}


def card():
    return {'card_id': 'example-2026-11-10-aabbcc', 'product': 'example', 'product_name': 'Example',
            'date': '2026-11-10', 'source_release': 'release-1', 'title': 'New model picker',
            'kind': 'change', 'theme': 'model-support',
            'evidence': [{'quote': 'The model picker has a clearer layout.', 'source_release': 'https://example.com/release'}]}


def release():
    return {'release_id': 'release-1', 'product': 'example', 'date': '2026-11-10', 'title': 'Interface update'}


def test_request_does_not_leak_previous_classification_and_preserves_source():
    original = card(); snapshot = deepcopy(original)
    request = prepare_request(original, release())
    changed = {**original, 'theme': 'voice', 'theme_review': {'theme': 'voice'}, 'theme_matches': ['voice']}
    assert request == prepare_request(changed, release())
    assert original == snapshot
    assert request['input']['evidence'] == [original['evidence'][0]['quote']]
    with pytest.raises(ValueError, match='mixed digests'):
        prepare_request({**original, 'kind': 'digest'}, release())
    with pytest.raises(ValueError, match='does not belong'):
        prepare_request(original, {**release(), 'product': 'other'})


def test_every_theme_has_an_explicit_model_definition():
    assert len(THEMES) == 30  # 29 official themes plus holding
    for slug, spec in THEMES.items():
        assert spec['definition'] in POLICY
        assert f'{slug}:' in POLICY


def test_synthetic_examples_are_separate_from_source_evidence_and_cover_the_taxonomy():
    examples = read_yaml(Path(__file__).resolve().parents[1] / '_scripts/theme_examples.yaml')['examples']
    assert {example['theme'] for example in examples} == {*THEMES, 'skip'}
    policy = build_policy(THEMES, examples)
    assert 'not facts about any tracked product' in policy
    assert policy != POLICY
    for invalid in [{'text': 'A change', 'reason': 'A reason', 'theme': 'invented'},
                    {'text': 'A change', 'reason': 'A reason', 'theme': []}]:
        with pytest.raises(ValueError, match='teaching example'):
            build_policy(THEMES, [invalid])


def test_prediction_expiration_covers_all_inputs_and_policy_not_only_source():
    original = card(); request = prepare_request(original, release())
    prediction = prediction_record(request, {'theme': 'interface-experience', 'reason': 'Picker layout changed.'}, POLICY, MODEL)
    assert prediction_matches(prediction, request, POLICY, THEMES)
    variations = [
        ({**original, 'title': 'A changed display title'}, release()),
        ({**original, 'date': '2026-11-11'}, {**release(), 'date': '2026-11-11'}),
        ({**original, 'evidence': [{'quote': 'New evidence.', 'source_release': 'https://example.com/release'}]}, release()),
        (original, {**release(), 'title': 'A different release context'}),
    ]
    for candidate, context in variations:
        assert not prediction_matches(prediction, prepare_request(candidate, context), POLICY, THEMES)
    assert not prediction_matches(prediction, request, POLICY + '\nNew boundary.', THEMES)
    assert not prediction_matches({**prediction, 'model': None}, request, POLICY, THEMES)
    assert not prediction_matches({**prediction, 'theme': 'invented'}, request, POLICY, THEMES)
    assert not prediction_matches({**prediction, 'reviewer': 'Model'}, request, POLICY, THEMES)
    assert valid_theme_review({**original, 'theme_review': prediction}) is None


@pytest.mark.parametrize('response', [
    [],
    [{'id': 2, 'theme': 'interface-experience', 'reason': 'Wrong row'}],
    [{'id': True, 'theme': 'interface-experience', 'reason': 'Boolean id'}],
    [{'id': 1, 'theme': 'unknown', 'reason': 'Invented category'}],
    [{'id': 1, 'theme': 'interface-experience', 'reason': 'A change', 'reviewer': 'model'}],
    [{'id': 1, 'theme': 'interface-experience', 'reason': ''}],
])
def test_invalid_model_responses_cannot_be_applied(response):
    with pytest.raises(ValueError):
        parse_response(json.dumps(response), [1], THEMES)


def test_complete_aligned_response_and_append_only_artifacts(tmp_path):
    rows = [{'id': 1, 'theme': 'interface-experience', 'reason': 'Picker layout changed.'},
            {'id': 2, 'theme': 'skip', 'reason': 'Standalone media widget.'}]
    assert parse_response(json.dumps(rows), [1, 2], THEMES) == rows
    with pytest.raises(ValueError):
        parse_response(json.dumps([rows[0], rows[0]]), [1, 2], THEMES)
    path = tmp_path / 'frozen.json'
    write_new_json(path, rows)
    with pytest.raises(FileExistsError):
        write_new_json(path, [])
    assert json.loads(path.read_text()) == rows


def test_batching_never_silently_truncates_or_drops_evidence():
    requests = [{'id': n, 'card_id': str(n), 'input': {'evidence': ['x' * 40]}} for n in range(5)]
    batches = make_batches(requests, 2, 150)
    assert [request for batch in batches for request in batch] == requests
    assert max(len(batch) for batch in batches) == 2
    with pytest.raises(ValueError, match='must not be truncated'):
        make_batches(requests, 2, 20)


def test_scoring_keeps_missing_and_invalid_cases_in_the_denominator():
    first = card(); second = {**card(), 'card_id': 'example-2026-11-10-second'}
    requests = [prepare_request(c, release()) for c in (first, second)]
    predictions = [prediction_record(request, {'theme': 'interface-experience', 'reason': 'Layout changed.'}, POLICY, MODEL) for request in requests]
    sample = {'cases': [{'card': first}, {'card': second}], 'threshold': 0.9}
    labels = {'labels': ['interface-experience', 'interface-experience']}
    manifest = {'inputs': requests, 'policy': POLICY, 'model': MODEL, 'purpose': 'development'}
    result = score(sample, labels, manifest, [{'predictions': predictions[:1]}], THEMES)
    assert result['accuracy'] == 0.5 and not result['complete'] and not result['threshold_met']
    stale = {**predictions[1], 'input_sha256': 'stale'}
    result = score(sample, labels, manifest, [{'predictions': [predictions[0], stale]}], THEMES)
    assert result['accuracy'] == 0.5 and result['cases'][1]['status'] == 'invalid'
    result = score(sample, labels, manifest, [{'predictions': predictions}], THEMES)
    assert result['threshold_met'] and not result['confirmatory_run'] and not result['human_approved']
    with pytest.raises(ValueError, match='omitted'):
        score(sample, labels, {**manifest, 'purpose': 'confirmatory', 'inputs': requests[:1]}, [], THEMES)
    with pytest.raises(ValueError, match='frozen source evidence'):
        score(sample, labels, {**manifest, 'inputs': [{**requests[0], 'source_sha256': 'other-source'}, requests[1]]}, [], THEMES)


@pytest.mark.parametrize('failure', ['missing', 'worker_failure', 'watchdog', 'manifest_mismatch', 'prediction_mismatch'])
def test_complete_prediction_rows_cannot_pass_scoring_after_failed_completion(failure):
    from _scripts.run_layerwise_classification import completion_receipt

    item = card(); request = prepare_request(item, release())
    manifest = {'inputs':[request], 'policy':POLICY, 'model':MODEL, 'purpose':'confirmatory',
                'completion_contract':'source-bound-completion-v1'}
    batch = [{'predictions':[prediction_record(request,
        {'theme':'interface-experience','reason':'Layout changed.'},POLICY,MODEL)]}]
    sample = {'cases':[{'card':item}], 'threshold':0.9}
    labels = {'labels':['interface-experience']}
    receipt = completion_receipt(manifest,batch,True,
        supervisor={'exit_code':0,'watchdog_stop':None})
    passed = score(sample,labels,manifest,batch,THEMES,completion=receipt)
    assert passed['complete'] and passed['threshold_met'] and passed['completion_error'] is None
    if failure == 'missing':
        receipt = None
    elif failure == 'worker_failure':
        receipt['supervisor']['exit_code'] = 2
    elif failure == 'watchdog':
        receipt['supervisor']['watchdog_stop'] = 'deadline exceeded'
    elif failure == 'manifest_mismatch':
        receipt['run_manifest_sha256'] = '0'*64
    else:
        receipt['run_predictions_sha256'] = '0'*64
    failed = score(sample,labels,manifest,batch,THEMES,completion=receipt)
    assert failed['correct'] == failed['valid_predictions'] == failed['sample_size'] == 1
    assert not failed['complete'] and not failed['threshold_met']
    assert 'completion receipt' in failed['completion_error']
