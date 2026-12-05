"""Freeze the four-bit resource/quality gates after full checkpoint verification."""
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT/'_pipeline/semantic-lab'
OUT = LAB/'original4-layerwise-v1'


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


descriptor_path = LAB/'model-discovery-v2/model-descriptor.json'
descriptor = json.loads(descriptor_path.read_text())
assert descriptor['complete'] and not descriptor['extra_quantization']
assert descriptor['source_model'] == 'mlx-community/Qwen3.5-27B-4bit'
assert descriptor['source_revision'] == '45797d2985a12c55e6473686e9ea91b95e959553'
completion_path = LAB/'model-discovery-v2/download-completion.json'
assert descriptor['download_completion_sha256'] == sha(completion_path)
proof_path = LAB/'layerwise-v3/equivalence.json'
proof = json.loads(proof_path.read_text())
assert proof['complete'] and proof['all_scores_exact'] and proof['all_selected_labels_equal']
protocol = {
    'version': 1, 'frozen_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'purpose': 'Original community four-bit model development; no independent sample selection',
    'method': 'Load one decoder layer at a time, preserving stored tensors and complete evidence; native arithmetic and separate cloned standard caches for every input. Ignore only native text-loader-excluded visual tensors.',
    'training_manifest_sha256': sha(LAB/'expanded-training-v1/manifest.json'),
    'derivation_sha256': sha(descriptor_path),
    'runtime': {'chunk_tokens': 32, 'max_chunk_seconds': 45, 'max_layer_seconds': 60,
                'max_gpu_peak_bytes': 3*1024**3, 'heartbeat_seconds': 90,
                'probe_total_seconds': 660, 'full_total_seconds': 3600},
    'probe': 'Exactly the six existing v30/v31 resource inputs. No quality labels used for resource admission. Require complete final receipt with successful observed supervisor exit.',
    'expansion': 'Only complete six-input resource pass permits full133. Only complete, application-valid full133 with strictly more than92 unchanged-label matches permits old90.',
    'output_timing': 'Predictions are written after layer evaluation; the parent writes the final source-bound receipt after actual worker exit. Report batch/per-layer duration, not amortized single-input latency.',
    'time_limit_checks': 'Chunk bounds are checked at chunk return; per-layer elapsed limits are verified before any predictions are saved; an independent parent bounds heartbeat and total time.',
    'comparison_limit': 'Three-bit and four-bit models come from different community conversions. Differences cannot be attributed solely to bit precision.',
    'original_labels_changed': False, 'new_holdout_selected': False,
    'external_inference': False, 'candidate_installed': False,
}
OUT.mkdir(exist_ok=True)
protocol_path = OUT/'protocol.json'
assert not protocol_path.exists() and not (OUT/'inference-freeze.json').exists()
with protocol_path.open('x') as output:
    output.write(json.dumps(protocol, indent=2)+'\n')
freeze = {'runner_sha256': sha(LAB/'original4_layerwise_classifier.py'),
          'engine_sha256': sha(LAB/'layerwise_model_v3.py'),
          'protocol_sha256': sha(protocol_path), 'equivalence_sha256': sha(proof_path),
          'completion_helper_sha256': sha(ROOT/'_scripts/run_layerwise_classification.py'),
          'scorer_sha256': sha(LAB/'score_original4_validation.py'),
          'preparation_sha256': sha(Path(__file__))}
with (OUT/'inference-freeze.json').open('x') as output:
    output.write(json.dumps(freeze, indent=2)+'\n')
print(json.dumps({'frozen': True, 'probe_inputs': 6, 'full_validation': 133,
                  'expansion_minimum_exclusive': 92, 'new_independent_samples_selected': False}))
