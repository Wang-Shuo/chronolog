"""Bounded native-BF16 MLP2/attention3 inference with exact vocabulary remapping.

Every prefill chunk reports progress. A parent watchdog also bounds native calls.
Full evidence, original labels, and the 31-symbol policy are preserved.
"""
import argparse
import copy
import hashlib
import json
import os
import selectors
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.semantic_candidates import classification_contract
from _scripts.semantic_model import prediction_record, write_new_json

LAB = ROOT / '_pipeline/semantic-lab'
RUNTIME_PROTOCOL = LAB/'mlp2-compact-v1/protocol.json'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def emit(value):
    print(json.dumps(value), flush=True)


def supervise(args, limits):
    cmd = [sys.executable, str(Path(__file__).resolve()), '--worker', '--split', args.split,
           '--output', str(args.output)]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    select = selectors.DefaultSelector(); select.register(process.stdout, selectors.EVENT_READ)
    began = last = time.monotonic(); reason = None
    total_limit = limits['probe_total_timeout_seconds'] if args.split == 'runtime-probe' else 3*3600
    while process.poll() is None:
        for key, _ in select.select(timeout=1):
            chunk = os.read(key.fileobj.fileno(), 65536)
            if chunk:
                sys.stdout.buffer.write(chunk); sys.stdout.buffer.flush(); last = time.monotonic()
        if time.monotonic()-last > limits['supervisor_heartbeat_timeout_seconds']:
            reason = 'no progress heartbeat within fixed timeout'
        if time.monotonic()-began > total_limit:
            reason = 'fixed total runtime limit exceeded'
        if reason:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill(); process.wait()
            break
    remaining = process.stdout.read()
    if remaining:
        sys.stdout.buffer.write(remaining); sys.stdout.buffer.flush()
    select.close()
    record = {'exit_code': process.returncode, 'watchdog_stop': reason,
              'elapsed_s': round(time.monotonic()-began, 3)}
    write_new_json(args.output.with_suffix('.supervisor.json'), record)
    if not args.output.with_suffix('.completion.json').exists():
        rows = args.output.read_text().splitlines() if args.output.exists() else []
        write_new_json(args.output.with_suffix('.completion.json'), {
            'complete': False, 'runtime_probe_passed': False, 'valid_predictions': len(rows),
            'stop': reason or 'worker exited without completion record', 'supervisor': record})
    emit(record)
    return process.returncode or (2 if reason else 0)


def work(args, plan):
    limits = plan['runtime_probe']
    base_path = LAB/'expanded-training-v1/manifest.json'; base = json.loads(base_path.read_text())
    model_path = LAB/'models/qwen3.5-27b-mlp2-other3-v2'
    derivation_path = model_path/'derivation.json'; derivation = json.loads(derivation_path.read_text())
    assert derivation['complete'] and derivation['converted_matrices'] == 192
    assert not derivation['packaging_correction']['weight_bytes_changed']
    assert derivation['tensor_bytes'] <= plan['maximum_tensor_bytes']
    assert sha(derivation_path) == plan['derivation_sha256']
    if args.split == 'validation':
        probe = json.loads((LAB/'validation-v30-mlp2-compact-runtime-probe.completion.json').read_text())
        assert probe['runtime_probe_passed'], 'Resource probe must pass before expansion.'
    if args.split == 'development':
        gate = json.loads((LAB/'validation-v30-mlp2-compact-result.json').read_text())
        assert gate['complete'] and gate['predeclared_expansion_gate_passed']
    pre_path = LAB/'final-mlp-lora-v1/training-manifest.json'
    pre_ids = set(json.loads(pre_path.read_text())['preclassified_skip_ids'])
    if args.split == 'development':
        rows = base['inputs']
    else:
        valid_ids = set(base['validation_ids'])
        rows = [r for r in base['training_inputs'] if r['card_id'] in valid_ids]
        rows.sort(key=lambda r: hashlib.sha256(('larger-model-runtime-v1|'+r['card_id']).encode()).hexdigest())
        if args.split == 'runtime-probe':
            first = rows[:3]
            selected = {r['card_id'] for r in first}
            stress = sorted([r for r in rows if r['card_id'] not in selected],
                            key=lambda r: (-len(json.dumps(r['input'],ensure_ascii=False)),r['card_id']))[:3]
            rows = first + stress
    requests = [{'id': i, **{k:r[k] for k in ('card_id','source_sha256','input_sha256','input')},
                 'preclassified': 'skip' if r['card_id'] in pre_ids else None} for i,r in enumerate(rows)]
    policy=base['policy']; names=list(base['label_mapping'])
    identity={'name':'Qwen3.5-27B existing MLP2/attention3 with runtime exact-row compaction', 'revision':sha(derivation_path),
              'runtime':'mlx-lm 0.32.2; mlx 0.32.4; existing MLP2 and other3 matrices with exact vocabulary row selection; explicit original-to-compact token mapping; native BF16 arithmetic and standard KV, FP32 recurrent state; one losslessly restored prefix cache per input; zero-copy read-only page touches',
              'decoding':{'thinking':False,'temperature':0,'decision':'maximum logit among 31 allowed single-token labels'}}
    manifest={'purpose':'development','split':args.split,'policy':policy,
              'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':requests,
              'model':identity,'label_mapping':base['label_mapping'],
              'model_files_sha256':derivation['files_sha256'],
              'classification_contract_sha256':classification_contract(ROOT),
              'training_manifest_sha256':sha(base_path),'preclassification_manifest_sha256':sha(pre_path),
              'derivation_sha256':sha(derivation_path),'protocol':plan,
              'runner_sha256':sha(Path(__file__)),'dry_run':False,
              'input_file_sha256':base['input_file_sha256'],'release_file_sha256':base['release_file_sha256']}
    write_new_json(args.output.with_suffix('.manifest.json'),manifest)
    emit({'stage':'verifying_model_files','split':args.split,'requested':len(requests)})
    for filename, expected in derivation['files_sha256'].items():
        assert sha(model_path/filename)==expected,filename
    import mlx.core as mx
    import numpy as np
    from mlx.utils import tree_flatten
    from mlx_lm import load
    def cache_fingerprint(caches):
        result=[]
        for name,value in tree_flatten([c.state for c in caches]):
            if isinstance(value,mx.array):
                mx.eval(value);raw=value.view(mx.uint16) if value.dtype==mx.bfloat16 else value
                a=np.ascontiguousarray(np.array(raw,copy=False))
                result.append([name,'array',str(value.dtype),list(a.shape),hashlib.sha256(memoryview(a).cast('B')).hexdigest()])
            else:
                result.append([name,'scalar',value])
        return hashlib.sha256(json.dumps([[type(c).__name__ for c in caches],result],sort_keys=True).encode()).hexdigest()
    from mlx_lm.models.cache import make_prompt_cache, save_prompt_cache, load_prompt_cache
    device=mx.device_info()
    limit=min(limits['max_gpu_peak_bytes'],device['max_recommended_working_set_size'])
    mx.set_memory_limit(limit); mx.set_cache_limit(128*1024**2)
    completed=0; seconds=0.; prefix_seconds=None; stop=None; max_chunk=0.
    cache_sha=None;cache_verified=False;cache_unchanged=False;expected_cache_state=None
    try:
        began=time.monotonic()
        model,tok=load(str(model_path),tokenizer_config={'local_files_only':True})
        mx.eval(model.parameters()); mx.clear_cache()
        emit({'stage':'loaded','elapsed_s':round(time.monotonic()-began,3),
              'active_gib':mx.get_active_memory()/1024**3,'memory_limit_bytes':limit})
        if mx.get_peak_memory()>limit:
            raise RuntimeError('model load exceeds fixed memory limit')
        remap_path=LAB/'models/qwen3.5-27b-original3-compact-v1/token-remap.json'
        assert sha(remap_path)==plan['token_remap_sha256']
        remap=json.loads(remap_path.read_text())
        lookup={old:new for new,old in enumerate(remap['original_token_ids'])}
        assert remap['policy_sha256']==hashlib.sha256(policy.encode()).hexdigest()
        assert all(remap['input_sha256'].get(r['card_id'])==r['input_sha256'] for r in requests)
        def template(data):
            original=tok.apply_chat_template([{'role':'system','content':policy},
                        {'role':'user','content':json.dumps(data,ensure_ascii=False)}],
                        tokenize=True,return_dict=False,add_generation_prompt=True,enable_thinking=False)
            return [lookup[token] for token in original]
        prompts=[template(r['input']) for r in requests]
        sentinel=template({'sentinel':'CHRONOLOG_POLICY_BOUNDARY'}); prefix=[]
        for i,token in enumerate(sentinel):
            if not all(i<len(p) and p[i]==token for p in prompts):
                break
            prefix.append(token)
        tokens=[tok.encode(base['label_mapping'][name],add_special_tokens=False) for name in names]
        assert all(len(t)==1 for t in tokens) and len({t[0] for t in tokens})==len(names)
        assert remap['original_label_token_ids']==[t[0] for t in tokens]
        label_ids=mx.array([t[0] for t in tokens])
        proof=json.loads((LAB/'original3-compact-v1/equivalence.json').read_text())
        assert proof['complete'] and proof['row_values_byte_identical'] and proof['lossless_mixed_cache_roundtrip']
        assert proof['derivation_sha256']==sha(LAB/'models/qwen3.5-27b-original3-compact-v1/derivation.json')
        numeric=json.loads((LAB/'mixed-quantization-v1/selected-head-probe.json').read_text())
        assert numeric['label_token_ids']==[t[0] for t in tokens]
        assert all(c['exact'] for c in numeric['cases'] if c['batch']==1)
        embedding=model.language_model.model.embed_tokens
        assert embedding.bits==3 and embedding.group_size==64
        retained=mx.array(remap['original_token_ids'])
        before_embedding=mx.get_active_memory()
        expected_embedding=embedding(retained[None])
        mx.eval(expected_embedding)
        embedding.weight=embedding.weight[retained]
        embedding.scales=embedding.scales[retained]
        embedding.biases=embedding.biases[retained]
        mx.eval(embedding.parameters())
        compact_embedding=embedding(mx.arange(len(remap['original_token_ids']))[None])
        assert bool(mx.all(expected_embedding==compact_embedding).item()),'embedding row mapping changed values'
        del expected_embedding,compact_embedding,retained
        mx.clear_cache()
        emit({'stage':'selected-input-embedding','rows':len(remap['original_token_ids']),
              'active_before_gib':before_embedding/1024**3,'active_after_gib':mx.get_active_memory()/1024**3,
              'dequantized_rows_exactly_equal':True})
        head=model.language_model.lm_head
        assert head.bits==3 and head.group_size==64
        active_before=mx.get_active_memory()
        probe_hidden=mx.sin(mx.arange(5120,dtype=mx.float32)).astype(mx.bfloat16)[None]
        expected_head=head(probe_hidden)[0,label_ids]
        mx.eval(expected_head)
        head.weight=head.weight[label_ids]
        head.scales=head.scales[label_ids]
        head.biases=head.biases[label_ids]
        mx.eval(head.parameters());mx.clear_cache()
        assert head.weight.shape[0]==31
        assert bool(mx.all(head(probe_hidden)[0]==expected_head).item()),'native BF16 selected head changed scores'
        del probe_hidden,expected_head
        emit({'stage':'selected-output-head','rows':31,'active_before_gib':active_before/1024**3,
              'active_after_gib':mx.get_active_memory()/1024**3})
        resident_views=[]
        for _,parameter in tree_flatten(model.parameters()):
            raw=parameter.view(mx.uint16) if parameter.dtype==mx.bfloat16 else parameter
            view=np.array(raw,copy=False)
            assert view.flags.c_contiguous
            assert np.shares_memory(view,np.array(raw,copy=False))
            resident_views.append(view.reshape(-1))
        def touch_weights():
            return sum(float(view[::max(1,16384//view.itemsize)].sum(dtype=np.float64)) for view in resident_views)
        touch_started=time.monotonic();resident_checksum=touch_weights()
        emit({'stage':'read-only-residency','zero_copy':True,'sample_stride_bytes':16384,
              'view_bytes':sum(view.nbytes for view in resident_views),
              'initial_touch_s':round(time.monotonic()-touch_started,3),
              'wired_api_used':False})
        def forward(token_ids,cache,stage,deadline):
            nonlocal max_chunk
            started=time.monotonic()
            for offset in range(0,len(token_ids),limits['chunk_tokens']):
                began_chunk=time.monotonic()
                hidden=model.model(mx.array(token_ids[offset:offset+limits['chunk_tokens']])[None],cache=cache)
                mx.eval(hidden,[c.state for c in cache])
                assert touch_weights()==resident_checksum,'model page samples changed unexpectedly'
                elapsed=time.monotonic()-began_chunk; max_chunk=max(max_chunk,elapsed)
                emit({'stage':stage,'tokens_done':min(offset+limits['chunk_tokens'],len(token_ids)),
                      'tokens_total':len(token_ids),'chunk_s':round(elapsed,3),
                      'stage_s':round(time.monotonic()-started,3),'peak_gib':mx.get_peak_memory()/1024**3})
                if elapsed>limits['max_chunk_seconds']:
                    raise RuntimeError('prefill chunk exceeds fixed time limit')
                if time.monotonic()-started>deadline:
                    raise RuntimeError('prefill stage exceeds fixed time limit')
                if mx.get_peak_memory()>limit:
                    raise RuntimeError('prefill exceeds fixed memory limit')
            assert hidden.shape[0]==1
            return model.language_model.lm_head(hidden[:,-1])[0]
        shared=make_prompt_cache(model); began=time.monotonic()
        forward(prefix,shared,'shared-prefix',limits['max_shared_prefix_seconds'])
        prefix_seconds=time.monotonic()-began
        cache_path=args.output.with_suffix('.prompt-cache.safetensors')
        assert not cache_path.exists()
        expected_cache_state=cache_fingerprint(shared)
        save_prompt_cache(str(cache_path),shared,{'policy_sha256':manifest['policy_sha256']})
        cache_sha=sha(cache_path)
        del shared
        mx.clear_cache()
        emit({'stage':'shared-cache-saved','snapshot_bytes':cache_path.stat().st_size,
              'active_after_gib':mx.get_active_memory()/1024**3})
        with args.output.open('x') as output:
            for r,prompt in zip(requests,prompts):
                began=time.monotonic(); probabilities=[]
                if r['preclassified']:
                    theme='skip'
                else:
                    cache,cache_metadata=load_prompt_cache(str(cache_path),return_metadata=True)
                    assert cache_metadata=={'policy_sha256':manifest['policy_sha256']}
                    mx.eval([c.state for c in cache])
                    if not cache_verified:
                        assert cache_fingerprint(cache)==expected_cache_state,'cache restoration changed state'
                        cache_verified=True
                        emit({'stage':'cache-restoration-verified','exact_state_fingerprint':True})
                    logits=forward(prompt[len(prefix):],cache,'input-'+str(r['id']),limits['max_input_seconds'])
                    probs=mx.softmax(logits.astype(mx.float32)); mx.eval(probs)
                    assert bool(mx.all(mx.isfinite(probs)).item()),'nonfinite label scores'
                    probabilities=probs.tolist();theme=names[max(range(len(names)),key=lambda i:probabilities[i])]
                    del cache,logits,probs
                elapsed=time.monotonic()-began
                if elapsed>limits['max_input_seconds'] or mx.get_peak_memory()>limit:
                    raise RuntimeError('input exceeds fixed runtime or memory limit')
                result={'theme':theme,'reason':'Existing MLP2/attention3 model, native BF16, standard KV and exact row compaction with unchanged full-evidence symbolic policy; automated candidate only.'}
                row={'ids':[r['id']],'predictions':[prediction_record(r,result,policy,identity)],
                     'conditional_category_probabilities':probabilities,'elapsed_s':round(elapsed,3),
                     'peak_gpu_gib':mx.get_peak_memory()/1024**3}
                output.write(json.dumps(row,ensure_ascii=False)+'\n');output.flush()
                completed+=1;seconds+=elapsed
                emit({'stage':'prediction','completed':completed,'total':len(requests),'elapsed_s':round(elapsed,3)})
                mx.clear_cache()
        cache_unchanged=sha(cache_path)==cache_sha
        assert cache_unchanged,'prompt cache snapshot changed during inference'
    except Exception as exc:
        stop=type(exc).__name__+': '+str(exc)
        emit({'stage':'stopped','reason':stop})
    finally:
        mean=seconds/max(completed,1)
        result={'requested':len(requests),'valid_predictions':completed,'complete':completed==len(requests) and not stop,
                'mean_inference_seconds':round(mean,3),'shared_prefix_seconds':prefix_seconds,
                'max_chunk_seconds':max_chunk,'peak_gpu_gib':mx.get_peak_memory()/1024**3,'stop':stop,
                'cache_snapshot_sha256':cache_sha,'cache_restore_verified':cache_verified,
                'cache_snapshot_unchanged':cache_unchanged,'cache_state_fingerprint':expected_cache_state,
                'runtime_probe_passed':args.split=='runtime-probe' and completed==6 and not stop and cache_verified and cache_unchanged
                                       and mean<=limits['max_mean_input_seconds']}
        write_new_json(args.output.with_suffix('.completion.json'),result);emit(result)
    return 2 if stop else 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split',choices=['runtime-probe','validation','development'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    assert not args.output.exists() and not args.output.with_suffix('.manifest.json').exists()
    plan=json.loads(RUNTIME_PROTOCOL.read_text())
    freeze=json.loads((LAB/'mlp2-compact-v1/inference-freeze.json').read_text())
    assert freeze['runner_sha256']==sha(Path(__file__))
    assert freeze['protocol_sha256']==sha(RUNTIME_PROTOCOL)
    assert freeze['equivalence_sha256']==sha(LAB/'original3-compact-v1/equivalence.json')
    assert freeze['selected_head_probe_sha256']==sha(LAB/'mixed-quantization-v1/selected-head-probe.json')
    return work(args,plan) if args.worker else supervise(args,plan['runtime_probe'])


if __name__=='__main__':
    raise SystemExit(main())
