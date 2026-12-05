"""Save a clearly incomplete model-download/preflight checkpoint and its evidence."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil

from ministral_reasoning_v1 import ROOT, LAB, OUT, DISCOVERY, read, sha
from _scripts.semantic_model import write_new_json

DEST = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence/ministral-preflight-v1'
assert not DEST.exists()
assert not (DISCOVERY / 'download-completion.json').exists()
assert not (OUT / 'probe-predictions.manifest.json').exists()
assert not (OUT / 'pipeline-completion.json').exists()
assert read(OUT / 'pipeline-plan.json')['candidate_installed'] is False
assert not (ROOT / '_scripts/semantic_candidates.json').exists()

checkpoint = {
    'recorded_at': datetime.now(timezone.utc).isoformat(),
    'scope': 'Preflight and live download checkpoint; not model inference or quality acceptance',
    'download_complete': False, 'inference_started': False,
    'public_model': 'mlx-community/Ministral-3-14B-Reasoning-2512-4bit',
    'revision': '5f29dd2a57643b321229b4471029b678d4eab00f',
    'existing_download_exec_session': 8264,
    'gated_followup_exec_session': 98847,
    'download_not_restarted': True,
    'all131072_native_token_ids_verified': True,
    'full_old_inputs_roundtrip_without_truncation': True,
    'parser_rejects_unfinished_or_extra_output': True,
    'resources': {'max_gpu_peak_gib': 10, 'minimum_free_disk_gib': 5,
                  'max_output_tokens': 3072, 'per_record_seconds': 300},
    'next_steps': ['Trust only final successful parent download receipt, then rehash all files',
                   'Freeze the method and run the same six resource samples',
                   'Only after EOS, completion and production replay gates: original133',
                   'Only after more than96/133 and valid replay: old90',
                   'Do not select independent180 or install a candidate automatically'],
    'latest_best_development': {'correct': 74, 'total': 90},
    'latest_best_grouped_development': {'correct': 96, 'total': 133},
    'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
    'product_integrity': read(OUT / 'product-integrity-before-probe.json'),
    'old_labels_changed': False, 'new_independent_samples_selected': False,
    'candidate_installed': False, 'archive_content_uploaded': False,
    'all_existing_models_and_failures_preserved': True,
    'preflight_versions': 'v1/v2/v3 tokenizer checks preceded any inference. Saved matching source snapshots preserve the earlier versions; v3 is the final runner. Prompt token hashes are identical across versions.',
}
write_new_json(OUT / 'preflight-checkpoint.json', checkpoint)
DEST.mkdir()
paths = [
    Path(__file__), LAB / 'ministral_reasoning_v1.py',
    LAB / 'follow_ministral_experiment_v1.py', LAB / 'verify_ministral_tokenizer_v1.py',
    LAB / 'download_ministral_v1.py', LAB / 'discover_local_alternatives_v3.py',
    *sorted(OUT.glob('*.json')), *sorted(OUT.glob('source-at-*.py')),
    DISCOVERY / 'discovery.json', DISCOVERY / 'download-plan.json',
    DISCOVERY / 'gpt-oss-3bit-index.json', DISCOVERY / 'gpt-oss-3bit-index-analysis.json',
    *sorted(DISCOVERY.glob('*/metadata.json')), *sorted(DISCOVERY.glob('*/config.json')),
    *sorted(DISCOVERY.glob('tokenizer-inspection*.log')),
]
sources, copies = {}, {}
for path in paths:
    relative = path.relative_to(LAB)
    destination = DEST / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    digest = sha(path)
    assert sha(destination) == digest
    sources[str(path.relative_to(ROOT))] = digest
    copies[str(destination.relative_to(ROOT))] = digest
# Active logs are point-in-time snapshots; do not pretend their live paths stay fixed.
snapshots = {}
for path in [DISCOVERY / 'download-worker.log', DISCOVERY / 'download-supervisor.log',
             OUT / 'pipeline.log', OUT / 'pipeline-events.jsonl']:
    destination = DEST / 'live-log-snapshots' / (path.parent.name + '-' + path.name)
    destination.parent.mkdir(exist_ok=True)
    data = path.read_bytes()
    with destination.open('xb') as handle:
        handle.write(data)
    snapshots[str(destination.relative_to(ROOT))] = {
        'live_source': str(path.relative_to(ROOT)), 'snapshot_sha256': sha(destination),
        'snapshot_bytes': len(data),
    }
write_new_json(DEST / 'evidence-manifest.json', {
    'checkpoint_only': True, 'download_complete': False, 'inference_started': False,
    'source_files_sha256': sources, 'archived_files_sha256': copies,
    'live_log_snapshots': snapshots, 'copied_files_verified': len(copies),
    'candidate_installed': False,
})
for path, digest in copies.items():
    assert sha(ROOT / path) == digest
print(json.dumps({'checkpoint_archived': str(DEST), 'verified_static_files': len(copies),
                  'live_log_snapshots': len(snapshots), 'inference_started': False}))
