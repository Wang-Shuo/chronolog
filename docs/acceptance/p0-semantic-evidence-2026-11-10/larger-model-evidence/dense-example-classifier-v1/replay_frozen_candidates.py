"""Replay frozen development predictions through the production application helper.

No archive installation or writes. All selected original cards must be covered;
editorial reviews are explicitly empty so no answer can override a prediction.
This checks application fidelity, not agreement with semantic evaluation labels.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_candidates import bundle_from_run,load_candidate_bundle,apply_candidates
from _scripts.semantic_model import prepare_request,write_new_json
from _scripts.semantic_review import source_fingerprint

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--predictions',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
bundle_path=args.output.with_suffix('.bundle.json')
assert not args.output.exists() and not bundle_path.exists()
manifest_path=args.predictions.with_suffix('.manifest.json')
manifest=json.loads(manifest_path.read_text())
assert manifest['purpose']=='development'
completion=json.loads(args.predictions.with_suffix('.completion.json').read_text())
assert completion['complete'] and completion['valid_predictions']==len(manifest['inputs'])
batches=[json.loads(line) for line in args.predictions.read_text().splitlines() if line.strip()]
themes=load_theme_vocabulary(ROOT/'_scripts/themes.yaml')
bundle=bundle_from_run(manifest,batches,ROOT,themes,
                       completion=completion if manifest.get('completion_contract') else None)
write_new_json(bundle_path,bundle)
loaded=load_candidate_bundle(ROOT,themes,bundle_path)
cards_path=ROOT/'_pipeline/p0-20261110/before-cards.json'
releases_path=ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json'
all_cards={r['card_id']:r for r in json.loads(cards_path.read_text())}
all_releases={r['release_id']:r for r in json.loads(releases_path.read_text())['releases']}
cards=[];releases={}
for request in manifest['inputs']:
    card=all_cards[request['card_id']];release=all_releases[card['source_release']]
    prepared=prepare_request(card,release)
    assert all(prepared[k]==request[k] for k in ('input','source_sha256','input_sha256','preclassified'))
    cards.append(card);releases[release['release_id']]=release
expected={p['card_id']:p['theme'] for p in loaded['predictions']}
applied,changes,report=apply_candidates(cards,list(releases.values()),themes,{},loaded)
actual={c['card_id']:c['theme'] for c in applied}
for card in cards:
    cid=card['card_id']
    assert actual.get(cid,'skip')==expected[cid]
for card in applied:
    assert source_fingerprint(card)==source_fingerprint(all_cards[card['card_id']])
    assert 'theme_review' not in card
assert report['applied']==len(cards)
assert all(report[k]==0 for k in ('reviewed_overrides','uncovered_ordinary_cards','unused_predictions'))
result={'purpose':'Development application fidelity only; not independent semantic quality acceptance',
        'mode':'production shared application helper; no full-vault transaction or publication',
        'selected_inputs':len(cards),'exact_output_replay':True,'source_fingerprints_preserved':True,
        'editorial_reviews_supplied':0,'production_bundle_installed':(ROOT/'_scripts/semantic_candidates.json').exists(),
        'application_report':report,'bundle_sha256':loaded['_bundle_sha256'],
        'artifacts_sha256':{str(p.resolve().relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in (cards_path,releases_path,manifest_path,args.predictions,Path(__file__))}}
assert not result['production_bundle_installed']
write_new_json(args.output,result)
print(json.dumps({k:v for k,v in result.items() if k not in ('artifacts_sha256','application_report')}))
