"""Verify both frozen stages and a completed, review-free production replay."""
import argparse
import copy
import json
from pathlib import Path
import sys

from fact_observation_v2 import ROOT, OUT, PLAN, check_plan, read, sha, verified_observations
sys.path.insert(0,str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--split',choices=['probe','validation'],required=True)
args=parser.parse_args()
plan=check_plan();split=args.split
requests=read(ROOT/plan['inputs'][split])
values,binding=verified_observations(split,requests)
path=OUT/(split+'-predictions.jsonl')
manifest=read(path.with_suffix('.manifest.json'))
receipt=read(path.with_suffix('.completion.json'))
rows=[json.loads(line) for line in path.read_text().splitlines() if line.strip()]
assert manifest['inputs']==requests
assert manifest['policy']==plan['classification_policy']
assert manifest['label_mapping']==plan['label_mapping']
assert manifest['protocol_sha256']==sha(PLAN)
assert manifest['auxiliary_observations']==values and manifest['auxiliary_binding']==binding
themes=load_theme_vocabulary(ROOT/'_scripts/themes.yaml')
bundle=bundle_from_run(manifest,rows,ROOT,themes,completion=receipt)
assert len(bundle['predictions'])==len(requests)
for request,value in zip(requests,values):
    assert value['support']==request['input']['evidence'][value['support_index']]
app=read(OUT/(split+'-application.json'))
assert app['selected_inputs']==len(requests) and app['exact_output_replay']
assert app['source_fingerprints_preserved'] and app['editorial_reviews_supplied']==0
assert not app['production_bundle_installed']
negative_checks={}
for name in ('missing_receipt','worker_failure','modified_prediction','modified_manifest'):
    altered_rows=copy.deepcopy(rows);altered_manifest=copy.deepcopy(manifest);altered_receipt=copy.deepcopy(receipt)
    if name=='missing_receipt':altered_receipt=None
    if name=='worker_failure':altered_receipt['supervisor']['exit_code']=2
    if name=='modified_prediction':altered_rows[0]['predictions'][0]['rationale']='changed after completion'
    if name=='modified_manifest':altered_manifest['auxiliary_observations'][0]['action']='changed after completion'
    try:bundle_from_run(altered_manifest,altered_rows,ROOT,themes,completion=altered_receipt)
    except ValueError:negative_checks[name]=True
    else:negative_checks[name]=False
assert all(negative_checks.values())
result={'passed':True,'purpose':'Execution, source binding, and application fidelity; no semantic accuracy claim',
        'inputs':len(requests),'original_input_contract_unchanged':True,'all_original_evidence_preserved':True,
        'all_observations_eos_valid':True,'all_attached_support_exact':True,
        'auxiliary_model_and_policy_bound':True,'two_successful_supervised_stages':True,
        'production_application_replay_passed':True,'editorial_reviews_supplied':0,
        'invalid_final_results_rejected':negative_checks,'protocol_sha256':sha(PLAN),
        'extraction':read(OUT/(split+'-observations.completion.json')),
        'classification':{'supervisor':receipt['supervisor'],'peak_gpu_gib':receipt['peak_gpu_gib']},
        'new_independent_samples_selected':False,'candidate_installed':False,
        'artifacts_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),PLAN,
            path,path.with_suffix('.manifest.json'),path.with_suffix('.completion.json'),
            OUT/(split+'-application.json'),OUT/(split+'-application.bundle.json')]}}
write_new_json(OUT/(split+'-verification.json'),result)
print(json.dumps({k:v for k,v in result.items() if k not in ('artifacts_sha256','extraction')},ensure_ascii=False))
