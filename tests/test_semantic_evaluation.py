"""The independent evaluation must retain its source, strata and failure gates."""
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pytest

from _scripts.extract import load_theme_vocabulary
from _scripts.replay_semantic_classification import main as replay_main
from _scripts.run_layerwise_classification import completion_receipt
from _scripts.score_semantic_classification import main as score_main, score
from _scripts.semantic_candidates import classification_contract
from _scripts.semantic_evaluation import replay_run, score_stratified
from _scripts.semantic_model import build_policy, fingerprint, prediction_record, prepare_request

ROOT = Path(__file__).resolve().parents[1]
THEMES = load_theme_vocabulary(ROOT / '_scripts/themes.yaml')
POLICY = build_policy(THEMES)
MODEL = {'name': 'synthetic/evaluation-fixture', 'revision': 'fixture-only', 'runtime': 'no model executed'}


def bind_design(state):
    state['sample']['evaluation_design'] = {
        'protocol_fingerprint': fingerprint(state['protocol']),
        'allocation_fingerprint': fingerprint(state['allocation']),
    }


def materialize_run(state, wrong_ids=()):
    wrong = set(wrong_ids)
    state['batches'] = [{'predictions': [prediction_record(request,
        {'theme': 'model-support' if request['card_id'] in wrong else 'interface-experience',
         'reason': 'Synthetic fixture output; no archive evidence or model evaluation.'}, POLICY, MODEL)]}
        for request in state['manifest']['inputs']]
    state['completion'] = completion_receipt(state['manifest'], state['batches'], True,
        supervisor={'exit_code': 0, 'watchdog_stop': None})
    state['application'] = replay_run(state['sample'], state['releases'], state['manifest'],
                                     state['batches'], THEMES, ROOT, state['completion'])
    state['labels']['evaluation_evidence'] = {
        'sample_fingerprint': fingerprint(state['sample']),
        'application_fingerprint': fingerprint(state['application']),
    }


@pytest.fixture
def study():
    population, releases, excluded, strata, cases = [], [], [], [], []
    sparse = {('fixture-p00', 'earlier'), ('fixture-p01', 'later')}
    extra = {('fixture-p02', 'earlier'), ('fixture-p03', 'later')}
    for index in range(45):
        product = f'fixture-p{index:02d}'
        for period, date in [('earlier', '2001-01-01'), ('later', '2002-01-01')]:
            key = product, period
            release_id = f'{product}-{period}-release'
            releases.append({'release_id': release_id, 'product': product, 'date': date,
                             'title': 'Synthetic evaluation fixture release'})
            cards = [{'card_id': f'evaluation-fixture-{product}-{period}-{i}', 'product': product,
                      'product_name': product, 'date': date, 'source_release': release_id,
                      'title': f'Synthetic evaluation fixture {index}/{period}/{i}', 'kind': 'change',
                      'theme': 'model-support', 'evidence': [{'quote': 'Synthetic evaluation fixture, not an archive announcement.',
                                                             'source_release': 'https://example.test/fixture'}]}
                     for i in range(5)]
            population.extend(cards)
            eligible = cards
            if key in sparse:
                excluded.extend(c['card_id'] for c in cards[:4])
                eligible = cards[4:]
            quota = 1 if key in sparse else 3 if key in extra else 2
            strata.append({'product': product, 'period': period, 'population_count': 5,
                           'eligible_count': len(eligible), 'sample_quota': quota,
                           'estimation_weight_per_stratum': '1/90',
                           'estimation_weight_per_record': str(Fraction(1, 90 * quota))})
            cases.extend({'card': deepcopy(card), 'stratum': period} for card in eligible[:quota])
    sample = {'threshold': 0.9, 'cases': cases}
    by_release = {r['release_id']: r for r in releases}
    requests = [prepare_request(case['card'], by_release[case['card']['source_release']]) for case in cases]
    for index, request in enumerate(requests):
        request['id'] = index
    state = {'sample': sample, 'population': population, 'exclusions': excluded,
             'releases': releases, 'allocation': {'strata': strata},
             'protocol': {'version': 3, 'planned_sample_size': 180, 'numeric_target': 0.9,
                          'balanced_accuracy_target': 0.9, 'raw_correct_required': 162},
             'manifest': {'inputs': requests, 'policy': POLICY, 'policy_sha256': hashlib.sha256(POLICY.encode()).hexdigest(),
                          'model': MODEL, 'model_files_sha256': {}, 'purpose': 'confirmatory', 'dry_run': False,
                          'classification_contract_sha256': classification_contract(ROOT),
                          'completion_contract': 'source-bound-completion-v1'},
             'labels': {'labels': ['interface-experience'] * 180}}
    bind_design(state)
    materialize_run(state)
    return state


def evaluate(state):
    base = score(state['sample'], state['labels'], state['manifest'], state['batches'], THEMES,
                 completion=state['completion'])
    return score_stratified(base, state['sample'], state['labels'], state['manifest'], state['batches'],
        THEMES, ROOT, state['completion'], protocol=state['protocol'], allocation=state['allocation'],
        population=state['population'], exclusions=state['exclusions'], releases=state['releases'],
        application=state['application'])


def test_complete_production_replay_and_exact_balanced_score(study):
    result = evaluate(study)
    assert result['complete'] and result['threshold_met'] and result['application_replay_verified']
    assert result['correct'] == result['sample_size'] == 180
    assert result['raw_accuracy_exact'] == result['balanced_accuracy_exact'] == '1'
    assert len(result['strata']) == 90 and result['balanced_design_standard_error'] == 0
    assert result['raw_wilson_95'][0] > 0.97
    assert not result['human_approved']


@pytest.mark.parametrize('raw_only', [True, False])
def test_neither_raw_nor_balanced_threshold_can_pass_alone(study, raw_only):
    rows = study['allocation']['strata']
    special_quota, regular_count = (1, 8) if raw_only else (3, 7)
    keys = {(r['product'], r['period']) for r in rows if r['sample_quota'] == special_quota}
    keys.update((r['product'], r['period']) for r in [r for r in rows if r['sample_quota'] == 2][:regular_count])
    wrong = [case['card']['card_id'] for case in study['sample']['cases']
             if (case['card']['product'], case['stratum']) in keys]
    materialize_run(study, wrong)
    result = evaluate(study)
    assert result['complete'] and not result['threshold_met']
    assert result['raw_threshold_met'] is raw_only
    assert result['balanced_threshold_met'] is not raw_only
    assert result['correct'] == (162 if raw_only else 160)


@pytest.mark.parametrize('failure', ['missing', 'stale_prediction', 'batch_error'])
def test_bad_predictions_keep_all180_in_both_denominators(study, failure):
    if failure == 'missing':
        study['batches'].pop()
    elif failure == 'stale_prediction':
        study['batches'][-1]['predictions'][0]['input_sha256'] = '0' * 64
    else:
        study['batches'][-1]['validation_error'] = 'worker rejected this output'
    result = evaluate(study)
    assert result['sample_size'] == 180 and result['correct'] == 179
    assert result['raw_threshold_met'] and result['balanced_threshold_met']
    assert not result['complete'] and not result['threshold_met']
    assert sum(r['sample_size'] for r in result['strata']) == 180
    assert sum(r['missing'] + r['invalid'] for r in result['strata']) == 1


@pytest.mark.parametrize('failure', ['missing_receipt', 'failed_receipt', 'no_contract', 'stale_application', 'unbound_labels'])
def test_perfect_rows_cannot_bypass_completion_application_or_label_binding(study, failure):
    if failure == 'missing_receipt':
        study['completion'] = None
    elif failure == 'failed_receipt':
        study['completion']['supervisor']['exit_code'] = 2
    elif failure == 'no_contract':
        study['manifest'].pop('completion_contract')
    elif failure == 'stale_application':
        study['application']['applied_predictions'][0]['theme'] = 'model-support'
    else:
        study['labels'].pop('evaluation_evidence')
    result = evaluate(study)
    assert result['correct'] == 180
    assert not result['complete'] and not result['threshold_met']
    assert result['application_error'] or result['evaluation_evidence_error']


@pytest.mark.parametrize('failure', ['excluded', 'wrong_period', 'changed_population', 'changed_weight', 'weaker_threshold', 'development'])
def test_design_drift_or_development_cannot_be_scored_as_confirmatory(study, failure):
    if failure == 'excluded':
        study['exclusions'].append(study['sample']['cases'][0]['card']['card_id'])
    elif failure == 'wrong_period':
        study['sample']['cases'][0]['stratum'] = 'later'
    elif failure == 'changed_population':
        study['population'][0]['date'] = '2003-01-01'
    elif failure == 'changed_weight':
        study['allocation']['strata'][0]['estimation_weight_per_record'] = '1/180'
        bind_design(study)
    elif failure == 'weaker_threshold':
        study['sample']['threshold'] = 0.5
    else:
        study['manifest']['purpose'] = 'development'
    with pytest.raises(ValueError):
        evaluate(study)


def test_design_standard_error_uses_finite_population_correction(study):
    case = next(c for c in study['sample']['cases'] if c['card']['product'] == 'fixture-p04' and c['stratum'] == 'earlier')
    materialize_run(study, [case['card']['card_id']])
    result = evaluate(study)
    assert result['balanced_design_variance_exact'] == '1/54000'


def test_replay_rejects_release_context_drift(study):
    study['releases'][0]['title'] = 'Changed context after inference'
    with pytest.raises(ValueError, match='context'):
        replay_run(study['sample'], study['releases'], study['manifest'], study['batches'], THEMES, ROOT, study['completion'])


@pytest.mark.parametrize('field,value', [('title', 'Altered fixture title'),
                                       ('product_name', 'Altered fixture product'),
                                       ('kind', 'digest')])
def test_sample_cannot_rewrite_original_model_input_fields(study, field, value):
    study['sample']['cases'][0]['card'][field] = value
    with pytest.raises(ValueError, match='original population'):
        evaluate(study)


def test_retired_prediction_is_scored_without_dropping_case(study):
    request = study['manifest']['inputs'][0]
    study['batches'][0]['predictions'][0] = prediction_record(
        request, {'theme': 'skip', 'reason': 'Synthetic non-event fixture.'}, POLICY, MODEL)
    study['completion'] = completion_receipt(study['manifest'], study['batches'], True,
        supervisor={'exit_code': 0, 'watchdog_stop': None})
    study['application'] = replay_run(study['sample'], study['releases'], study['manifest'],
        study['batches'], THEMES, ROOT, study['completion'])
    study['labels']['labels'][0] = 'skip'
    study['labels']['evaluation_evidence']['application_fingerprint'] = fingerprint(study['application'])
    result = evaluate(study)
    assert result['complete'] and result['correct'] == result['sample_size'] == 180
    assert study['application']['application_report']['retired'] == 1
    assert study['application']['applied_predictions'][0]['theme'] == 'skip'

    study['labels']['labels'][0] = 'interface-experience'
    result = evaluate(study)
    assert result['complete'] and result['correct'] == 179 and result['sample_size'] == 180
    assert result['cases'][0]['status'] == 'valid' and not result['cases'][0]['correct']


def test_cli_round_trip_and_no_legacy_downgrade(tmp_path, study):
    def save(name, value):
        path = tmp_path / name
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
        return path

    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    population = save('population.json', study['population'])
    exclusions = save('exclusions.json', {'card_ids': study['exclusions']})
    releases = save('releases.json', {'releases': study['releases']})
    study['allocation'].update(population_sha256=digest(population), current_exclusion_snapshot_sha256=digest(exclusions))
    allocation = save('allocation.json', study['allocation'])
    study['protocol']['allocation_sha256'] = digest(allocation)
    protocol = save('protocol.json', study['protocol'])
    bind_design(study)
    sample = save('sample.json', study['sample'])
    study['manifest'].update(input_file_sha256=digest(sample), release_file_sha256=digest(releases))
    materialize_run(study)
    save('predictions.manifest.json', study['manifest'])
    save('predictions.completion.json', study['completion'])
    predictions = tmp_path / 'predictions.jsonl'
    predictions.write_text(''.join(json.dumps(batch) + '\n' for batch in study['batches']))
    application = tmp_path / 'application.json'
    assert replay_main(['--sample', str(sample), '--releases', str(releases), '--predictions', str(predictions), '--output', str(application)]) == 0
    study['labels']['evaluation_evidence'] = {'sample_fingerprint': fingerprint(study['sample']),
                                            'application_fingerprint': fingerprint(json.loads(application.read_text()))}
    labels = save('labels.json', study['labels'])
    output = tmp_path / 'score.json'
    common = ['--sample', str(sample), '--labels', str(labels), '--predictions', str(predictions), '--output', str(output)]
    with pytest.raises(SystemExit):
        score_main(common)
    assert not output.exists()
    design = ['--evaluation-protocol', str(protocol), '--allocation', str(allocation), '--population', str(population),
              '--exclusions', str(exclusions), '--releases', str(releases), '--application', str(application)]
    score_main(common + design)
    result = json.loads(output.read_text())
    assert result['threshold_met'] and result['complete'] and result['balanced_accuracy'] == 1
    assert str(application) in result['artifact_sha256']
    before = output.read_bytes()
    with pytest.raises(FileExistsError):
        score_main(common + design)
    assert output.read_bytes() == before
