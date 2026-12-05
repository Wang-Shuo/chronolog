"""A fixed global mixture of two already-complete development classifiers."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

from combine_precision_predictions_v1 import component

ROOT=Path(__file__).resolve().parents[2]
LAB=ROOT/'_pipeline/semantic-lab'
OUT=LAB/'dense-example-ensemble-v1'
SELECTION=OUT/'selection-plan.json'
PLAN=OUT/'protocol.json'
sys.path.insert(0,str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import completion_receipt,output_batches,supervise
from _scripts.semantic_candidates import bundle_from_run,classification_contract
from _scripts.semantic_model import fingerprint,prediction_record,write_new_json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def emit(value):
    print(json.dumps(value),flush=True)


def stems(split):
    right=LAB/'dense-example-classifier-v1'/(split+'-predictions')
    if split=='development' and not right.with_suffix('.completion.json').exists():
        right=OUT/'component-development'/'development-predictions'
    return [LAB/'observation-ensemble-v1'/split,right]


def check():
    plan=read(PLAN)
    for name,digest in plan['artifacts_sha256'].items():assert sha(ROOT/name)==digest,name
    return plan


def prepare():
    selection=read(SELECTION)
    for name,digest in selection['artifacts_sha256'].items():assert sha(ROOT/name)==digest,name
    verification=read(LAB/'dense-example-classifier-v1/validation-verification.json')
    assert verification['passed'] is True
    assert verification['protocol_sha256']==sha(LAB/'dense-example-classifier-v1/protocol.json')
    paths=[Path(__file__),SELECTION,LAB/'combine_precision_predictions_v1.py',
        LAB/'expanded-training-v1/manifest.json',ROOT/'_scripts/semantic_candidates.py',
        ROOT/'_scripts/semantic_model.py',ROOT/'_scripts/run_layerwise_classification.py',
        LAB/'dense-example-classifier-v1/validation-verification.json']
    paths.extend(ROOT/name for name in selection['artifacts_sha256'])
    for stem in stems('validation'):
        paths.extend(stem.with_suffix(suffix) for suffix in ('.jsonl','.manifest.json','.completion.json','.supervisor.json'))
    write_new_json(PLAN,{'frozen_at':datetime.now(timezone.utc).isoformat(),
        'purpose':'Execute the predeclared global family mixture; development only',
        'selection_plan_sha256':sha(SELECTION),'dense_example_weights':selection['new_model_weight_grid'],
        'components':'Fixed observation-ensemble-v1 and complete dense-example-classifier-v1',
        'method':selection['method'],'selection':selection['selection'],
        'old90_gate':selection['old90_gate'],'expansion_minimum_exclusive':96,
        'disclosure':selection['disclosure'],
        'old_labels_changed':False,'new_independent_samples_selected':False,'candidate_installed':False,
        'artifacts_sha256':{str(path.relative_to(ROOT)):sha(path) for path in paths}})
    emit({'protocol_frozen':True,'weights':selection['new_model_weight_grid'],'expansion_minimum_exclusive':96})


def load_components(split):
    pair=[component(stem) for stem in stems(split)]
    left,right=[p[0] for p in pair]
    assert left['inputs']==right['inputs']
    assert left['label_mapping']==right['label_mapping']
    assert left['classification_contract_sha256']==right['classification_contract_sha256']==classification_contract(ROOT)
    names=list(left['label_mapping'])
    for manifest,lookup,_ in pair:
        assert len(lookup)==len(manifest['inputs'])
        for request in manifest['inputs']:
            row=lookup[request['card_id']];p=row['conditional_category_probabilities']
            if request['preclassified']:
                assert not p and row['predictions'][0]['theme']=='skip'
            else:
                assert len(p)==len(names) and all(math.isfinite(x) and 0<=x<=1 for x in p)
                assert abs(sum(p)-1)<1e-10
                assert names[max(range(len(names)),key=lambda i:p[i])]==row['predictions'][0]['theme']
    return pair,names


def combine(pair,names,weight):
    result={}
    for request in pair[0][0]['inputs']:
        cid=request['card_id'];x=pair[0][1][cid]['conditional_category_probabilities'];y=pair[1][1][cid]['conditional_category_probabilities']
        assert bool(x)==bool(y)
        probabilities=[(1-weight)*a+weight*b for a,b in zip(x,y)]
        theme=names[max(range(len(names)),key=lambda i:probabilities[i])] if probabilities else 'skip'
        result[cid]={'theme':theme,'probabilities':probabilities}
    return result


def select():
    plan=check();pair,names=load_components('validation')
    base=read(LAB/'expanded-training-v1/manifest.json');ids=set(base['validation_ids'])
    expected={r['card_id']:r for r in base['training_inputs'] if r['card_id'] in ids}
    assert len(expected)==133 and {r['card_id'] for r in pair[0][0]['inputs']}==ids
    for r in pair[0][0]['inputs']:
        assert all(r[k]==expected[r['card_id']][k] for k in ('input','input_sha256','source_sha256'))
    results=[]
    for weight in plan['dense_example_weights']:
        predictions=combine(pair,names,weight)
        results.append({'dense_example_weight':weight,
            'correct':sum(predictions[cid]['theme']==r['theme'] for cid,r in expected.items()),
            'predictions':{cid:r['theme'] for cid,r in predictions.items()}})
    assert results[0]['correct']==96
    best=min(results,key=lambda r:(-r['correct'],r['dense_example_weight']))
    result={'complete':True,'purpose':'Grouped development comparison; never independent acceptance',
        'sample_size':133,'selected_weight':best['dense_example_weight'],'selected_correct':best['correct'],
        'predeclared_expansion_gate_passed':best['correct']>96 and 0<best['dense_example_weight']<=1,
        'expansion_minimum_exclusive':96,'results':results,'protocol_sha256':sha(PLAN),
        'old_labels_changed':False,'new_independent_samples_selected':False,'candidate_installed':False}
    write_new_json(OUT/'validation-result.json',result)
    emit({**{k:v for k,v in result.items() if k!='results'},
        'results':[{k:v for k,v in r.items() if k!='predictions'} for r in results]})


def work(split,target):
    plan=check();choice=read(OUT/'validation-result.json')
    assert choice['protocol_sha256']==sha(PLAN) and choice['predeclared_expansion_gate_passed']
    weight=choice['selected_weight'];pair,names=load_components(split)
    assert len(pair[0][0]['inputs'])==(133 if split=='validation' else 90)
    policies=[p[0]['policy'] for p in pair]
    policy='Apply the two frozen component policies to the complete original input, then take the maximum of their fixed global conditional-category probability mixture.\n'
    policy+=json.dumps({'component_policies':policies,'dense_example_weight':weight},ensure_ascii=False)
    identity={'name':'Fixed mixture of original observation ensemble and dense semantic-example classifier',
        'revision':fingerprint({'models':[p[0]['model'] for p in pair],'policies':policies,'weight':weight}),
        'runtime':'Complete frozen component runs; deterministic float64 probability mixture; no review overrides',
        'decoding':{'dense_example_weight':weight,'decision':'maximum mixed conditional-category probability'}}
    input_path=(LAB/'generic-layerwise-full-v1/cards.json' if split=='validation' else
                ROOT/'docs/acceptance/p0-semantic-evidence-2026-11-10/confirmatory-sample.json')
    manifest={'purpose':'development','split':split,'completion_contract':'source-bound-completion-v1',
        'classification_contract_sha256':classification_contract(ROOT),'policy':policy,
        'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':pair[0][0]['inputs'],
        'label_mapping':pair[0][0]['label_mapping'],'model':identity,
        'model_files_sha256':{f'{prefix}/{name}':digest for prefix,item in zip(('baseline','dense_example'),pair)
                             for name,digest in item[0]['model_files_sha256'].items()},
        'input_file_sha256':sha(input_path),'components':[p[2] for p in pair],
        'component_policy_sha256':[p[0]['policy_sha256'] for p in pair],
        'protocol_sha256':sha(PLAN),'selection_sha256':sha(OUT/'validation-result.json'),'dry_run':False,
        'scope':'Automatic development candidate only; no independent samples, review grants or installation'}
    write_new_json(target.with_suffix('.manifest.json'),manifest)
    predictions=combine(pair,names,weight)
    if split=='validation':
        expected=next(r['predictions'] for r in choice['results'] if r['dense_example_weight']==weight)
        assert {cid:r['theme'] for cid,r in predictions.items()}==expected
    with target.open('x') as output:
        for request in manifest['inputs']:
            result=predictions[request['card_id']]
            prediction=prediction_record(request,{'theme':result['theme'],'reason':'Frozen global mixture of complete classifiers; automatic candidate only.'},policy,identity)
            output.write(json.dumps({'ids':[request['id']],'predictions':[prediction],
                'conditional_category_probabilities':result['probabilities']},ensure_ascii=False)+'\n')
    check()
    write_new_json(target.with_suffix('.worker-completion.json'),completion_receipt(manifest,output_batches(target),True))
    return 0


def materialize(split,worker):
    check();target=OUT/(split+'.jsonl')
    assert all(not target.with_suffix(s).exists() for s in ('.jsonl','.manifest.json','.completion.json','.worker-completion.json','.supervisor.json'))
    if worker:return work(split,target)
    status=supervise([sys.executable,str(Path(__file__)),'materialize','--split',split,'--worker'],30,120)
    write_new_json(target.with_suffix('.supervisor.json'),status)
    receipt_path=target.with_suffix('.worker-completion.json')
    receipt=read(receipt_path) if receipt_path.exists() else {'complete':False,'stop':'worker exited without receipt'}
    if status['exit_code']!=0 or status['watchdog_stop']:receipt.update(complete=False,stop=status['watchdog_stop'] or 'worker failure')
    receipt['supervisor']=status;write_new_json(target.with_suffix('.completion.json'),receipt)
    emit({'complete':receipt['complete'],**status})
    return 0 if receipt['complete'] else 2


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','select','materialize'])
    parser.add_argument('--split',choices=['validation','development'])
    parser.add_argument('--worker',action='store_true')
    args=parser.parse_args()
    if args.action=='prepare':prepare()
    elif args.action=='select':select()
    else:raise SystemExit(materialize(args.split,args.worker))
