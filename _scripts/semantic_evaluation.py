"""Read-only production replay and exact scoring for the predeclared v3 design.

These checks do not select samples, run models, grant reviews, or establish
independent human approval. A score alone cannot complete the product's P0.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
import hashlib
import math
from pathlib import Path

from _scripts.semantic_candidates import apply_candidates, bundle_from_run, classification_contract
from _scripts.semantic_model import fingerprint, prepare_request
from _scripts.semantic_review import source_fingerprint


def replay_run(sample: dict, releases: list[dict], manifest: dict, batches: list[dict],
               themes: dict, root: Path, completion: dict | None) -> dict:
    """Replay a complete run through the publication helper with empty reviews."""
    if manifest.get('completion_contract') != 'source-bound-completion-v1':
        raise ValueError('application replay requires a source-bound completion receipt')
    cards = [case['card'] for case in sample['cases']]
    requests = {r['card_id']: r for r in manifest['inputs']}
    if (not cards or len({c['card_id'] for c in cards}) != len(cards)
            or len(requests) != len(manifest['inputs']) or set(requests) != {c['card_id'] for c in cards}):
        raise ValueError('application replay must cover the complete distinct frozen sample')
    by_release = {r['release_id']: r for r in releases}
    if len(by_release) != len(releases):
        raise ValueError('duplicate source release')
    for card in cards:
        release = by_release.get(card['source_release'])
        if release is None:
            raise ValueError('application replay is missing a source release')
        request = prepare_request(card, release)
        if any(request[k] != requests[card['card_id']].get(k)
               for k in ('input', 'source_sha256', 'input_sha256', 'preclassified')):
            raise ValueError('application replay input differs from frozen source/context')
    bundle = bundle_from_run(manifest, batches, root, themes, completion=completion)
    applied, _, report = apply_candidates(cards, releases, themes, {}, bundle)
    actual = {c['card_id']: c['theme'] for c in applied}
    expected = {p['card_id']: p['theme'] for p in bundle['predictions']}
    sources = {c['card_id']: source_fingerprint(c) for c in cards}
    if (any(actual.get(cid, 'skip') != theme for cid, theme in expected.items())
            or any(source_fingerprint(c) != sources[c['card_id']] or 'theme_review' in c for c in applied)
            or report['applied'] != len(cards)
            or any(report[k] for k in ('reviewed_overrides', 'uncovered_ordinary_cards', 'unused_predictions'))):
        raise ValueError('production replay changed predictions, evidence, or review precedence')
    paths = ['semantic_candidates.py', 'semantic_repair.py', 'semantic_review.py', 'extract.py', 'semantic_evaluation.py']
    return {
        'application_contract': 'production-shared-semantic-replay-v1',
        'sample_fingerprint': fingerprint(sample), 'manifest_fingerprint': fingerprint(manifest),
        'predictions_fingerprint': fingerprint(batches), 'completion_fingerprint': fingerprint(completion),
        'releases_fingerprint': fingerprint(releases),
        'classification_contract_sha256': classification_contract(root),
        'application_code_sha256': {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                    for name in paths},
        'selected_inputs': len(cards), 'exact_output_replay': True,
        'source_fingerprints_preserved': True, 'editorial_reviews_supplied': 0,
        'application_report': report,
        'applied_predictions': [{'card_id': c['card_id'], 'theme': actual.get(c['card_id'], 'skip')} for c in cards],
        'scope': 'Production shared application helper only; no archive installation, full-vault transaction, publication, or semantic quality approval.',
    }


def _design_membership(sample: dict, protocol: dict, allocation: dict,
                       population: list[dict], exclusions: list[str]) -> tuple[list[dict], dict]:
    if (protocol.get('version') != 3 or protocol.get('planned_sample_size') != 180
            or protocol.get('numeric_target') != 0.9 or protocol.get('balanced_accuracy_target') != 0.9
            or protocol.get('raw_correct_required') != 162 or sample.get('threshold') != 0.9):
        raise ValueError('v3 requires 180 cases and both unchanged 90% thresholds')
    binding = {'protocol_fingerprint': fingerprint(protocol), 'allocation_fingerprint': fingerprint(allocation)}
    if sample.get('evaluation_design') != binding:
        raise ValueError('sample is not bound to the supplied evaluation design')
    rows = allocation.get('strata')
    if not isinstance(rows, list) or len(rows) != 90 or len(sample['cases']) != 180:
        raise ValueError('v3 requires every one of 90 strata and all 180 cases')
    source = {c['card_id']: c for c in population}
    if len(source) != len(population) or len(set(exclusions)) != len(exclusions) or not set(exclusions) <= set(source):
        raise ValueError('population and exclusion IDs must be distinct and consistent')
    excluded = set(exclusions)
    groups = defaultdict(list)
    for card in population:
        if card['kind'] != 'digest':
            groups[card['product']].append(card)
    if len(groups) != 45:
        raise ValueError('v3 population must cover all 45 products')
    membership, actual_counts = {}, {}
    for product, cards in groups.items():
        ordered = sorted(cards, key=lambda c: (c['date'], c['card_id']))
        mid = len(ordered) // 2
        for period, half in [('earlier', ordered[:mid]), ('later', ordered[mid:])]:
            key = product, period
            actual_counts[key] = len(half), sum(c['card_id'] not in excluded for c in half)
            membership.update({c['card_id']: key for c in half})
    planned = {}
    for row in rows:
        key = row.get('product'), row.get('period')
        quota = row.get('sample_quota')
        if (key in planned or key not in actual_counts or type(quota) is not int or quota not in (1, 2, 3)
                or (row.get('population_count'), row.get('eligible_count')) != actual_counts[key]
                or quota > row['eligible_count'] or quota == 1 and row['eligible_count'] != 1
                or row.get('estimation_weight_per_stratum') != '1/90'
                or Fraction(row.get('estimation_weight_per_record', '0')) != Fraction(1, 90 * quota)):
            raise ValueError('allocation is inconsistent with the original population/exclusions')
        planned[key] = row
    if (set(planned) != set(actual_counts) or sum(r['sample_quota'] for r in rows) != 180
            or {q: sum(r['sample_quota'] == q for r in rows) for q in (1, 2, 3)} != {1: 2, 2: 86, 3: 2}):
        raise ValueError('v3 allocation must retain the declared 1/2/3 quotas across 90 strata')
    observed = defaultdict(int)
    seen = set()
    for case in sample['cases']:
        card = case['card']; cid = card['card_id']
        if cid in seen or cid in excluded or cid not in membership:
            raise ValueError('sample contains duplicate, excluded, nonordinary or unknown records')
        seen.add(cid)
        key = membership[cid]
        if (card['product'] != key[0] or case.get('stratum') != key[1]
                or source_fingerprint(card) != source_fingerprint(source[cid])
                or any(card.get(field) != source[cid].get(field)
                       for field in ('title', 'product_name', 'kind'))):
            raise ValueError('sample stratum or evidence differs from the original population')
        observed[key] += 1
    if dict(observed) != {key: row['sample_quota'] for key, row in planned.items()}:
        raise ValueError('sample counts do not match every predeclared stratum quota')
    return rows, membership


def wilson_interval(correct: int, total: int) -> list[float]:
    z = 1.959963984540054
    p = correct / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return [max(0.0, center - half), min(1.0, center + half)]


def score_stratified(base: dict, sample: dict, labels: dict, manifest: dict, batches: list[dict],
                     themes: dict, root: Path, completion: dict | None, *, protocol: dict,
                     allocation: dict, population: list[dict], exclusions: list[str],
                     releases: list[dict], application: dict | None) -> dict:
    """Retain every case and require raw and equal-product/period accuracy."""
    rows, membership = _design_membership(sample, protocol, allocation, population, exclusions)
    if manifest.get('purpose') != 'confirmatory':
        raise ValueError('v3 scoring requires a confirmatory manifest, not a development run')
    cases = {row['card_id']: row for row in base['cases']}
    if len(cases) != 180 or set(cases) != {c['card']['card_id'] for c in sample['cases']}:
        raise ValueError('base score does not cover the complete frozen sample')
    stats, weighted, variance = [], Fraction(), Fraction()
    for row in rows:
        key = row['product'], row['period']
        items = [case for cid, case in cases.items() if membership[cid] == key]
        n, population_size = row['sample_quota'], row['eligible_count']
        correct = sum(case['correct'] for case in items)
        weighted += Fraction(correct, n * 90)
        if n < population_size:
            variance += Fraction(population_size - n, population_size * 90**2) * Fraction(correct * (n - correct), n**2 * (n - 1))
        stats.append({'product': key[0], 'period': key[1], 'sample_size': n, 'eligible_population': population_size,
                      'correct': correct, 'accuracy': correct / n,
                      'missing': sum(c['status'] == 'missing' for c in items),
                      'invalid': sum(c['status'] == 'invalid' for c in items), 'weight': '1/90'})
    raw = Fraction(base['correct'], 180)
    threshold = Fraction(9, 10)
    evidence_error, application_error = None, None
    try:
        expected_application = replay_run(sample, releases, manifest, batches, themes, root, completion)
        if (not isinstance(application, dict)
                or any(application.get(k) != value for k, value in expected_application.items())):
            raise ValueError('saved application replay is missing, stale, or belongs to another run')
    except (ValueError, KeyError, TypeError) as error:
        application_error = str(error)
    evidence_binding = {'sample_fingerprint': fingerprint(sample), 'application_fingerprint': fingerprint(application)}
    if labels.get('evaluation_evidence') != evidence_binding:
        evidence_error = 'labels must bind the frozen sample and the saved application replay'
    complete = base['complete'] and application_error is None and evidence_error is None
    return {**base, 'complete': complete,
            'threshold_met': complete and raw >= threshold and weighted >= threshold,
            'evaluation_version': 3, 'raw_accuracy_exact': str(raw), 'raw_correct_required': 162,
            'raw_threshold_met': raw >= threshold, 'balanced_accuracy': float(weighted),
            'balanced_accuracy_exact': str(weighted), 'balanced_threshold': 0.9,
            'balanced_threshold_met': weighted >= threshold,
            'raw_wilson_95': wilson_interval(base['correct'], 180),
            'balanced_design_variance_exact': str(variance), 'balanced_design_standard_error': math.sqrt(float(variance)),
            'uncertainty_scope': 'Raw Wilson interval is descriptive, not the weighted estimate interval. Stratified finite-population plug-in standard error can be zero for uniform observed strata; it is not proof of population perfection.',
            'strata': stats, 'application_replay_verified': application_error is None,
            'application_error': application_error, 'evaluation_evidence_error': evidence_error,
            'scope': base['scope'] + ' V3 additionally checks the full population/exclusion-derived quotas, source evidence, both 90% gates and a saved production-helper replay. Fingerprint binding does not prove review chronology or blinding. No classifier freeze, random selection, model run, full-vault publication, human signoff or whole-P0 completion is established by this score.'}
