"""Verify the reusable entry against the prior full133 development run."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT/'_pipeline/semantic-lab'
OUT = LAB/'generic-layerwise-full-v1'


def read(path):
    return json.loads(path.read_text())


def batches(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


manifest = read(OUT/'predictions.manifest.json')
prior = read(LAB/'validation-v31-layerwise.manifest.json')
receipt = read(OUT/'predictions.completion.json')
assert receipt['complete'] and receipt['valid_predictions'] == receipt['requested'] == 133
assert receipt['supervisor']['exit_code'] == 0 and receipt['supervisor']['watchdog_stop'] is None
assert manifest['policy'] == prior['policy'] and manifest['label_mapping'] == prior['label_mapping']
assert manifest['inputs'] == prior['inputs']
assert len(receipt['batch_metrics']) == 3
assert [m['inputs'] for m in receipt['batch_metrics']] == [63,64,5]
old = batches(LAB/'validation-v31-layerwise.jsonl')
new = batches(OUT/'predictions.jsonl')
assert len(old) == len(new) == 133
for a, b in zip(old, new):
    assert a['ids'] == b['ids']
    assert a['conditional_category_probabilities'] == b['conditional_category_probabilities']
    assert len(a['predictions']) == len(b['predictions']) == 1
    for field in ('card_id', 'theme', 'source_sha256', 'input_sha256', 'policy_sha256'):
        assert a['predictions'][0][field] == b['predictions'][0][field], field
packaged = read(OUT/'packaged.bundle.json')
replayed = read(OUT/'application.bundle.json')
assert packaged['run_completion_sha256'] == replayed['run_completion_sha256']
assert packaged['predictions'] == replayed['predictions']
application = read(OUT/'application.json')
assert application['exact_output_replay'] and application['source_fingerprints_preserved']
assert application['editorial_reviews_supplied'] == 0
assert not application['production_bundle_installed']
paths = [Path(__file__), LAB/'replay_frozen_candidates.py',
         LAB/'validation-v31-layerwise.manifest.json',
         LAB/'validation-v31-layerwise.jsonl']
paths += [p for p in OUT.iterdir() if p.is_file()]
paths += [ROOT/p for p in manifest['code_sha256']]
result = {'complete': True, 'purpose': 'Execution and application fidelity, not semantic quality acceptance',
          'inputs': 133, 'same_complete_frozen_inputs': True, 'same_policy_and_mapping': True,
          'all_31_probabilities_exact': True, 'all_themes_equal': True,
          'successful_supervisor_observed': True, 'production_packaging_passed': True,
          'production_application_replay_passed': True, 'editorial_reviews_supplied': 0,
          'source_fingerprints_preserved': True, 'new_independent_sample_selected': False,
          'candidate_installed': False, 'peak_gpu_gib': max(m['peak_gpu_gib'] for m in receipt['batch_metrics']),
          'execution_groups':len(receipt['batch_metrics']), 'worker_elapsed_s': receipt['supervisor']['elapsed_s'],
          'artifacts_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in paths}}
with (OUT/'verification.json').open('x') as output:
    output.write(json.dumps(result, indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k != 'artifacts_sha256'}))
