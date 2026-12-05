"""Test one predeclared non-event precedence rule on completed model evidence."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys

import fact_observation_v3 as facts
from combine_precision_predictions_v1 import component

ROOT=facts.ROOT;LAB=facts.LAB;OUT=LAB/'event-gate-v1';PLAN=OUT/'protocol.json'
sys.path.insert(0,str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_candidates import bundle_from_run,classification_contract
from _scripts.semantic_model import fingerprint,prediction_record,write_new_json
from _scripts.run_layerwise_classification import completion_receipt,output_batches,supervise


def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(v):print(json.dumps(v),flush=True)


def check():
    plan=read(PLAN)
    for name,digest in plan['artifacts_sha256'].items():assert sha(ROOT/name)==digest,name
    facts.check_plan()
    return plan


def prepare():
    OUT.mkdir(exist_ok=True)
    paths=[Path(__file__),LAB/'combine_precision_predictions_v1.py',LAB/'fact_observation_v3.py',
        facts.PLAN,LAB/'expanded-training-v1/manifest.json',ROOT/'_scripts/semantic_model.py',
        ROOT/'_scripts/semantic_candidates.py',ROOT/'_scripts/run_layerwise_classification.py']
    for split in ('validation','development'):
        for stem in (LAB/'observation-ensemble-v1'/split,facts.OUT/(split+'-observations')):
            paths.extend(stem.with_suffix(s) for s in ('.jsonl','.manifest.json','.completion.json','.supervisor.json'))
    write_new_json(PLAN,{'frozen_at':datetime.now(timezone.utc).isoformat(),
        'purpose':'One development-only event-boundary experiment; no new inference',
        'rule':'If the source-only fact-observation-v3 model says event=none, select skip; otherwise retain the frozen observation-ensemble-v1 primary theme. event=unclear does not force a category.',
        'method_limits':'Only valid EOS-complete source-bound observations are accepted. No invalid-output fallback, title-specific overrides, edited labels, or review grants.',
        'disclosure':'Motivated by instruction-fragment errors observed in the known old90 development set. This is development tuning, not blind evaluation.',
        'expansion_minimum_exclusive':96,
        'old90_gate':'Only a complete verified full133 result strictly above96 may extend to the known old90.',
        'original_labels_changed':False,'new_independent_samples_selected':False,'candidate_installed':False,
        'artifacts_sha256':{str(p.relative_to(ROOT)):sha(p) for p in paths}})
    emit({'frozen':True,'expansion_minimum_exclusive':96})


def work(split,target):
    plan=check();base,lookup,evidence=component(LAB/'observation-ensemble-v1'/split)
    requests=base['inputs'];assert len(requests)==(133 if split=='validation' else 90)
    observations,binding=facts.verified_observations(split,requests)
    policy=base['policy']+'\nEvent gate: a valid source-only auxiliary observation with event=none requires skip. Otherwise use the unmodified base classifier. No invalid observation may be repaired or replaced.\n'
    model={'name':'Source-only non-event gate on fixed observation/precision ensemble',
        'revision':fingerprint({'base_model':base['model'],'fact_method':sha(facts.PLAN),'rule':plan['rule']}),
        'runtime':'Verified complete stored predictions and observations; no new inference or reviewed overrides',
        'decision':plan['rule']}
    manifest={'purpose':'development','split':split,'completion_contract':'source-bound-completion-v1',
        'classification_contract_sha256':classification_contract(ROOT),'policy':policy,
        'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'model':model,
        'inputs':requests,'label_mapping':base['label_mapping'],'model_files_sha256':base['model_files_sha256'],
        'input_file_sha256':base['input_file_sha256'],'base_evidence':evidence,
        'auxiliary_observations':observations,'auxiliary_binding':binding,'protocol_sha256':sha(PLAN),
        'dry_run':False,'scope':'Automated development classifications only; no installation or review status'}
    write_new_json(target.with_suffix('.manifest.json'),manifest)
    changes=[]
    with target.open('x') as output:
        for request,observation in zip(requests,observations):
            cid=request['card_id'];base_theme=lookup[cid]['predictions'][0]['theme']
            theme='skip' if observation['event']=='none' else base_theme
            if theme!=base_theme:changes.append(cid)
            record=prediction_record(request,{'theme':theme,'reason':'Frozen source-only event boundary applied to complete classifier result; automatic candidate only.'},policy,model)
            output.write(json.dumps({'ids':[request['id']],'predictions':[record],
                'base_theme':base_theme,'event_gate_applied':observation['event']=='none'},ensure_ascii=False)+'\n')
    check()
    write_new_json(target.with_suffix('.worker-completion.json'),completion_receipt(manifest,output_batches(target),True,changed_card_ids=changes))
    return 0


def run(split,worker):
    check()
    if split=='development':
        r=read(OUT/'validation-result.json');assert r['complete'] and r['predeclared_expansion_gate_passed'] and r['protocol_sha256']==sha(PLAN)
    target=OUT/(split+'.jsonl')
    assert all(not target.with_suffix(s).exists() for s in ('.jsonl','.manifest.json','.completion.json','.worker-completion.json','.supervisor.json'))
    if worker:return work(split,target)
    status=supervise([sys.executable,str(Path(__file__)),'run','--split',split,'--worker'],30,120)
    write_new_json(target.with_suffix('.supervisor.json'),status)
    p=target.with_suffix('.worker-completion.json');receipt=read(p) if p.exists() else {'complete':False,'stop':'missing worker receipt'}
    if status['exit_code']!=0 or status['watchdog_stop']:receipt.update(complete=False,stop=status['watchdog_stop'] or 'worker failure')
    receipt['supervisor']=status;write_new_json(target.with_suffix('.completion.json'),receipt)
    emit({'complete':receipt['complete'],**status})
    return 0 if receipt['complete'] else 2


def score_validation():
    plan=check();target=OUT/'validation.jsonl';manifest=read(target.with_suffix('.manifest.json'))
    batches=output_batches(target);receipt=read(target.with_suffix('.completion.json'))
    bundle=bundle_from_run(manifest,batches,ROOT,load_theme_vocabulary(ROOT/'_scripts/themes.yaml'),completion=receipt)
    base=read(LAB/'expanded-training-v1/manifest.json');ids=set(base['validation_ids'])
    expected={r['card_id']:r for r in base['training_inputs'] if r['card_id'] in ids}
    assert len(expected)==len(manifest['inputs'])==133
    for request in manifest['inputs']:
        assert all(request[k]==expected[request['card_id']][k] for k in ('input','source_sha256','input_sha256'))
    predictions={p['card_id']:p['theme'] for p in bundle['predictions']}
    cases=[{'card_id':cid,'expected':r['theme'],'prediction':predictions[cid],'correct':r['theme']==predictions[cid]} for cid,r in expected.items()]
    correct=sum(r['correct'] for r in cases)
    write_new_json(OUT/'validation-result.json',{'complete':True,'purpose':'Grouped development only; not independent acceptance',
        'sample_size':133,'valid_predictions':133,'correct':correct,'agreement':correct/133,
        'predeclared_expansion_gate_passed':correct>96,'expansion_minimum_exclusive':96,
        'changed_card_ids':receipt['changed_card_ids'],'cases':cases,'protocol_sha256':sha(PLAN),
        'old_labels_changed':False,'new_independent_samples_selected':False,'candidate_installed':False})
    emit({'correct':correct,'total':133,'changed':len(receipt['changed_card_ids']),'expansion_gate_passed':correct>96})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['prepare','run','score-validation']);p.add_argument('--split',choices=['validation','development']);p.add_argument('--worker',action='store_true')
    a=p.parse_args()
    if a.action=='prepare':prepare()
    elif a.action=='score-validation':score_validation()
    else:raise SystemExit(run(a.split,a.worker))
