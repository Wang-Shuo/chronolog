"""Preserve completed dense semantic-example experiments and their actual, unmodified scores."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import dense_example_classifier_v1 as method
import dense_example_ensemble_v1 as mixture
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json

ROOT, LAB, OUT = method.ROOT, method.LAB, method.OUT
EVIDENCE = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10'
ARCHIVE = EVIDENCE / 'larger-model-evidence'
read, sha = method.read, method.sha


def verify_run(folder, split, count, suffix='-predictions'):
    target = folder / (split + suffix + '.jsonl')
    manifest = read(target.with_suffix('.manifest.json'))
    receipt = read(target.with_suffix('.completion.json'))
    status = read(target.with_suffix('.supervisor.json'))
    assert receipt['complete'] is True and receipt['supervisor'] == status
    assert status['exit_code'] == 0 and status['watchdog_stop'] is None
    bundle = bundle_from_run(manifest, output_batches(target), ROOT,
                             load_theme_vocabulary(ROOT / '_scripts/themes.yaml'),
                             completion=receipt)
    assert len(bundle['predictions']) == count
    app = read(folder / (split + '-application.json'))
    assert app['exact_output_replay'] is True
    assert app['source_fingerprints_preserved'] is True
    assert app['editorial_reviews_supplied'] == 0
    assert app['application_report']['reviewed_overrides'] == 0
    assert app['production_bundle_installed'] is False
    assert app['selected_inputs'] == count
    metrics = receipt.get('batch_metrics', [])
    if suffix == '-predictions':
        verification = read(folder / (split + '-verification.json'))
        assert verification['passed'] is True
        assert verification['completion_sha256'] == sha(target.with_suffix('.completion.json'))
        assert verification['protocol_sha256'] == sha(method.PLAN)
        for item in metrics:
            assert item['complete'] and item['shared_cache_integrity_checks'] == 64
            assert len(item['layer_seconds']) == 64
            assert item['additional_quantization'] is False
    return {
        'count': count, 'parent_elapsed_s': status['elapsed_s'],
        'inference_elapsed_s': sum(item['elapsed_s'] for item in metrics),
        'peak_gpu_gib': max((item['peak_gpu_gib'] for item in metrics), default=None),
        'modeled_records': sum(item['inputs'] for item in metrics) if metrics else None,
        'production_replay_passed': True,
        'completion_sha256': sha(target.with_suffix('.completion.json')),
    }


def product_integrity():
    build = read(EVIDENCE / 'build-r11-verification.json')
    tested = read(EVIDENCE / 'completion-scoring-v1/verification.json')
    # Read through the existing production helpers in their own environment.
    # The separate MLX environment has no collection or Markdown packages.
    state = json.loads(subprocess.check_output([
        str(ROOT / '.venv/bin/python'), '-c',
        'import json; from pathlib import Path; from _scripts.operations import code_snapshot; '
        'from _scripts.transaction import snapshot; '
        'print(json.dumps(dict(vault=snapshot(Path.cwd()), code=code_snapshot(Path.cwd())), sort_keys=True))',
    ], cwd=ROOT, text=True))
    current = state['vault']
    digest = hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()
    assert digest == build['vault_snapshot_sha256']
    current_code = state['code']
    assert set(current_code) == set(build['code_sha256'])
    changed = sorted(name for name, value in current_code.items()
                     if value != build['code_sha256'][name])
    assert changed == sorted(tested['changed_code_after_r11_build'])
    assert all(current_code[name] == tested['artifacts_sha256'][name] for name in changed)
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    result = {
        'complete': True, 'checked_at': datetime.now(timezone.utc).isoformat(),
        'archive_identical_to_r11_build': True, 'vault_snapshot_sha256': digest,
        'vault_file_count': len(current),
        'snapshot_serialization': 'Same as r11:json.dumps(snapshot,sort_keys=True), default separators',
        'only_post_r11_code_changes': changed,
        'all_post_r11_changes_match_762_tested_snapshot': True,
        'new_production_code_changes': False, 'candidate_installed': False,
        'why_tests_and_build_not_repeated': 'Only isolated experiments and acceptance evidence changed; archive and tested source remain identical.',
    }
    write_new_json(OUT / 'product-integrity.json', result)
    return result


def paired_diagnostic():
    """Describe changes on known development cases without changing any labels."""
    baseline_manifest, baseline_rows, _ = method.component(method.BASELINE / 'validation')
    current_manifest = read(OUT / 'validation-predictions.manifest.json')
    assert baseline_manifest['inputs'] == current_manifest['inputs']
    current = {row['card_id']: row['theme'] for batch in
               output_batches(OUT / 'validation-predictions.jsonl')
               for row in batch['predictions']}
    result = read(OUT / 'validation-result.json')
    transitions = {'both_correct': 0, 'corrected': 0, 'regressed': 0,
                   'both_wrong_same_prediction': 0, 'both_wrong_different_prediction': 0}
    changed = []
    for item in result['cases']:
        cid = item['card_id']
        previous = baseline_rows[cid]['predictions'][0]['theme']
        prediction, expected = current[cid], item['expected']
        assert prediction == item['prediction']
        old_ok, new_ok = previous == expected, prediction == expected
        key = ('both_correct' if old_ok and new_ok else
               'corrected' if new_ok else 'regressed' if old_ok else
               'both_wrong_same_prediction' if previous == prediction else
               'both_wrong_different_prediction')
        transitions[key] += 1
        if prediction != previous:
            changed.append({'card_id': cid, 'expected': expected, 'previous': previous,
                            'prediction': prediction, 'transition': key})
    assert sum(transitions.values()) == 133
    assert transitions['both_correct'] + transitions['regressed'] == 96
    assert transitions['both_correct'] + transitions['corrected'] == result['correct']
    diagnostic = {
        'purpose': 'Paired diagnosis on previously known133 development records; not independent evidence',
        'sample_size': 133, 'baseline_correct': 96, 'dense_example_correct': result['correct'],
        'net_change': result['correct'] - 96, 'transitions': transitions,
        'changed_predictions': changed, 'old_labels_changed': False,
        'source_inputs_identical': True, 'statistical_improvement_claimed': False,
    }
    write_new_json(OUT / 'validation-paired-diagnostic.json', diagnostic)
    return transitions


def archive(folder, code, extra=()):
    dest = ARCHIVE / folder.name
    assert not dest.exists(), 'refusing to overwrite an archive'
    paths = [Path(__file__), *code, *extra,
             *[path for path in sorted(folder.rglob('*')) if path.is_file()]]
    sources, copies = {}, {}
    dest.mkdir()
    for path in dict.fromkeys(paths):
        destination = dest / path.relative_to(LAB)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        digest = sha(path)
        assert sha(destination) == digest
        sources[str(path.relative_to(ROOT))] = digest
        copies[str(destination.relative_to(ROOT))] = digest
    write_new_json(dest / 'evidence-manifest.json', {
        'recorded_at': datetime.now(timezone.utc).isoformat(),
        'source_files_sha256': sources, 'archived_files_sha256': copies,
        'copied_files_verified': len(copies),
        'candidate_installed': False, 'new_independent_samples_selected': False,
        'limitation': 'Repeated development experiments, not independent acceptance.',
    })
    for name, digest in copies.items():
        assert sha(ROOT / name) == digest
    method.emit({'archived': str(dest), 'copied_files_verified': len(copies)})


def main():
    method.check_files()
    mixture.check()
    pipeline = read(OUT / 'pipeline-completion.json')
    assert pipeline['pipeline_complete'] is True
    result = read(OUT / 'validation-result.json')
    assert result['complete'] is True and result['sample_size'] == 133
    runs = {split: verify_run(OUT, split, count)
            for split, count in [('probe', 6), ('validation', 133)]}
    old_development = None
    if result['predeclared_expansion_gate_passed']:
        assert pipeline['old90_run'] is True
        runs['development'] = verify_run(OUT, 'development', 90)
        old_development = read(OUT / 'development-result.json')
        assert old_development['complete'] and old_development['sample_size'] == 90
    else:
        assert pipeline['old90_run'] is False
        assert not (OUT / 'development-predictions.manifest.json').exists()
    selected = read(mixture.OUT / 'validation-result.json')
    selection = read(mixture.SELECTION)
    assert selected['complete'] and selected['sample_size'] == 133
    assert selection['dense_example_validation_result_file_existed_at_freeze'] is False
    assert selection['dense_example_quality_score_read_before_this_plan'] is False
    mixed_runs, mixed_development = {}, None
    if selected['predeclared_expansion_gate_passed']:
        mixed_runs = {split: verify_run(mixture.OUT, split, count, suffix='')
                      for split, count in [('validation', 133), ('development', 90)]}
        mixed_development = read(mixture.OUT / 'development-result.json')
        assert mixed_development['complete'] and mixed_development['sample_size'] == 90
    else:
        assert not (mixture.OUT / 'validation.jsonl').exists()
        assert not (mixture.OUT / 'development.jsonl').exists()
        assert not (mixture.OUT / 'component-development').exists()
    transitions = paired_diagnostic()
    integrity = product_integrity()
    common = {
        'recorded_at': datetime.now(timezone.utc).isoformat(),
        'experiment_finished': True, 'candidate_installed': False,
        'new_independent_samples_selected': False, 'old_labels_changed': False,
        'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
        'original_model_and_failed_experiments_preserved': True,
        'product_integrity_sha256': sha(OUT / 'product-integrity.json'),
        'quality_target': 0.9, 'independent_acceptance_passed': False,
    }
    write_new_json(OUT / 'conclusion.json', {
        **common, 'execution_complete': True, 'resource_probe_passed': True,
        'runs': runs, 'strict_validation_correct': result['correct'], 'sample_size': 133,
        'strict_validation_accuracy': result['correct'] / 133,
        'prior_grouped_best_correct': 96,
        'paired_validation_transitions': transitions,
        'predeclared_expansion_gate_passed': result['predeclared_expansion_gate_passed'],
        'old90_run': old_development is not None,
        'old_development': ({key: old_development[key] for key in
            ('complete', 'sample_size', 'correct', 'accuracy', 'threshold_met')}
            if old_development else None),
        'reasoning_generation_or_eos_not_claimed': True,
        'decision': ('Retain the full development results for comparison; no automatic installation or independent acceptance.'
            if old_development else 'Do not expand the standalone method: it did not strictly exceed96/133. Preserve complete output and all replay evidence.'),
    })
    write_new_json(mixture.OUT / 'conclusion.json', {
        **common, 'all_source_bound_components_complete': True,
        'weight_grid_frozen_before_dense_example_quality_result': True,
        'dense_example_weights': [item['dense_example_weight'] for item in selected['results']],
        'validation_correct': [item['correct'] for item in selected['results']],
        'selected_dense_example_weight': selected['selected_weight'],
        'selected_correct': selected['selected_correct'],
        'strict_expansion_gate_passed': selected['predeclared_expansion_gate_passed'],
        'new_candidate_materialized': bool(mixed_runs), 'runs': mixed_runs,
        'old_development': ({key: mixed_development[key] for key in
            ('complete', 'sample_size', 'correct', 'accuracy', 'threshold_met')}
            if mixed_development else None),
        'decision': ('Retain the improved grouped-development mixture and actual old90 score; do not claim independent acceptance or auto-install.'
            if mixed_development else 'No distinct mixture improves grouped development; no new candidate or old90 component computed.'),
    })
    archive(OUT, [LAB / 'dense_example_classifier_v1.py', LAB / 'follow_dense_example_experiment_v1.py',
                  LAB / 'combine_precision_predictions_v1.py', LAB / 'replay_frozen_candidates.py'],
            [method.retrieval.PLAN, method.retrieval.OUT / 'completion.json',
             method.retrieval.OUT / 'verification.json', method.retrieval.OUT / 'diagnostic.json',
             LAB / 'dense-retrieval-context-diagnostic-v1.json'])
    extra_code = [LAB / 'dense_example_ensemble_v1.py']
    component_runner = LAB / 'dense_example_ensemble_component_v1.py'
    if component_runner.exists() and (mixture.OUT / 'component-development').exists():
        extra_code.append(component_runner)
    archive(mixture.OUT, extra_code)
    method.emit({'standalone_correct': result['correct'],
                 'mixture_correct': selected['selected_correct'],
                 'archive_files': integrity['vault_file_count']})


if __name__ == '__main__':
    main()
