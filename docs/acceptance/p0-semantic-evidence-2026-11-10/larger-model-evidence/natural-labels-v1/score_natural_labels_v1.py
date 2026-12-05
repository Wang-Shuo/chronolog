"""Score the one frozen natural-code variant against unchanged development labels."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import prediction_matches, write_new_json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--predictions', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
lab = ROOT/'_pipeline/semantic-lab'
protocol_path = lab/'natural-labels-v1/protocol.json'
protocol = json.loads(protocol_path.read_text())
for name, expected in protocol['artifacts_sha256'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
source = lab/'expanded-training-v1/manifest.json'
base = json.loads(source.read_text())
ids = set(base['validation_ids'])
expected = {r['card_id']: r for r in base['training_inputs'] if r['card_id'] in ids}
assert len(expected) == 133
manifest_path = args.predictions.with_suffix('.manifest.json')
manifest = json.loads(manifest_path.read_text())
assert manifest['purpose'] == 'development' and not manifest['dry_run']
requests = {r['card_id']:r for r in manifest['inputs']}
assert len(requests) == len(manifest['inputs']) == 133 and set(requests) == ids
for cid, request in requests.items():
    assert all(request[k] == expected[cid][k] for k in ('input', 'input_sha256', 'source_sha256'))
rows = [json.loads(line) for line in args.predictions.read_text().splitlines() if line.strip()]
completion_path = args.predictions.with_suffix('.completion.json')
completion = json.loads(completion_path.read_text())
themes = load_theme_vocabulary(ROOT/'_scripts/themes.yaml')
predictions = {}
for batch in rows:
    for p in batch.get('predictions', []):
        cid = p['card_id']
        assert cid in requests and cid not in predictions
        if prediction_matches(p, requests[cid], manifest['policy'], themes) and p['model'] == manifest['model']:
            predictions[cid] = p['theme']
application_ready, rejection = False, None
try:
    bundle_from_run(manifest, rows, ROOT, themes, completion=completion)
    application_ready = True
except ValueError as exc:
    rejection = str(exc)
cases = [{'card_id':cid, 'expected':row['theme'], 'prediction':predictions.get(cid),
          'correct':predictions.get(cid) == row['theme']} for cid,row in expected.items()]
correct = sum(row['correct'] for row in cases)
complete = len(predictions) == 133 and application_ready
result = {'purpose':'Grouped development tuning after observing baseline errors; not independent acceptance',
          'sample_size':133, 'valid_predictions':len(predictions), 'correct':correct,
          'complete':complete, 'agreement_over_full_validation':correct/133,
          'valid_final_completion_receipt':application_ready, 'application_rejection':rejection,
          'expansion_minimum_exclusive':protocol['expansion_minimum_exclusive'], 'predeclared_expansion_gate_passed':complete and correct > protocol['expansion_minimum_exclusive'],
          'original_labels_changed':False, 'new_independent_samples_selected':False, 'cases':cases,
          'artifacts_sha256':{str(p.resolve().relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in [Path(__file__),source,protocol_path,manifest_path,args.predictions,completion_path]}}
write_new_json(args.output,result)
print(json.dumps({k:v for k,v in result.items() if k not in ('cases','artifacts_sha256')}))
