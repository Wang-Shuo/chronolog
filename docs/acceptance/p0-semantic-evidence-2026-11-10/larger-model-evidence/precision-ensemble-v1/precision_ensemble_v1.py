"""Compare five predeclared global mixtures of existing native model outputs."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT/'_pipeline/semantic-lab'
OUT = LAB/'precision-ensemble-v1'
protocol = json.loads((OUT/'protocol.json').read_text())
for name, digest in protocol['artifacts_sha256'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
manifests = [json.loads((LAB/name).read_text()) for name in
             ['validation-v31-layerwise.manifest.json','validation-v32-original4-layerwise.manifest.json']]
assert manifests[0]['inputs'] == manifests[1]['inputs']
assert manifests[0]['policy'] == manifests[1]['policy']
assert manifests[0]['label_mapping'] == manifests[1]['label_mapping']
names = list(manifests[0]['label_mapping'])
base = json.loads((LAB/'expanded-training-v1/manifest.json').read_text())
validation = set(base['validation_ids'])
expected = {r['card_id']:r['theme'] for r in base['training_inputs'] if r['card_id'] in validation}
assert len(expected) == 133
outputs = []
for name in ['validation-v31-layerwise.jsonl','validation-v32-original4-layerwise.jsonl']:
    rows = [json.loads(line) for line in (LAB/name).read_text().splitlines()]
    lookup = {}
    for row in rows:
        assert len(row['predictions']) == 1
        prediction = row['predictions'][0]
        cid = prediction['card_id']; assert cid not in lookup
        probabilities = row['conditional_category_probabilities']
        if probabilities:
            assert len(probabilities) == len(names)
            assert all(math.isfinite(p) and 0 <= p <= 1 for p in probabilities)
            assert abs(sum(probabilities)-1) < 1e-10
            assert names[max(range(len(names)),key=lambda i:probabilities[i])] == prediction['theme']
        else:
            assert prediction['theme'] == 'skip'
        lookup[cid] = probabilities
    assert set(lookup) == set(expected)
    outputs.append(lookup)
results = []
for weight in protocol['original4_weights']:
    selected = {}
    for cid in expected:
        left, right = outputs[0][cid], outputs[1][cid]
        assert bool(left) == bool(right)
        if not left:
            theme = 'skip'
        else:
            mixture = [(1-weight)*a+weight*b for a,b in zip(left,right)]
            theme = names[max(range(len(names)),key=lambda i:mixture[i])]
        selected[cid] = theme
    results.append({'original4_weight':weight,'correct':sum(selected[cid] == label for cid,label in expected.items()),
                    'predictions':selected})
assert results[0]['correct'] == 92 and results[-1]['correct'] == 91
best = min(results,key=lambda row:(-row['correct'],row['original4_weight']))
result = {'complete':True,'purpose':'Five fixed global precision mixtures on existing grouped-development data; not independent acceptance',
          'validation_total':133,'results':results,'selected_original4_weight':best['original4_weight'],
          'selected_correct':best['correct'],'predeclared_expansion_gate_passed':best['correct']>92,
          'original_labels_changed':False,'new_independent_samples_selected':False,'candidate_installed':False,
          'protocol_sha256':hashlib.sha256((OUT/'protocol.json').read_bytes()).hexdigest()}
with (OUT/'validation-result.json').open('x') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({**{k:v for k,v in result.items() if k!='results'},
                  'results':[{k:v for k,v in row.items() if k!='predictions'} for row in results]}))
