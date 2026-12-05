"""Score an experiment against the unchanged grouped development labels."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import prediction_matches, write_new_json
from _scripts.semantic_candidates import bundle_from_run

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--predictions', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
lab = ROOT / '_pipeline/semantic-lab'
source = lab / 'expanded-training-v1/manifest.json'
base = json.loads(source.read_text())
manifest_path = args.predictions.with_suffix('.manifest.json')
manifest = json.loads(manifest_path.read_text())
assert manifest['training_manifest_sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
themes = {t['slug']: t for t in read_yaml(ROOT / '_scripts/themes.yaml')['themes']}
all_rows = base['training_inputs']
ids = set(base['validation_ids'])
rows = [r for r in all_rows if r['card_id'] in ids]
assert len(rows) == len(ids) == 133
by_id = {r['card_id']: r for r in rows}
requests = {r['card_id']: r for r in manifest['inputs']}
assert len(requests) == len(manifest['inputs']) and set(requests) <= ids
for key, r in requests.items():
    assert all(r[k] == by_id[key][k] for k in ['source_sha256', 'input_sha256', 'input'])
predictions = {}; seen = set(); batches = []
for line in args.predictions.read_text().splitlines():
    batch = json.loads(line)
    batches.append(batch)
    for p in batch.get('predictions', []):
        cid = p['card_id']; assert cid in requests and cid not in seen; seen.add(cid)
        if prediction_matches(p, requests[cid], manifest['policy'], themes) and p['model'] == manifest['model']:
            predictions[cid] = p['theme']
scores = np.load(lab / 'classifier-features-v3/features.npz')['logits']
names = list(base['label_mapping'])
pre = set(json.loads((lab / 'final-mlp-lora-v1/training-manifest.json').read_text())['preclassified_skip_ids'])
baseline = {r['card_id']: 'skip' if r['card_id'] in pre else names[int(scores[i].argmax())]
            for i, r in enumerate(all_rows) if r['card_id'] in ids}
cases = [{'card_id': r['card_id'], 'expected': r['theme'], 'prediction': predictions.get(r['card_id']),
          'requested': r['card_id'] in requests, 'correct': predictions.get(r['card_id']) == r['theme'],
          'baseline': baseline[r['card_id']]} for r in rows]
correct = sum(r['correct'] for r in cases)
baseline_requested = sum(r['expected'] == r['baseline'] for r in cases if r['requested'])
pilot = manifest['split'] == 'validation-pilot'
completion_path = args.predictions.with_suffix('.completion.json')
completion = json.loads(completion_path.read_text())
receipt_valid, rejection = False, None
try:
    bundle_from_run(manifest,batches,ROOT,themes,completion=completion)
    receipt_valid = True
except ValueError as exc:
    rejection = str(exc)
gate = (receipt_valid and len(predictions) == len(requests) and
        (len(requests) == 20 and correct >= 16 and correct > baseline_requested if pilot
         else len(requests) == 133 and correct > 92))
result = {'purpose': 'grouped development validation; never independent acceptance', 'sample_size': 133,
          'requested': len(requests), 'valid_predictions': len(predictions), 'correct': correct,
          'complete': receipt_valid and len(predictions) == 133, 'agreement_over_full_validation': correct / 133,
          'valid_final_completion_receipt':receipt_valid,'application_rejection':rejection,
          'baseline_requested_correct': baseline_requested, 'predeclared_expansion_gate_passed': gate,
          'original_labels_changed': False, 'original3_validation_correct': 92, 'expansion_minimum_exclusive': 92, 'cases': cases,
          'artifact_sha256': {str(p.resolve().relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in [source, manifest_path, args.predictions, completion_path, Path(__file__)]}}
write_new_json(args.output, result)
print(json.dumps({k: v for k, v in result.items() if k not in {'cases', 'artifact_sha256'}}))
