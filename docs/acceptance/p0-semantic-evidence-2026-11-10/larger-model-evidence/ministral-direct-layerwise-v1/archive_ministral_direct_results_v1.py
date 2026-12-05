"""Archive valid-but-worse direct classification and its predeclared mixture check."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

from ministral_direct_layerwise_v1 import ROOT, LAB, OUT, read, sha, emit, check_files, COUNTS
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json

EVIDENCE = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence'
plan = check_files()
summary = {}
for split in ('probe', 'validation'):
    target = OUT / (split + '-predictions.jsonl')
    manifest, rows = read(target.with_suffix('.manifest.json')), output_batches(target)
    receipt = read(target.with_suffix('.completion.json'))
    assert receipt['complete'] is True and receipt['supervisor']['exit_code'] == 0
    assert receipt['supervisor']['watchdog_stop'] is None
    bundle = bundle_from_run(manifest, rows, ROOT, load_theme_vocabulary(ROOT / '_scripts/themes.yaml'), completion=receipt)
    assert len(bundle['predictions']) == COUNTS[split]
    verification = read(OUT / (split + '-verification.json'))
    assert verification['passed'] is True
    assert verification['completion_sha256'] == sha(target.with_suffix('.completion.json'))
    app = read(OUT / (split + '-application.json'))
    assert app['exact_output_replay'] and app['source_fingerprints_preserved']
    assert app['editorial_reviews_supplied'] == 0 and app['production_bundle_installed'] is False
    summary[split] = {'count': COUNTS[split], 'parent_elapsed_s': receipt['supervisor']['elapsed_s'],
        'inference_elapsed_s': sum(item['elapsed_s'] for item in receipt['batch_metrics']),
        'peak_gpu_gib': max(item['peak_gpu_gib'] for item in receipt['batch_metrics']),
        'modeled_records': sum(item['inputs'] for item in receipt['batch_metrics']),
        'production_replay_passed': True}
result = read(OUT / 'validation-result.json')
assert result['complete'] is True and result['correct'] == 68 and result['sample_size'] == 133
assert result['predeclared_expansion_gate_passed'] is False
assert read(OUT / 'pipeline-completion.json')['pipeline_complete'] is True
assert not (OUT / 'development-predictions.manifest.json').exists()
assert read(OUT / 'product-integrity.json')['archive_identical_to_r11_build'] is True
assert not (ROOT / '_scripts/semantic_candidates.json').exists()
write_new_json(OUT / 'conclusion.json', {
    'experiment_finished': True, 'execution_complete': True, 'resource_probe_passed': True,
    'runs': summary, 'strict_validation_correct': 68, 'sample_size': 133,
    'strict_validation_accuracy': 68/133, 'prior_grouped_best_correct': 96,
    'predeclared_expansion_gate_passed': False, 'old90_run': False,
    'candidate_installed': False, 'new_independent_samples_selected': False,
    'old_labels_changed': False, 'reasoning_generation_or_eos_not_claimed': True,
    'decision': 'Do not expand or install. Layerwise execution is valid and resource-bounded, but direct classification is materially worse than the existing development baseline.',
    'original_model_and_failed_experiments_preserved': True,
})

mixture = LAB / 'ministral-family-ensemble-v1'
selection = read(mixture / 'selection-plan.json')
mixed = read(mixture / 'validation-result.json')
assert selection['ministral_validation_result_file_existed_at_freeze'] is False
assert selection['ministral_quality_score_read_before_this_plan'] is False
assert [item['correct'] for item in mixed['results']] == [96, 91, 90, 78, 68]
assert mixed['selected_weight'] == 0 and mixed['selected_correct'] == 96
assert mixed['predeclared_expansion_gate_passed'] is False
assert not (mixture / 'development.jsonl').exists()
assert not (mixture / 'component-development').exists()
write_new_json(mixture / 'conclusion.json', {
    'experiment_finished': True, 'all_source_bound_components_complete': True,
    'weight_grid_frozen_before_new_model_quality_result': True,
    'ministral_weights': [0, 0.25, 0.5, 0.75, 1], 'validation_correct': [96, 91, 90, 78, 68],
    'selected_ministral_weight': 0, 'best_equals_unchanged_baseline': True,
    'strict_expansion_gate_passed': False, 'new_candidate_materialized': False,
    'old90_run_or_new_component_computed': False, 'candidate_installed': False,
    'new_independent_samples_selected': False, 'old_labels_changed': False,
    'best_old_development_unchanged': {'correct': 74, 'total': 90},
    'best_grouped_development_unchanged': {'correct': 96, 'total': 133},
    'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
    'decision': 'No new mixture improves grouped development. Retain the existing baseline and all failed or lower-quality experiments; do not expand or install.',
})

for folder, name, code in [
    (OUT, 'ministral-direct-layerwise-v1', ['ministral_direct_layerwise_v1.py',
        'ministral_layerwise_backend_v2.py', 'follow_ministral_direct_layerwise_v1.py']),
    (mixture, 'ministral-family-ensemble-v1', ['ministral_family_ensemble_v1.py']),
]:
    dest = EVIDENCE / name
    assert not dest.exists()
    dest.mkdir()
    paths = [Path(__file__), *[LAB / value for value in code],
             *[path for path in sorted(folder.iterdir()) if path.is_file()]]
    sources, copies = {}, {}
    for path in paths:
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
        'copied_files_verified': len(copies), 'quality_improvement': False,
        'candidate_installed': False, 'new_independent_samples_selected': False,
    })
    for filename, digest in copies.items():
        assert sha(ROOT / filename) == digest
    emit({'archived': str(dest), 'copied_files_verified': len(copies)})
emit({'direct_runs': summary, 'new_model_correct': 68, 'mixture_correct': [96, 91, 90, 78, 68]})
