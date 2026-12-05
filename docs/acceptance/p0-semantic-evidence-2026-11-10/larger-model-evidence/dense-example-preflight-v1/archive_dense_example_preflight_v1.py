"""Preserve completed resource evidence while the complete133 run continues."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

import dense_example_classifier_v1 as method
import dense_example_ensemble_v1 as mixture
import archive_shortlist_results_v1 as integrity_helper
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json

ROOT, LAB, OUT = method.ROOT, method.LAB, method.OUT
read, sha = method.read, method.sha
plan = method.check_files()
method.retrieval.verified()
verification = read(OUT / 'probe-verification.json')
receipt = read(OUT / 'probe-predictions.completion.json')
manifest = read(OUT / 'probe-predictions.manifest.json')
assert verification['passed'] and verification['completion_sha256'] == sha(OUT / 'probe-predictions.completion.json')
assert verification['protocol_sha256'] == sha(method.PLAN)
assert receipt['supervisor'] == read(OUT / 'probe-predictions.supervisor.json')
assert receipt['supervisor']['exit_code'] == 0 and receipt['supervisor']['watchdog_stop'] is None
bundle = bundle_from_run(manifest, output_batches(OUT / 'probe-predictions.jsonl'), ROOT,
    load_theme_vocabulary(ROOT / '_scripts/themes.yaml'), completion=receipt)
assert len(bundle['predictions']) == 6
app = read(OUT / 'probe-application.json')
assert app['exact_output_replay'] and app['source_fingerprints_preserved']
assert app['editorial_reviews_supplied'] == 0 and app['application_report']['reviewed_overrides'] == 0
assert app['production_bundle_installed'] is False
selection = read(mixture.SELECTION)
assert selection['dense_example_validation_result_file_existed_at_freeze'] is False
assert selection['dense_example_quality_score_read_before_this_plan'] is False
for name, digest in selection['artifacts_sha256'].items():
    assert sha(ROOT / name) == digest
assert (OUT / 'validation-predictions.manifest.json').exists()
assert not (OUT / 'validation-predictions.completion.json').exists()
assert not (OUT / 'validation-result.json').exists()
preflight = OUT / 'preflight'
preflight.mkdir()
integrity_helper.OUT = preflight
integrity = integrity_helper.product_integrity()
checkpoint = {
    'recorded_at': datetime.now(timezone.utc).isoformat(),
    'resource_probe_complete': True, 'resource_probe_count': 6,
    'parent_elapsed_s': receipt['supervisor']['elapsed_s'],
    'peak_gpu_gib': max(row['peak_gpu_gib'] for row in receipt['batch_metrics']),
    'production_application_replay_passed': True,
    'full133_started': True, 'full133_complete': False,
    'full133_quality_result_available': False,
    'active_exec_session_observed_by_caller': 19776,
    'remaining_work': 'Follow the same active process to terminal state; verify complete133 quality and replay, follow the frozen old90 gate, then execute the predeclared mixture comparison. Never restart because observation expired.',
    'old_development_best_unchanged': {'correct': 74, 'total': 90},
    'grouped_development_best_unchanged': {'correct': 96, 'total': 133},
    'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
    'old_labels_changed': False, 'candidate_installed': False,
    'new_independent_samples_selected': False, 'archive_content_uploaded': False,
    'protocol_sha256': sha(method.PLAN), 'probe_completion_sha256': sha(OUT / 'probe-predictions.completion.json'),
    'product_integrity_sha256': sha(preflight / 'product-integrity.json'),
}
write_new_json(preflight / 'checkpoint.json', checkpoint)
dest = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/dense-example-preflight-v1'
assert not dest.exists()
paths = [Path(__file__), LAB / 'dense_example_classifier_v1.py',
         LAB / 'follow_dense_example_experiment_v1.py', LAB / 'dense_example_ensemble_v1.py',
         LAB / 'dense_example_ensemble_component_v1.py', LAB / 'archive_shortlist_results_v1.py',
         mixture.SELECTION, method.PLAN, OUT / 'pipeline-plan.json']
paths += sorted(OUT.glob('probe*'))
paths += [OUT / (split+suffix) for split in ('validation','development')
          for suffix in ('-inputs.json','-example-inputs.json')]
paths += sorted(preflight.iterdir())
sources, copies = {}, {}
for path in dict.fromkeys(paths):
    assert path.is_file()
    target = dest / path.relative_to(LAB)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)
    digest = sha(path)
    assert sha(target) == digest
    sources[str(path.relative_to(ROOT))] = digest
    copies[str(target.relative_to(ROOT))] = digest
write_new_json(dest / 'evidence-manifest.json', {
    'source_files_sha256': sources, 'archived_files_sha256': copies,
    'copied_files_verified': len(copies),
    'only_completed_probe_and_frozen_files_copied': True,
    'live_pipeline_or_validation_logs_not_copied': True,
    'classification_quality_acceptance_claimed': False,
    'candidate_installed': False, 'new_independent_samples_selected': False,
})
method.emit({**checkpoint, 'archived_files_verified': len(copies),
             'archive_identical_to_r11': integrity['archive_identical_to_r11_build']})
