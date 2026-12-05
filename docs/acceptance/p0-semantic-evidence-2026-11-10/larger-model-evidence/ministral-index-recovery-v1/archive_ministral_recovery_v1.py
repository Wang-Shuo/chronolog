"""Preserve the stale-index failure, independent verification and failed format probe."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys

from ministral_reasoning_v2 import ROOT, LAB, DISCOVERY, RECOVERY, OUT, read, sha
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import fingerprint, write_new_json

DEST = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/ministral-index-recovery-v1'
assert not DEST.exists()
failed = read(DISCOVERY / 'download-completion.json')
recovery = read(RECOVERY / 'completion.json')
assert failed['complete'] is False
assert recovery['complete'] is True and recovery['supervisor']['exit_code'] == 0
assert recovery['supervisor']['watchdog_stop'] is None
assert recovery['native_text_tensor_count'] == 927 and recovery['native_text_layer_count'] == 40
assert recovery['checkpoint_files_modified'] is False
assert recovery['tensor_verification_sha256'] == sha(RECOVERY / 'tensor-verification.json')
write_new_json(DISCOVERY / 'download-conclusion-v1.json', {
    'original_download_verification_complete': False,
    'failure': 'Pinned public index still maps six unquantized shards; repository supplies two quantized shards.',
    'all_public_files_obtained': True,
    'original_failed_receipt_preserved': True,
    'separate_verification': str((RECOVERY / 'completion.json').relative_to(ROOT)),
    'separate_verification_sha256': sha(RECOVERY / 'completion.json'),
    'checkpoint_files_modified': False, 'redownloaded': False,
})
write_new_json(LAB / 'ministral-reasoning-v1/conclusion.json', {
    'experiment_finished': True, 'inference_started': False,
    'method_protocol_frozen': False,
    'stopped_at': 'Initial download final verification failed; queued reasoning process correctly refused to proceed.',
    'candidate_installed': False, 'independent_samples_selected': False,
})
write_new_json(RECOVERY / 'conclusion.json', {
    'verification_complete': True,
    'all13_public_files_rehashed': len(recovery['files_sha256']) == 13,
    'native_text_loader_verified': True,
    'text_tensor_count': 927, 'text_layer_count': 40,
    'peak_gpu_gib_during_load_only': recovery['peak_gpu_gib'],
    'public_index_valid_for_conversion': False,
    'all_original_checkpoint_bytes_preserved': True,
    'no_visual_inference_or_visual_completeness_claim': True,
    'no_classification_quality_claim': True,
    'decision': 'Use native model-file enumeration and strict text loading, with this separate successful receipt. Keep the stale public index and original failure intact.',
    'completion_sha256': sha(RECOVERY / 'completion.json'),
})
target = OUT / 'probe-predictions.jsonl'
manifest = read(target.with_suffix('.manifest.json'))
receipt = read(target.with_suffix('.completion.json'))
rows = output_batches(target)
assert len(rows) == len(manifest['inputs']) == 6
assert receipt['complete'] is False and receipt['valid_predictions'] == 4
assert receipt['modeled_eos_completions'] == 6
assert receipt['native_thinking_completions'] == 0
assert receipt['supervisor']['exit_code'] == 2 and receipt['supervisor']['watchdog_stop'] is None
assert receipt['run_manifest_sha256'] == fingerprint(manifest)
assert receipt['run_predictions_sha256'] == fingerprint(rows)
assert receipt['sampled_token_stream_sha256'] == sha(target.with_suffix('.tokens.jsonl'))
assert all(row['termination'] == 'eos' for row in rows)
assert sum(bool(row['validation_error']) for row in rows) == 2
for request, row in zip(manifest['inputs'], rows):
    assert all(request[key] == row[key] for key in ('card_id', 'source_sha256', 'input_sha256'))
try:
    bundle_from_run(manifest, rows, ROOT, load_theme_vocabulary(ROOT / '_scripts/themes.yaml'), completion=receipt)
except ValueError as exc:
    rejection = str(exc)
else:
    raise AssertionError('Incomplete format probe must never be packaged')
assert not (OUT / 'validation-predictions.manifest.json').exists()
assert not (ROOT / '_scripts/semantic_candidates.json').exists()
write_new_json(OUT / 'conclusion.json', {
    'experiment_finished': True, 'resource_probe_gate_passed': False,
    'sample_size': 6, 'valid_final_outputs': 4, 'model_eos_completions': 6,
    'native_thinking_completions': 0,
    'failure': 'Two completions added explanatory prose instead of one category code. Four returned a single code; none emitted native reasoning markers.',
    'elapsed_s': receipt['supervisor']['elapsed_s'], 'peak_gpu_gib': receipt['peak_gpu_gib'],
    'production_packaging_rejected': True, 'packaging_rejection': rejection,
    'validation133_run': False, 'old90_run': False, 'quality_score_not_computed': True,
    'outputs_repaired_or_replaced': False, 'candidate_installed': False,
    'new_independent_samples_selected': False, 'old_labels_changed': False,
    'best_old_development_unchanged': {'correct': 74, 'total': 90},
    'best_grouped_development_unchanged': {'correct': 96, 'total': 133},
    'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
    'decision': 'Do not expand this method. Keep every generated token and failed receipt. A separately frozen experiment may test a prompt-supplied native reasoning opener; it must not repair these outputs.',
})

paths = [Path(__file__), LAB / 'download_ministral_v1.py', LAB / 'verify_ministral_checkpoint_v1.py',
         LAB / 'ministral_reasoning_v1.py', LAB / 'follow_ministral_experiment_v1.py',
         LAB / 'ministral_reasoning_v2.py', LAB / 'follow_ministral_experiment_v2.py',
         DISCOVERY / 'download-plan.json', DISCOVERY / 'download-completion.json',
         DISCOVERY / 'download-conclusion-v1.json', DISCOVERY / 'download-worker.log',
         DISCOVERY / 'download-supervisor.log', DISCOVERY / 'checkpoint-verification.log']
for directory in (LAB / 'ministral-reasoning-v1', RECOVERY, OUT):
    paths.extend(path for path in sorted(directory.iterdir()) if path.is_file())
DEST.mkdir()
source_hashes, archived_hashes = {}, {}
for path in paths:
    destination = DEST / path.relative_to(LAB)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    digest = sha(path)
    assert sha(destination) == digest
    source_hashes[str(path.relative_to(ROOT))] = digest
    archived_hashes[str(destination.relative_to(ROOT))] = digest
write_new_json(DEST / 'evidence-manifest.json', {
    'recorded_at': datetime.now(timezone.utc).isoformat(),
    'index_failure_preserved': True, 'independent_native_text_verification_complete': True,
    'v2_resource_probe_passed': False, 'candidate_installed': False,
    'source_files_sha256': source_hashes, 'archived_files_sha256': archived_hashes,
    'copied_files_verified': len(archived_hashes),
})
for name, digest in archived_hashes.items():
    assert sha(ROOT / name) == digest
print(json.dumps({'archived': str(DEST), 'verified_files': len(archived_hashes),
                  'native_text_verification_passed': True, 'v2_format_probe_passed': False}))
