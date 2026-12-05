"""Freeze representative training data and a release-group validation split."""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from _scripts.semantic_model import write_new_json

lab=ROOT/'_pipeline/semantic-lab';expansion=lab/'training-expansion-v1'
out=lab/'expanded-training-v1';assert not out.exists();out.mkdir()
base=json.loads((lab/'classifier-features-v1/manifest.json').read_text())
labels=json.loads((expansion/'labels.json').read_text())
packets=json.loads((expansion/'review-packets.json').read_text())
assert labels['review_packets_sha256']==hashlib.sha256((expansion/'review-packets.json').read_bytes()).hexdigest()
by_id={r['card_id']:r for r in labels['labels']}
training=list(base['training_inputs'])
for row in packets:
    request=row['request'];label=by_id[row['card_id']]
    assert request['source_sha256']==label['source_sha256']
    training.append({**request,'theme':label['theme'],'reason':label['reason'],'group':row['source_release'],'kind':'representative-training'})
assert len({r['card_id'] for r in training})==len(training)
def quote_key(row):
    return re.sub(r'\s+',' ',' '.join(row['input']['evidence']).strip()).casefold()
dev_quotes={quote_key(r) for r in base['inputs']}
groups=defaultdict(list)
for row in training:
    groups[quote_key(row)].append(row)
kept=[];removed=[]
for key,rows in groups.items():
    if key in dev_quotes:
        removed.extend({'card_id':r['card_id'],'reason':'same normalized complete quotation as an old development input'} for r in rows)
    elif len({r['theme'] for r in rows})>1:
        removed.extend({'card_id':r['card_id'],'reason':'same complete quotation has conflicting training labels; excluded before fitting'} for r in rows)
    else:
        kept.append(rows[0])
        removed.extend({'card_id':r['card_id'],'reason':'duplicate complete training quotation'} for r in rows[1:])
validation=[r['card_id'] for r in kept if r['kind']!='synthetic' and int(hashlib.sha256(('classifier-probe-v1|'+r['group']).encode()).hexdigest(),16)%5==0]
train=[r['card_id'] for r in kept if r['card_id'] not in set(validation)]
assert not ({r['group'] for r in kept if r['card_id'] in set(train)}&{r['group'] for r in kept if r['card_id'] in set(validation)})
manifest={**base,'purpose':'development-only expanded training; final holdout is not selected','training_inputs':kept,
          'training_ids':train,'validation_ids':validation,'removed_training_rows':removed,
          'expansion_labels_sha256':hashlib.sha256((expansion/'labels.json').read_bytes()).hexdigest(),
          'expansion_protocol_sha256':hashlib.sha256((expansion/'protocol.json').read_bytes()).hexdigest(),
          'split_rule':'SHA256(classifier-probe-v1|source_release) modulo 5 == 0 for archive validation; synthetic data train only; identical quotes deduplicated and old-development duplicates/conflicts removed before fitting.',
          'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
write_new_json(out/'manifest.json',manifest)
print(json.dumps({'raw_training':len(training),'retained_training':len(kept),'train':len(train),'validation':len(validation),'removed':removed,'class_counts':dict(Counter(r['theme'] for r in kept))}))
