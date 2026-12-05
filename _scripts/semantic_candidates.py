"""Apply complete, source-bound model output without granting editorial review.

The optional bundle is an offline input, never a model-service call. Normal
pipelines keep their existing behavior when no bundle is installed. This module
is shared by publication and future frozen classifier acceptance runs.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from _scripts.extract import card_kind
from _scripts.semantic_model import fingerprint, prediction_matches, prepare_request
from _scripts.semantic_repair import repair_semantics
from _scripts.semantic_review import reviewed_theme
from _scripts.semantic_text import classification_text

VERSION = 1
DEFAULT_BUNDLE = '_scripts/semantic_candidates.json'
PREDICTION_FIELDS = {
    'schema_version', 'prompt_version', 'card_id', 'source_sha256', 'input_sha256',
    'policy_sha256', 'model', 'theme', 'rationale', 'classification_status',
}


def classification_contract(root: Path) -> dict[str, str]:
    """Changing the vocabulary or preparation code invalidates an old bundle."""
    files = {
        'themes.yaml': root / '_scripts/themes.yaml',
        'semantic_model.py': Path(__file__).with_name('semantic_model.py'),
        'semantic_text.py': Path(__file__).with_name('semantic_text.py'),
    }
    return {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()}


def _valid_digest(value) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r'[a-f0-9]{64}', value))


def _check_prediction(prediction: dict, policy: str, model: dict, themes: dict) -> None:
    if (not isinstance(prediction, dict) or set(prediction) != PREDICTION_FIELDS
            or type(prediction.get('schema_version')) is not int
            or not isinstance(prediction.get('card_id'), str) or not prediction['card_id']
            or any(not _valid_digest(prediction.get(k)) for k in ('source_sha256', 'input_sha256', 'policy_sha256'))
            or prediction.get('model') != model
            or not prediction_matches(prediction, prediction, policy, themes)):
        raise ValueError('invalid automatic classification; model output cannot assert editorial review')


def validate_completion(manifest: dict, batches: list[dict], completion: dict | None,
                        requested: int, valid_predictions: int) -> None:
    """Require a successful, source-bound final receipt for runs declaring it."""
    contract = manifest.get('completion_contract')
    if contract not in (None, 'source-bound-completion-v1'):
        raise ValueError('unsupported model completion contract')
    if contract is None:
        return
    supervisor = completion.get('supervisor') if isinstance(completion, dict) else None
    if (not isinstance(completion, dict) or type(completion.get('version')) is not int
            or completion['version'] != 1 or completion.get('complete') is not True
            or completion.get('stop') is not None
            or type(completion.get('requested')) is not int or completion['requested'] != requested
            or type(completion.get('valid_predictions')) is not int
            or completion['valid_predictions'] != valid_predictions
            or completion.get('run_manifest_sha256') != fingerprint(manifest)
            or completion.get('run_predictions_sha256') != fingerprint(batches)
            or not isinstance(supervisor, dict) or type(supervisor.get('exit_code')) is not int
            or supervisor['exit_code'] != 0 or supervisor.get('watchdog_stop') is not None):
        raise ValueError('missing, failed, or mismatched model completion receipt')


def bundle_from_run(manifest: dict, batches: list[dict], root: Path, themes: dict,
                    completion: dict | None = None) -> dict:
    """Package only a complete run frozen against the current input contract."""
    contract = classification_contract(root)
    if (manifest.get('dry_run') is not False
            or manifest.get('classification_contract_sha256') != contract):
        raise ValueError('model run has no matching frozen classification contract')
    policy, model = manifest.get('policy'), manifest.get('model')
    if (not isinstance(policy, str) or not policy.strip() or not isinstance(model, dict)
            or manifest.get('policy_sha256') != hashlib.sha256(policy.encode()).hexdigest()):
        raise ValueError('invalid frozen model policy')
    inputs = manifest.get('inputs')
    if not isinstance(inputs, list) or not inputs:
        raise ValueError('model run contains no frozen inputs')
    requests, input_ids = {}, set()
    for request in inputs:
        if (not isinstance(request, dict) or not isinstance(request.get('card_id'), str)
                or request['card_id'] in requests or not isinstance(request.get('input'), dict)
                or type(request.get('id')) is not int or request['id'] in input_ids
                or set(request['input']) != {'product', 'title', 'release_context', 'evidence'}
                or any(not isinstance(request['input'][key], str) for key in ('product', 'title', 'release_context'))
                or not isinstance(request['input']['evidence'], list) or not request['input']['evidence']
                or any(not isinstance(quote, str) for quote in request['input']['evidence'])
                or request.get('preclassified') not in (None, 'skip')
                or request.get('input_sha256') != fingerprint(request['input'])
                or not _valid_digest(request.get('source_sha256'))):
            raise ValueError('invalid or duplicate frozen model input')
        requests[request['card_id']] = request
        input_ids.add(request['id'])
    predictions = {}
    for batch in batches:
        if (not isinstance(batch, dict) or batch.get('validation_error')
                or not isinstance(batch.get('predictions'), list) or not batch['predictions']):
            raise ValueError('failed model output cannot be installed')
        for prediction in batch.get('predictions', []):
            _check_prediction(prediction, policy, model, themes)
            cid = prediction['card_id']
            if cid not in requests or cid in predictions:
                raise ValueError('unexpected or duplicate model prediction')
            if not prediction_matches(prediction, requests[cid], policy, themes):
                raise ValueError(f'model prediction does not match its frozen input: {cid}')
            if requests[cid].get('preclassified') == 'skip' and prediction['theme'] != 'skip':
                raise ValueError(f'model prediction contradicts deterministic non-event handling: {cid}')
            predictions[cid] = deepcopy(prediction)
    if set(predictions) != set(requests):
        raise ValueError('model output is incomplete; missing predictions cannot be dropped')
    completion_contract = manifest.get('completion_contract')
    validate_completion(manifest, batches, completion, len(requests), len(predictions))
    bundle = {
        'version': VERSION, 'classification_contract_sha256': contract,
        'policy': policy, 'policy_sha256': hashlib.sha256(policy.encode()).hexdigest(),
        'model': deepcopy(model), 'model_files_sha256': deepcopy(manifest.get('model_files_sha256', {})),
        'run_manifest_sha256': fingerprint(manifest), 'run_predictions_sha256': fingerprint(batches),
        'predictions': [predictions[cid] for cid in requests],
        'scope': 'Automated candidates only; no individual theme or capability review is granted.',
    }
    if completion_contract:
        bundle['run_completion_sha256'] = fingerprint(completion)
    return bundle


def load_candidate_bundle(root: Path, themes: dict, path: Path | None = None) -> dict | None:
    """The default is opt-in by installation; an explicit missing path is an error."""
    selected = path if path is not None else root / DEFAULT_BUNDLE
    if path is None and not selected.exists():
        return None
    raw = selected.read_bytes()
    payload = json.loads(raw)
    if (not isinstance(payload, dict) or type(payload.get('version')) is not int or payload.get('version') != VERSION
            or payload.get('classification_contract_sha256') != classification_contract(root)):
        raise ValueError('semantic candidate bundle is incompatible with the current classification contract')
    policy, model = payload.get('policy'), payload.get('model')
    if (not isinstance(policy, str) or not policy.strip() or not isinstance(model, dict)
            or payload.get('policy_sha256') != hashlib.sha256(policy.encode()).hexdigest()):
        raise ValueError('invalid semantic candidate policy')
    rows = payload.get('predictions')
    if not isinstance(rows, list) or not rows:
        raise ValueError('semantic candidate bundle contains no predictions')
    seen = set()
    for prediction in rows:
        _check_prediction(prediction, policy, model, themes)
        if prediction['card_id'] in seen:
            raise ValueError('duplicate semantic candidate')
        seen.add(prediction['card_id'])
    payload['_bundle_sha256'] = hashlib.sha256(raw).hexdigest()
    return payload


def apply_candidates(cards: list[dict], releases: list[dict], themes: dict,
                     reviews: dict, bundle: dict) -> tuple[list[dict], list[dict], dict]:
    """Use the same precedence and source checks for refresh and new collection.

    The bundle must first pass load_candidate_bundle or bundle_from_run.
    Valid editorial decisions take precedence. Any stale candidate for an unreviewed
current card aborts before publication. Missing candidates use existing rules and
are counted explicitly; they are not model successes or reviewed classifications.
Mixed digests stay under the existing digest policy.
"""
    predictions = {p['card_id']: p for p in bundle['predictions']}
    if len(predictions) != len(bundle['predictions']):
        raise ValueError('duplicate semantic candidate')
    if len({c['card_id'] for c in cards}) != len(cards):
        raise ValueError('duplicate source card')
    by_release = {r['release_id']: r for r in releases}
    if len(by_release) != len(releases):
        raise ValueError('duplicate source release')
    fallback, modeled, changes, matched = [], {}, [], set()
    report = {'bundle_predictions': len(predictions), 'applied': 0, 'retired': 0,
              'reviewed_overrides': 0, 'uncovered_ordinary_cards': 0,
              'policy_sha256': bundle['policy_sha256'], 'model': deepcopy(bundle['model'])}
    for card in cards:
        cid = card['card_id']; prediction = predictions.get(cid)
        reviewed = reviewed_theme(card, reviews)
        if reviewed is not None:
            if prediction:
                matched.add(cid); report['reviewed_overrides'] += 1
            fallback.append(card)
            continue
        if card.get('kind') == 'digest':
            if prediction:
                raise ValueError(f'ordinary-card prediction refers to a mixed digest: {cid}')
            fallback.append(card)
            continue
        if prediction is None:
            report['uncovered_ordinary_cards'] += 1
            fallback.append(card)
            continue
        release = by_release.get(card['source_release'])
        if release is None:
            raise ValueError(f'missing source release for model candidate: {cid}')
        request = prepare_request(card, release)
        _check_prediction(prediction, bundle['policy'], bundle['model'], themes)
        if (not prediction_matches(prediction, request, bundle['policy'], themes)
                or request['preclassified'] == 'skip' and prediction['theme'] != 'skip'):
            raise ValueError(f'stale or conflicting semantic candidate: {cid}')
        matched.add(cid); report['applied'] += 1
        theme = prediction['theme']
        if theme == 'skip':
            report['retired'] += 1
            changes.append({'card_id': cid, 'from': card['theme'], 'to': 'retired',
                            'reason': 'source-bound automatic model candidate',
                            'prediction_sha256': fingerprint(prediction)})
            continue
        updated = {k: deepcopy(v) for k, v in card.items()
                   if k not in {'theme_matches', 'theme_suggestion', 'theme_review_reason', 'theme_review'}}
        updated.update(theme=theme, theme_resolution='source-bound-model-candidate-v1',
                       semantic_prediction=deepcopy(prediction))
        if updated.get('kind') == 'pricing' and theme != 'pricing-model':
            updated['kind'] = card_kind([classification_text(e['quote']) for e in card['evidence']], theme)
        modeled[cid] = updated
        if updated != card:
            changes.append({'card_id': cid, 'from': card['theme'], 'to': theme,
                            'reason': 'source-bound automatic model candidate',
                            'prediction_sha256': fingerprint(prediction)})
    repaired, fallback_changes = repair_semantics(fallback, themes, reviews)
    all_cards = {c['card_id']: c for c in repaired} | modeled
    result = [all_cards[c['card_id']] for c in cards if c['card_id'] in all_cards]
    order = {c['card_id']: i for i, c in enumerate(cards)}
    changes.extend(fallback_changes); changes.sort(key=lambda c: order[c['card_id']])
    report['unused_predictions'] = len(set(predictions) - matched)
    return result, changes, report
