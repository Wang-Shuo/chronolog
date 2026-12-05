"""Gated old90 extension of the unchanged, frozen fact-observation-v3 functions.

This orchestrator cannot prepare or run before the full133 quality gate passes.
Both inference functions are imported unchanged from the frozen v3 runner.
"""
import argparse
import copy
import json
from pathlib import Path
import sys

import fact_observation_v3 as f

PROTOCOL=f.OUT/'development-protocol.json'


def check():
    f.check_plan()
    protocol=f.read(PROTOCOL)
    for name,digest in protocol['artifacts_sha256'].items():
        if f.sha(f.ROOT/name)!=digest:
            raise ValueError('development extension artifact changed: '+name)
    result=f.read(f.OUT/'validation-result.json')
    verification=f.read(f.OUT/'validation-verification.json')
    if not (result['complete'] and result['predeclared_expansion_gate_passed']
            and result['correct']>94 and verification['passed']
            and result['protocol_sha256']==verification['protocol_sha256']==f.sha(f.PLAN)):
        raise ValueError('original full133 expansion gate did not pass')
    return protocol


def prepare():
    f.check_plan()
    result=f.read(f.OUT/'validation-result.json')
    verification=f.read(f.OUT/'validation-verification.json')
    if not (result['complete'] and result['predeclared_expansion_gate_passed']
            and result['correct']>94 and verification['passed']
            and result['protocol_sha256']==verification['protocol_sha256']==f.sha(f.PLAN)):
        raise ValueError('original full133 expansion gate did not pass')
    if PROTOCOL.exists():
        raise ValueError('refusing to overwrite an extension')
    source=f.LAB/'development-v31-layerwise.manifest.json'
    requests=f.read(source)['inputs']
    assert len(requests)==90 and len({r['card_id'] for r in requests})==90
    assert all(set(r)=={'id','card_id','input','input_sha256','source_sha256','preclassified'} for r in requests)
    assert all(r['input_sha256']==f.fingerprint(r['input']) for r in requests)
    inputs=f.OUT/'development-inputs.json';f.write_new_json(inputs,requests)
    paths=[Path(__file__),source,inputs,f.PLAN,f.LAB/'fact_observation_v3.py',
           f.OUT/'validation-result.json',f.OUT/'validation-verification.json',
           f.OUT/'validation-observations.manifest.json',f.OUT/'validation-predictions.manifest.json']
    protocol={'purpose':'Gated old90 development check; not independent quality acceptance',
        'base_protocol_sha256':f.sha(f.PLAN),'method_changed':False,
        'inference':'Import the exact extract_worker/classify_worker functions from frozen fact_observation_v3.py; only input set and orchestration change.',
        'quality_gate':'Original133 complete, verified, and strictly more than94 exact agreements before this extension can be prepared.',
        'inputs':str(inputs.relative_to(f.ROOT)),
        'runtime':'Same stage resources as validation; same total deadline, EOS requirements, models, policies and class tokens.',
        'expected_count':90,'old_labels_changed':False,'new_independent_samples_selected':False,
        'candidate_installed':False,
        'artifacts_sha256':{str(p.relative_to(f.ROOT)):f.sha(p) for p in paths}}
    f.write_new_json(PROTOCOL,protocol)
    f.emit({'prepared':True,'inputs':90,'method_changed':False,'development_protocol_sha256':f.sha(PROTOCOL)})


def worker(path):
    protocol=check();manifest=f.read(path)
    assert manifest['extension_protocol_sha256']==f.sha(PROTOCOL)
    assert manifest['protocol_sha256']==f.sha(f.PLAN)
    assert manifest['inputs']==f.read(f.ROOT/protocol['inputs'])
    assert manifest['stage'] in ('extract','classify') and manifest['split']=='development'
    template=f.read(f.OUT/('validation-observations.manifest.json' if manifest['stage']=='extract' else 'validation-predictions.manifest.json'))
    for key in ('model','resources','policy','policy_sha256','classification_contract_sha256','dry_run'):
        assert manifest[key]==template[key]
    if manifest['stage']=='classify':
        assert manifest['label_mapping']==template['label_mapping']
        assert manifest['model_files_sha256']==template['model_files_sha256']
        assert manifest['completion_contract']==template['completion_contract']
    target=Path(manifest['output_path']);assert not target.exists()
    stop=None;metrics={}
    try:
        metrics=(f.extract_worker if manifest['stage']=='extract' else f.classify_worker)(manifest)
    except Exception as exc:
        stop=type(exc).__name__+': '+str(exc);f.emit({'stage':'stopped','stop':stop})
    rows=f.output_batches(target)
    if manifest['stage']=='extract':
        count=sum(row.get('valid') is True for row in rows)
        complete=count==len(manifest['inputs']) and not stop
        receipt={'version':1,'complete':complete,'requested':len(manifest['inputs']),
            'valid_observations':count,'stop':stop or (None if complete else 'invalid or missing observations'),
            'manifest_sha256':f.fingerprint(manifest),'observations_sha256':f.fingerprint(rows),**metrics}
    else:
        complete=sum(len(r.get('predictions',[])) for r in rows)==len(manifest['inputs']) and not stop
        receipt=f.completion_receipt(manifest,rows,complete,stop,**metrics)
    f.write_new_json(target.with_suffix('.worker-completion.json'),receipt)
    f.emit(receipt)
    return 0 if complete else 2


def run(stage):
    protocol=check()
    requests=f.read(f.ROOT/protocol['inputs'])
    suffix='observations' if stage=='extract' else 'predictions'
    target=f.OUT/('development-'+suffix+'.jsonl')
    for ext in ('.jsonl','.manifest.json','.completion.json','.worker-completion.json','.supervisor.json'):
        if target.with_suffix(ext).exists():raise ValueError('refusing to overwrite a prior run')
    manifest=copy.deepcopy(f.read(f.OUT/('validation-'+suffix+'.manifest.json')))
    manifest.update(split='development',inputs=requests,output_path=str(target),extension_protocol_sha256=f.sha(PROTOCOL))
    if stage=='classify':
        observations,binding=f.verified_observations('development',requests)
        manifest.update(auxiliary_observations=observations,auxiliary_binding=binding)
    path=target.with_suffix('.manifest.json');f.write_new_json(path,manifest)
    resources=manifest['resources']
    status=f.supervise([sys.executable,str(Path(__file__)),'worker','--manifest',str(path)],
        resources['heartbeat_seconds'],resources['validation_total_seconds'])
    f.write_new_json(target.with_suffix('.supervisor.json'),status)
    worker_path=target.with_suffix('.worker-completion.json')
    receipt=f.read(worker_path) if worker_path.exists() else {'complete':False,'stop':'worker exited without completion'}
    if status['exit_code']!=0 or status['watchdog_stop']:
        receipt.update(complete=False,stop=status['watchdog_stop'] or receipt.get('stop') or 'unsuccessful worker exit')
    receipt['supervisor']=status;f.write_new_json(target.with_suffix('.completion.json'),receipt)
    f.emit({'complete':receipt['complete'],**status})
    return 0 if receipt['complete'] and status['exit_code']==0 and not status['watchdog_stop'] else 2


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','extract','classify','worker'])
    parser.add_argument('--manifest',type=Path)
    args=parser.parse_args()
    if args.action=='prepare':prepare();return 0
    if args.action=='worker':return worker(args.manifest)
    return run(args.action)


if __name__=='__main__':
    raise SystemExit(main())
