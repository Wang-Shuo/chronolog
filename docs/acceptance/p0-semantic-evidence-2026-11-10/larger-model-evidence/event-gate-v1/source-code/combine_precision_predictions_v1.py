"""Materialize only the frozen equal-weight native-model candidate, development only."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import completion_receipt, output_batches, supervise
from _scripts.semantic_candidates import bundle_from_run, classification_contract
from _scripts.semantic_model import fingerprint, prediction_record, write_new_json

LAB = ROOT/'_pipeline/semantic-lab'
OUT = LAB/'precision-ensemble-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def component(stem):
    manifest_path = stem.with_suffix('.manifest.json')
    prediction_path = stem.with_suffix('.jsonl')
    completion_path = stem.with_suffix('.completion.json')
    supervisor_path = stem.with_suffix('.supervisor.json')
    manifest, receipt, supervisor = read(manifest_path), read(completion_path), read(supervisor_path)
    batches = output_batches(prediction_path)
    assert receipt['complete'] and receipt['valid_predictions'] == len(manifest['inputs'])
    assert supervisor['exit_code'] == 0 and not supervisor['watchdog_stop']
    bundle_from_run(manifest,batches,ROOT,load_theme_vocabulary(ROOT/'_scripts/themes.yaml'),
                    completion=receipt if manifest.get('completion_contract') else None)
    paths = [manifest_path,prediction_path,completion_path,supervisor_path]
    evidence = {'artifacts_sha256':{str(p.relative_to(ROOT)):sha(p) for p in paths},
                'model':manifest['model'],'model_files_sha256':manifest['model_files_sha256']}
    lookup = {row['predictions'][0]['card_id']:row for row in batches}
    assert len(lookup) == len(batches)
    return manifest, lookup, evidence


def work(split,target,freeze):
    choice = read(OUT/'validation-result.json')
    assert choice['complete'] and choice['predeclared_expansion_gate_passed']
    weight = choice['selected_original4_weight']
    assert weight == 0.5 and choice['selected_correct'] == 94
    if split == 'validation':
        left_stem, right_stem = LAB/'validation-v31-layerwise',LAB/'validation-v32-original4-layerwise'
        input_path = LAB/'generic-layerwise-full-v1/cards.json'
        release_path = LAB/'generic-layerwise-full-v1/releases.json'
        count = 133
    else:
        protocol = read(OUT/'development-protocol.json')
        for name,digest in protocol['artifacts_sha256'].items():
            assert sha(ROOT/name) == digest,name
        left_stem, right_stem = LAB/'development-v31-layerwise',OUT/'development-component4'
        input_path = ROOT/'docs/acceptance/p0-semantic-evidence-2026-11-10/confirmatory-sample.json'
        release_path = ROOT/'_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json'
        count = 90
    left, a, left_evidence = component(left_stem)
    right, b, right_evidence = component(right_stem)
    assert left['inputs'] == right['inputs'] and len(left['inputs']) == count
    assert left['policy'] == right['policy'] and left['label_mapping'] == right['label_mapping']
    assert left['classification_contract_sha256'] == right['classification_contract_sha256'] == classification_contract(ROOT)
    policy, names = left['policy'],list(left['label_mapping'])
    model = {'name':'Fixed equal-probability mixture of native Qwen3.5-27B original3 and original4',
             'revision':fingerprint({'models':[left['model'],right['model']],'original4_weight':weight}),
             'runtime':'Two verified complete native component runs; deterministic float64 probability combination; no editorial corrections',
             'decoding':{'thinking':False,'temperature':0,'decision':'argmax of equal-weight conditional-category probability mean','original4_weight':weight}}
    manifest = {'purpose':'development','split':split,'completion_contract':'source-bound-completion-v1',
                'classification_contract_sha256':classification_contract(ROOT),'policy':policy,
                'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':left['inputs'],
                'label_mapping':left['label_mapping'],'model':model,
                'model_files_sha256':{f'{prefix}/{name}':digest for prefix,info in
                    [('original3',left),('original4',right)] for name,digest in info['model_files_sha256'].items()},
                'input_file_sha256':sha(input_path),'release_file_sha256':sha(release_path),
                'components':[left_evidence,right_evidence],'composition_freeze':freeze,'dry_run':False,
                'scope':'Automated development candidate only. No new independent samples, review grants or installation.'}
    write_new_json(target.with_suffix('.manifest.json'),manifest)
    expected_validation = next(row['predictions'] for row in choice['results'] if row['original4_weight']==weight)
    with target.open('x') as output:
        for request in manifest['inputs']:
            cid = request['card_id']; x=a[cid]['conditional_category_probabilities']; y=b[cid]['conditional_category_probabilities']
            assert bool(x)==bool(y)
            if x:
                assert len(x)==len(y)==len(names)
                assert all(math.isfinite(p) and 0<=p<=1 for p in [*x,*y])
                probabilities = [(1-weight)*p+weight*q for p,q in zip(x,y)]
                assert abs(sum(probabilities)-1)<1e-10
                theme = names[max(range(len(names)),key=lambda i:probabilities[i])]
            else:
                assert request['preclassified']=='skip'
                theme, probabilities = 'skip',[]
            if split=='validation':
                assert theme==expected_validation[cid]
            record = prediction_record(request,{'theme':theme,'reason':'Frozen equal-weight native-model probability mixture; automated candidate only.'},policy,model)
            output.write(json.dumps({'ids':[request['id']],'predictions':[record],
                                     'conditional_category_probabilities':probabilities},ensure_ascii=False)+'\n')
    for evidence in [left_evidence,right_evidence]:
        for name,digest in evidence['artifacts_sha256'].items():
            assert sha(ROOT/name)==digest,'component artifact changed during composition'
    rows = output_batches(target)
    receipt = completion_receipt(manifest,rows,True,selected_original4_weight=weight)
    write_new_json(target.with_suffix('.worker-completion.json'),receipt)
    print(json.dumps({'completed':len(rows),'split':split,'original4_weight':weight}),flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split',choices=['validation','development'],required=True)
    parser.add_argument('--worker',action='store_true')
    args = parser.parse_args()
    freeze = read(OUT/'composition-freeze.json')
    for name,digest in freeze['artifacts_sha256'].items():
        assert sha(ROOT/name)==digest,name
    target = OUT/(args.split+'.jsonl')
    assert all(not path.exists() for path in [target,*[target.with_suffix(suffix) for suffix in
        ['.manifest.json','.completion.json','.worker-completion.json','.supervisor.json']]])
    if args.worker:
        return work(args.split,target,freeze)
    status = supervise([sys.executable,str(Path(__file__).resolve()),'--split',args.split,'--worker'],30,120)
    write_new_json(target.with_suffix('.supervisor.json'),status)
    receipt_path = target.with_suffix('.worker-completion.json')
    receipt = read(receipt_path) if receipt_path.exists() else {
        'complete':False,'valid_predictions':0,'stop':'composition worker exited without receipt'}
    if status['exit_code']!=0 or status['watchdog_stop']:
        receipt.update(complete=False,stop=status['watchdog_stop'] or 'composition worker returned failure')
    receipt['supervisor']=status
    write_new_json(target.with_suffix('.completion.json'),receipt)
    print(json.dumps({'complete':receipt['complete'],'valid_predictions':receipt['valid_predictions'],**status}),flush=True)
    return 0 if receipt['complete'] and status['exit_code']==0 and not status['watchdog_stop'] else 2


if __name__=='__main__':
    raise SystemExit(main())
