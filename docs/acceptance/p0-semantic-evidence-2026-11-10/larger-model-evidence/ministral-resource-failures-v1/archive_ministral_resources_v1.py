"""Archive both failed native-reasoning resource probes without changing their receipts."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

from ministral_reasoning_v4 import ROOT, LAB, read, sha, emit
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import fingerprint, write_new_json

DEST = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/ministral-resource-failures-v1'
assert not DEST.exists()
summary = {}
for version, expected_count in ((3, 1), (4, 0)):
    folder = LAB / f'ministral-reasoning-v{version}'
    target = folder / 'probe-predictions.jsonl'
    manifest = read(target.with_suffix('.manifest.json'))
    receipt = read(target.with_suffix('.completion.json'))
    rows = output_batches(target)
    tokens = output_batches(target.with_suffix('.tokens.jsonl'))
    assert receipt['complete'] is False
    assert receipt['supervisor']['exit_code'] == -15
    assert receipt['supervisor']['watchdog_stop'] == 'fixed free-disk reserve crossed'
    assert len(rows) == expected_count
    assert tokens[0]['run_manifest_sha256'] == fingerprint(manifest)
    assert len(manifest['inputs']) == 6
    assert not (folder / 'validation-predictions.manifest.json').exists()
    assert not (folder / 'development-predictions.manifest.json').exists()
    if version == 3:
        assert rows[0]['termination'] == 'eos' and not rows[0]['validation_error']
        assert rows[0]['used_native_thinking'] is True
        assert rows[0]['generated_tokens'] == 1237
        assert [item['token'] for item in tokens[1:]] == rows[0]['output_token_ids'] + [2]
        reference = read(folder / 'completed-prefix-reference.json')
        for name, digest in reference['source_artifacts_sha256'].items():
            assert sha(ROOT / name) == digest
    else:
        assert len(tokens) == 1
    try:
        bundle_from_run(manifest, rows, ROOT,
                        load_theme_vocabulary(ROOT / '_scripts/themes.yaml'), completion=receipt)
    except ValueError as exc:
        rejected = str(exc)
    else:
        raise AssertionError('Incomplete resource probe must not be packaged')
    details = {
        'experiment_finished': True, 'resource_probe_gate_passed': False,
        'requested': 6, 'complete_valid_rows': expected_count,
        'native_reasoning_eos_completions': expected_count,
        'parent_exit_code': receipt['supervisor']['exit_code'],
        'watchdog_stop': receipt['supervisor']['watchdog_stop'],
        'elapsed_s': receipt['supervisor']['elapsed_s'],
        'free_disk_at_stop_bytes': receipt['supervisor']['free_disk_bytes'],
        'production_packaging_rejected': True, 'packaging_rejection': rejected,
        'validation133_run': False, 'old90_run': False,
        'quality_score_not_computed': True, 'candidate_installed': False,
        'new_independent_samples_selected': False, 'old_labels_changed': False,
        'model_weights_and_original_outputs_preserved': True,
        'decision': 'Preserve all failed outputs. No expansion. A separately frozen execution experiment may test uncached per-tensor reads and must prove every text tensor remains bitwise identical; file-cache overhead is only a hypothesis.',
    }
    if version == 4:
        details['failure_stage'] = 'After native model loading and prefix planning; no generation began.'
        details['single_cache_strategy_insufficient_in_this_run'] = True
    write_new_json(folder / 'archive-conclusion-v1.json', details)
    summary[f'v{version}'] = details

assert not (ROOT / '_scripts/semantic_candidates.json').exists()
paths = [Path(__file__), LAB / 'ministral_reasoning_v3.py', LAB / 'ministral_reasoning_v4.py',
         LAB / 'follow_ministral_experiment_v3.py', LAB / 'follow_ministral_experiment_v4.py']
for version in (3, 4):
    paths.extend(path for path in sorted((LAB / f'ministral-reasoning-v{version}').iterdir())
                 if path.is_file())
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
    'both_failed_runs_preserved': True, 'candidate_installed': False,
    'source_files_sha256': source_hashes, 'archived_files_sha256': archived_hashes,
    'copied_files_verified': len(archived_hashes), 'resource_results': summary,
})
for name, digest in archived_hashes.items():
    assert sha(ROOT / name) == digest
emit({'archived': str(DEST), 'verified_files': len(archived_hashes),
      'v3_valid_rows_of6': 1, 'v4_valid_rows_of6': 0, 'no_quality_score': True})
