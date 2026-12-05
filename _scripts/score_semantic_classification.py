#!/usr/bin/env python3
"""Score a frozen semantic-model run without editorial corrections or omissions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from _scripts.common import read_yaml
from _scripts.semantic_candidates import validate_completion
from _scripts.semantic_model import prediction_matches, write_new_json
from _scripts.semantic_review import source_fingerprint


def score(sample: dict, labels: dict, manifest: dict, batches: list[dict], themes: dict,
          completion: dict | None = None) -> dict:
    if len(sample['cases']) != len(labels['labels']):
        raise ValueError('every frozen sample case must have exactly one label')
    expected = {case['card']['card_id']: label for case, label in zip(sample['cases'], labels['labels'])}
    if len(expected) != len(sample['cases']) or any(label not in {*themes, 'skip'} for label in expected.values()):
        raise ValueError('duplicate sample ids or invalid expected labels')
    requests = {request['card_id']: request for request in manifest['inputs']}
    if len(requests) != len(manifest['inputs']) or not set(requests) <= set(expected):
        raise ValueError('prediction inputs must be a distinct subset of the frozen sample')
    if manifest.get('purpose') == 'confirmatory' and set(requests) != set(expected):
        raise ValueError('confirmatory run omitted frozen cases')
    if manifest.get('dry_run'):
        raise ValueError('a dry run has no accuracy result')
    sources = {case['card']['card_id']: source_fingerprint(case['card']) for case in sample['cases']}
    if any(request.get('source_sha256') != sources[card_id] for card_id, request in requests.items()):
        raise ValueError('prediction input does not match the frozen source evidence')
    predictions, invalid = {}, set()
    for batch in batches:
        for prediction in batch.get('predictions', []):
            card_id = prediction.get('card_id')
            if card_id not in requests:
                raise ValueError('prediction is outside the frozen inputs')
            if card_id in predictions or card_id in invalid:
                raise ValueError('duplicate prediction')
            if (batch.get('validation_error')
                    or not prediction_matches(prediction, requests[card_id], manifest['policy'], themes)
                    or prediction.get('model') != manifest.get('model')):
                invalid.add(card_id)
            else:
                predictions[card_id] = prediction
    cases = []
    for case in sample['cases']:
        card = case['card']; card_id = card['card_id']
        prediction = predictions.get(card_id, {}).get('theme')
        cases.append({'card_id': card_id, 'product': card['product'], 'stratum': case.get('stratum'),
                      'expected': expected[card_id], 'prediction': prediction,
                      'correct': prediction == expected[card_id], 'requested': card_id in requests,
                      'status': 'valid' if prediction else 'invalid' if card_id in invalid else 'missing'})
    correct = sum(case['correct'] for case in cases)
    completion_error = None
    try:
        validate_completion(manifest, batches, completion, len(requests), len(predictions))
    except ValueError as exc:
        completion_error = str(exc)
    complete = len(predictions) == len(expected) and completion_error is None
    threshold = sample.get('threshold', 0.9)
    return {'purpose': manifest['purpose'], 'sample_size': len(cases), 'requested': len(requests),
            'valid_predictions': len(predictions), 'correct': correct, 'accuracy': correct / len(cases),
            'complete': complete, 'threshold': threshold,
            'completion_contract': manifest.get('completion_contract'),
            'completion_error': completion_error,
            'threshold_met': complete and correct / len(cases) >= threshold,
            'confirmatory_run': manifest['purpose'] == 'confirmatory',
            'human_approved': False,
            'scope': 'Exact single-label agreement. Missing or invalid predictions count as incorrect. Development results never establish independent accuracy; review corrections are not applied. Labels remain agent-assisted judgments unless independently approved.',
            'cases': cases}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sample', 'labels', 'predictions', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    design_options = ('evaluation_protocol', 'allocation', 'population', 'exclusions', 'releases', 'application')
    for name in design_options:
        parser.add_argument('--' + name.replace('_', '-'), type=Path)
    args = parser.parse_args(argv)
    selected = [getattr(args, name) is not None for name in design_options]
    if any(selected) and not all(selected):
        parser.error('v3 scoring requires protocol, allocation, population, exclusions, releases and saved application replay together')
    manifest_path = args.predictions.with_suffix('.manifest.json')
    manifest = json.loads(manifest_path.read_text())
    if manifest['input_file_sha256'] != hashlib.sha256(args.sample.read_bytes()).hexdigest():
        parser.error('sample differs from the one frozen before inference')
    themes = {spec['slug']: spec for spec in read_yaml(ROOT / '_scripts/themes.yaml')['themes']}
    completion_path = args.predictions.with_suffix('.completion.json')
    completion = (json.loads(completion_path.read_text())
                  if manifest.get('completion_contract') and completion_path.exists() else None)
    sample = json.loads(args.sample.read_text())
    if sample.get('evaluation_design') is not None and not all(selected):
        parser.error('an evaluation-design-bound sample cannot use the legacy single-threshold scoring path')
    labels = json.loads(args.labels.read_text())
    batches = [json.loads(line) for line in args.predictions.read_text().splitlines() if line.strip()]
    result = score(sample, labels, manifest, batches, themes, completion=completion)
    extra_paths = []
    if all(selected):
        from _scripts.semantic_evaluation import score_stratified

        protocol = json.loads(args.evaluation_protocol.read_text())
        allocation = json.loads(args.allocation.read_text())
        for path, digest in [(args.allocation, protocol.get('allocation_sha256')),
                             (args.population, allocation.get('population_sha256')),
                             (args.exclusions, allocation.get('current_exclusion_snapshot_sha256')),
                             (args.releases, manifest.get('release_file_sha256'))]:
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                parser.error('v3 design, population, exclusions or releases differ from the frozen file fingerprints')
        release_data = json.loads(args.releases.read_text())
        try:
            result = score_stratified(result, sample, labels, manifest, batches, themes, ROOT, completion,
                protocol=protocol, allocation=allocation, population=json.loads(args.population.read_text()),
                exclusions=json.loads(args.exclusions.read_text())['card_ids'],
                releases=release_data['releases'] if isinstance(release_data, dict) else release_data,
                application=json.loads(args.application.read_text()) if args.application.exists() else None)
        except (ValueError, KeyError, TypeError) as error:
            parser.error(str(error))
        extra_paths = [getattr(args, name) for name in design_options if getattr(args, name).exists()]
    result['artifact_sha256'] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in (args.sample, args.labels, args.predictions, manifest_path, *extra_paths)}
    if completion is not None:
        result['artifact_sha256'][str(completion_path)] = hashlib.sha256(completion_path.read_bytes()).hexdigest()
    write_new_json(args.output, result)
    print(json.dumps({key: value for key, value in result.items() if key not in {'cases', 'strata', 'artifact_sha256', 'scope'}}))


if __name__ == '__main__':
    main()
