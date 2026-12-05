"""Compute the old90 semantic-example component only for a separately successful mixture.

The original standalone expansion decision is immutable. This wrapper supplies
new execution authority and a distinct output directory while calling the exact
original worker, with its original protocol, inputs, model and inference code.
"""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

import dense_example_classifier_v1 as method
import dense_example_ensemble_v1 as mixture
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import fingerprint, write_new_json

ROOT, LAB = method.ROOT, method.LAB
ORIGINAL = method.OUT
OUT = mixture.OUT / 'component-development'
PLAN = OUT / 'protocol.json'
read, sha = method.read, method.sha


def authority():
    method.check_files()
    mixture.check()
    selected = read(mixture.OUT / 'validation-result.json')
    assert selected['protocol_sha256'] == sha(mixture.PLAN)
    assert selected['predeclared_expansion_gate_passed'] is True
    assert selected['selected_correct'] > 96 and selected['selected_weight'] > 0
    standalone = read(ORIGINAL / 'validation-result.json')
    assert standalone['complete'] is True
    assert standalone['predeclared_expansion_gate_passed'] is False
    assert read(ORIGINAL / 'pipeline-completion.json')['pipeline_complete'] is True
    assert not (ORIGINAL / 'development-predictions.manifest.json').exists()
    target = mixture.OUT / 'validation.jsonl'
    manifest = read(target.with_suffix('.manifest.json'))
    receipt = read(target.with_suffix('.completion.json'))
    bundle = bundle_from_run(manifest, output_batches(target), ROOT,
                             load_theme_vocabulary(ROOT / '_scripts/themes.yaml'),
                             completion=receipt)
    assert len(bundle['predictions']) == 133
    assert manifest['selection_sha256'] == sha(mixture.OUT / 'validation-result.json')
    assert receipt['supervisor'] == read(target.with_suffix('.supervisor.json'))
    app = read(mixture.OUT / 'validation-application.json')
    assert app['selected_inputs'] == 133
    assert app['exact_output_replay'] and app['source_fingerprints_preserved']
    assert app['editorial_reviews_supplied'] == 0
    assert app['application_report']['reviewed_overrides'] == 0
    assert app['production_bundle_installed'] is False
    for name, digest in app['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    return selected


def check():
    selected = authority()
    plan = read(PLAN)
    for name, digest in plan['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    assert plan['selected_weight'] == selected['selected_weight']
    assert plan['original_method_protocol_sha256'] == sha(method.PLAN)
    return plan


def prepare():
    selected = authority()
    assert not OUT.exists(), 'refusing to overwrite a component run'
    OUT.mkdir()
    paths = [Path(__file__), Path(method.__file__), Path(mixture.__file__),
             method.PLAN, mixture.PLAN, mixture.SELECTION,
             ORIGINAL / 'validation-result.json', ORIGINAL / 'pipeline-completion.json',
             ORIGINAL / 'validation-predictions.manifest.json',
             mixture.OUT / 'validation-result.json',
             mixture.OUT / 'validation-application.json',
             LAB / 'replay_frozen_candidates.py',
             ROOT / '_scripts/run_layerwise_classification.py',
             ROOT / '_scripts/score_semantic_classification.py',
             ROOT / '_scripts/semantic_candidates.py']
    paths += [(mixture.OUT / 'validation').with_suffix(suffix) for suffix in
              ('.jsonl', '.manifest.json', '.completion.json', '.supervisor.json')]
    write_new_json(PLAN, {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Old90 component calculation for a successful, separately frozen mixture; not standalone expansion',
        'authority': 'The predeclared mixture exceeded96/133 and its complete candidate passed exact production replay',
        'selected_weight': selected['selected_weight'],
        'selected_grouped_correct': selected['selected_correct'],
        'original_standalone_expansion_gate_passed': False,
        'original_method_protocol_sha256': sha(method.PLAN),
        'method': 'Invoke the unchanged dense_example_classifier_v1.worker; change only its output directory binding in this isolated process. Keep original PLAN, model, full inputs, candidates, prompts, resource limits, and native inference functions.',
        'old_labels_changed': False, 'candidate_installed': False,
        'new_independent_samples_selected': False,
        'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in paths},
    })
    method.emit({'component_authority_frozen': True,
                 'selected_weight': selected['selected_weight']})


def run():
    check()
    plan = method.check_files()
    target = OUT / 'development-predictions.jsonl'
    assert not any(target.with_suffix(suffix).exists() for suffix in
                   ('.jsonl', '.manifest.json', '.completion.json', '.worker-completion.json', '.supervisor.json'))
    manifest = copy.deepcopy(read(ORIGINAL / 'validation-predictions.manifest.json'))
    manifest.update(split='development', output_path=str(target),
        input_file_sha256=read(method.SOURCES['development'])['input_file_sha256'],
        candidate_inputs_sha256=fingerprint(read(ROOT / plan['candidate_inputs']['development'])),
        baseline_component=plan['baseline_components']['development'],
        inputs=read(ROOT / plan['inputs']['development']),
        execution_authority_sha256=sha(PLAN),
        scope='Development component authorized by the separately successful mixture; standalone expansion remains rejected; no installation')
    path = target.with_suffix('.manifest.json')
    write_new_json(path, manifest)
    status = method.supervise([sys.executable, str(Path(__file__)), 'worker', '--manifest', str(path)],
                              plan['resources'], 'development')
    write_new_json(target.with_suffix('.supervisor.json'), status)
    receipt_path = target.with_suffix('.worker-completion.json')
    receipt = read(receipt_path) if receipt_path.exists() else {'complete': False, 'stop': 'worker exited without receipt'}
    if status['exit_code'] != 0 or status['watchdog_stop']:
        receipt.update(complete=False, stop=status['watchdog_stop'] or receipt.get('stop') or 'worker failure')
    receipt['supervisor'] = status
    write_new_json(target.with_suffix('.completion.json'), receipt)
    check()
    method.emit({'complete': receipt['complete'], 'component_only': True, **status})
    return 0 if receipt['complete'] else 2


def worker(path):
    check()
    manifest = read(path)
    assert manifest['execution_authority_sha256'] == sha(PLAN)
    assert manifest['split'] == 'development'
    assert manifest['inputs'] == read(ROOT / method.check_files()['inputs']['development'])
    method.OUT = OUT
    result = method.worker(path)
    check()
    return result


def verify():
    check()
    method.OUT = OUT
    method.verify('development')
    assert read(OUT / 'development-verification.json')['passed']
    method.emit({'verified_component_count': 90, 'standalone_expansion_still_rejected': True})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'run', 'worker', 'verify'])
    parser.add_argument('--manifest', type=Path)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    elif args.action == 'run':
        raise SystemExit(run())
    elif args.action == 'worker':
        raise SystemExit(worker(args.manifest))
    else:
        verify()
