"""Preserve loader failures and the separate successful mixed-mapping verification."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

from ministral_reasoning_v5 import ROOT, LAB, read, sha, emit
from _scripts.semantic_model import write_new_json

DEST = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/ministral-weight-storage-v1'
assert not DEST.exists()
folders = ['ministral-uncached-verification-v1', 'ministral-uncached-verification-v2',
           'ministral-mmap-preflight-v1', 'ministral-mapped-verification-v1',
           'ministral-mapped-verification-v2']
receipts = {name: read(LAB / name / 'completion.json') for name in folders}
assert receipts[folders[0]]['complete'] is False
assert receipts[folders[0]]['supervisor']['exit_code'] == 1
assert 'No Metal device available' in (LAB / folders[0] / 'run.log').read_text()
assert receipts[folders[1]]['complete'] is False
assert receipts[folders[1]]['supervisor']['watchdog_stop'] == 'fixed free-disk reserve crossed'
assert receipts[folders[2]]['complete'] is True
assert receipts[folders[2]]['gpu_arithmetic_matches_cpu'] is True
assert receipts[folders[3]]['complete'] is False
assert receipts[folders[3]]['supervisor']['watchdog_stop'] is None
assert 'AssertionError: language_model.model.layers.39.mlp.up_proj.weight' in (LAB / folders[3] / 'run.log').read_text()
ready = receipts[folders[4]]
assert ready['complete'] is True and ready['supervisor']['exit_code'] == 0
assert ready['supervisor']['watchdog_stop'] is None
assert ready['all927_stored_text_tensors_and_native_parameters_byte_identical'] is True
assert ready['all_native_parameter_pointers_match_verified_storage'] is True
assert ready['alignment_copy_tensor_count'] == 109 and ready['mapped_tensor_count'] == 818
assert ready['alignment_copy_bytes'] == 2742026240
assert ready['tensor_byte_verification_sha256'] == sha(LAB / folders[4] / 'tensor-byte-verification.json')
assert ready['verification_protocol_sha256'] == sha(LAB / folders[4] / 'protocol.json')
reasons = [
    'Sandbox had no Metal access; stopped before any checkpoint read. Original failure preserved.',
    'Uncached per-tensor copies reached at least832 tensors, then crossed the unchanged5GiB reserve after26.864 seconds. File-cache controls alone did not suffice.',
    'Synthetic4MiB mapping verified zero-copy pointers, sliced and BF16 views, GPU arithmetic and unchanged disk bytes. No model inference.',
    'Strict all-tensor zero-copy rejected the first unaligned U32 weight in shard2. The shard data starts at46534 bytes, which is2 mod4. No resource stop or quality result.',
    '818 aligned tensors mapped without copies; exactly109 misaligned U32 tensors explicitly copied (2742026240 bytes). All927 native parameters preserve original raw bytes and verified pointers; native40-layer strict model load succeeds. Sustained inference remains unproven by this load-only verification.',
]
for folder, reason in zip(folders, reasons):
    write_new_json(LAB / folder / 'archive-conclusion-v1.json', {
        'attempt_finished': True, 'verification_complete': receipts[folder]['complete'],
        'finding': reason, 'classification_inference_performed': False,
        'quality_score_not_computed': True, 'candidate_installed': False,
        'new_independent_samples_selected': False, 'original_checkpoint_and_failures_preserved': True,
        'completion_sha256': sha(LAB / folder / 'completion.json'),
    })
paths = [Path(__file__), *[LAB / name for name in (
    'ministral_uncached_loader_v1.py', 'ministral_mmap_loader_v1.py', 'ministral_mmap_loader_v2.py',
    'verify_ministral_uncached_v1.py', 'verify_ministral_uncached_v2.py',
    'verify_mlx_mmap_capability_v1.py', 'verify_ministral_mapped_v1.py', 'verify_ministral_mapped_v2.py')]]
for folder in folders:
    paths.extend(path for path in sorted((LAB / folder).iterdir()) if path.is_file())
DEST.mkdir()
sources, copies = {}, {}
for path in paths:
    destination = DEST / path.relative_to(LAB)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    digest = sha(path)
    assert sha(destination) == digest
    sources[str(path.relative_to(ROOT))] = digest
    copies[str(destination.relative_to(ROOT))] = digest
write_new_json(DEST / 'evidence-manifest.json', {
    'recorded_at': datetime.now(timezone.utc).isoformat(),
    'source_files_sha256': sources, 'archived_files_sha256': copies,
    'copied_files_verified': len(copies),
    'all_failed_attempts_preserved': True, 'native_mixed_mapped_load_verified': True,
    'sustained_inference_or_quality_not_claimed': True, 'candidate_installed': False,
})
for name, digest in copies.items():
    assert sha(ROOT / name) == digest
emit({'archived': str(DEST), 'verified_files': len(copies), 'model_load_only': True})
