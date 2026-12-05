"""Score old90 with the shared production scorer and unchanged original labels."""
import argparse
import json
from pathlib import Path
import sys

import development_fact_observation_v3 as d
import fact_observation_v3 as f
sys.path.insert(0,str(f.ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.score_semantic_classification import score
from _scripts.semantic_candidates import bundle_from_run

SCORING=f.OUT/'development-scoring-protocol.json'
EVIDENCE=f.ROOT/'docs/acceptance/p0-semantic-evidence-2026-11-10'
SAMPLE=EVIDENCE/'confirmatory-sample.json'
LABELS=EVIDENCE/'confirmatory-labels.json'


def prepare():
    d.check()
    original=f.read(f.LAB/'development-v31-layerwise.manifest.json')
    assert original['input_file_sha256']==f.sha(SAMPLE)
    paths=[Path(__file__),SAMPLE,LABELS,d.PROTOCOL,f.PLAN,
           f.ROOT/'_scripts/score_semantic_classification.py',f.ROOT/'_scripts/semantic_candidates.py']
    f.write_new_json(SCORING,{'purpose':'Freeze the original old90 labels and shared scoring code before second-stage inference',
        'sample_size':90,'threshold':0.9,'base_protocol_sha256':f.sha(f.PLAN),
        'development_protocol_sha256':f.sha(d.PROTOCOL),'labels_changed':False,
        'new_independent_sample_selected':False,
        'artifacts_sha256':{str(p.relative_to(f.ROOT)):f.sha(p) for p in paths}})
    f.emit({'scoring_frozen':True,'old_sample_unchanged':True,'labels_read_for_inference':False})


def verify_and_score():
    extension=d.check();protocol=f.read(SCORING)
    for name,digest in protocol['artifacts_sha256'].items():assert f.sha(f.ROOT/name)==digest,name
    path=f.OUT/'development-predictions.jsonl'
    manifest=f.read(path.with_suffix('.manifest.json'));receipt=f.read(path.with_suffix('.completion.json'))
    requests=f.read(f.ROOT/extension['inputs'])
    assert manifest['inputs']==requests and len(requests)==90
    observations,binding=f.verified_observations('development',requests)
    assert manifest['auxiliary_observations']==observations and manifest['auxiliary_binding']==binding
    validation=f.read(f.OUT/'validation-predictions.manifest.json')
    assert all(manifest[k]==validation[k] for k in ('model','policy','label_mapping','model_files_sha256','resources'))
    batches=f.output_batches(path);themes=load_theme_vocabulary(f.ROOT/'_scripts/themes.yaml')
    bundle=bundle_from_run(manifest,batches,f.ROOT,themes,completion=receipt)
    assert len(bundle['predictions'])==90
    application=f.read(f.OUT/'development-application.json')
    assert application['selected_inputs']==90 and application['exact_output_replay']
    assert application['source_fingerprints_preserved'] and application['editorial_reviews_supplied']==0
    assert not application['production_bundle_installed']
    result=score(f.read(SAMPLE),f.read(LABELS),manifest,batches,themes,completion=receipt)
    result.update(base_protocol_sha256=f.sha(f.PLAN),development_protocol_sha256=f.sha(d.PROTOCOL),
        scoring_protocol_sha256=f.sha(SCORING),old_labels_changed=False,
        new_independent_samples_selected=False,candidate_installed=False,
        improved_over_old_best=result['complete'] and result['correct']>73)
    paths=[path,path.with_suffix('.manifest.json'),path.with_suffix('.completion.json'),
           f.OUT/'development-application.json',f.OUT/'development-application.bundle.json',SCORING]
    result['artifacts_sha256']={str(p.relative_to(f.ROOT)):f.sha(p) for p in paths}
    f.write_new_json(f.OUT/'development-result.json',result)
    f.write_new_json(f.OUT/'development-verification.json',{
        'passed':True,'inputs':90,'same_frozen_models_policy_and_method_as_validation':True,
        'all_source_evidence_exact':all(o['source_evidence']==r['input']['evidence'] for r,o in zip(requests,observations)),
        'valid_final_receipts_for_both_stages':True,'production_packaging_and_replay_passed':True,
        'editorial_reviews_supplied':0,'original_labels_unchanged':True,
        'extraction':f.read(f.OUT/'development-observations.completion.json'),
        'classification':{'supervisor':receipt['supervisor'],'peak_gpu_gib':receipt['peak_gpu_gib']},
        'protocol_sha256':f.sha(f.PLAN),'extension_protocol_sha256':f.sha(d.PROTOCOL),
        'new_independent_samples_selected':False,'candidate_installed':False})
    f.emit({k:v for k,v in result.items() if k not in ('cases','scope','artifacts_sha256')})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    prepare() if args.prepare else verify_and_score()
