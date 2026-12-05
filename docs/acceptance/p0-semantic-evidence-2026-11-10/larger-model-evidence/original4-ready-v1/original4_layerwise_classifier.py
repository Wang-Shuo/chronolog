"""Original-4bit classification with bounded layerwise execution, development only."""
import argparse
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
from _scripts.run_layerwise_classification import completion_receipt, output_batches

LAB = ROOT/'_pipeline/semantic-lab'
PROTOCOL = LAB/'original4-layerwise-v1/protocol.json'


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def emit(value):
    print(json.dumps(value), flush=True)


def supervise(args, plan):
    process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--worker',
        '--split', args.split, '--output', str(args.output)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    select = selectors.DefaultSelector()
    select.register(process.stdout, selectors.EVENT_READ)
    began = last = time.monotonic()
    reason = None
    limit = plan['runtime']['probe_total_seconds'] if args.split == 'runtime-probe' else plan['runtime']['full_total_seconds']
    while process.poll() is None:
        for key, _ in select.select(timeout=1):
            chunk = os.read(key.fileobj.fileno(), 65536)
            if chunk:
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()
                last = time.monotonic()
        if time.monotonic()-last > plan['runtime']['heartbeat_seconds']:
            reason = 'fixed heartbeat deadline exceeded'
        if time.monotonic()-began > limit:
            reason = 'fixed total runtime deadline exceeded'
        if reason:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            break
    remaining = process.stdout.read()
    if remaining:
        sys.stdout.buffer.write(remaining)
        sys.stdout.buffer.flush()
    select.close()
    result = {'exit_code':process.returncode, 'watchdog_stop':reason,
              'elapsed_s':round(time.monotonic()-began,3)}
    write_new_json(args.output.with_suffix('.supervisor.json'), result)
    worker_receipt = args.output.with_suffix('.worker-completion.json')
    if worker_receipt.exists():
        receipt = json.loads(worker_receipt.read_text())
    else:
        receipt = {'complete':False,'runtime_probe_passed':False,'valid_predictions':0,
                   'stop':reason or 'worker exited without completion'}
    if process.returncode != 0 or reason:
        receipt.update(complete=False,runtime_probe_passed=False,
                       stop=reason or 'worker returned an unsuccessful exit code')
    receipt['supervisor'] = result
    write_new_json(args.output.with_suffix('.completion.json'), receipt)
    emit(result)
    return 0 if process.returncode == 0 and not reason and receipt['complete'] else 2


def work(args, plan):
    import mlx.core as mx
    import numpy as np
    from transformers import AutoTokenizer
    from layerwise_model_v3 import TensorReader, evaluate

    base_path = LAB/'expanded-training-v1/manifest.json'
    assert sha(base_path) == plan['training_manifest_sha256']
    base = json.loads(base_path.read_text())
    if args.split == 'validation':
        probe = json.loads((LAB/'validation-v32-original4-layerwise-runtime-probe.completion.json').read_text())
        assert probe['complete'] and probe['runtime_probe_passed']
        assert probe['supervisor']['exit_code'] == 0 and not probe['supervisor']['watchdog_stop']
    if args.split == 'development':
        gate = json.loads((LAB/'validation-v32-original4-layerwise-result.json').read_text())
        assert gate['complete'] and gate['predeclared_expansion_gate_passed'] and gate['correct'] > 92
    if args.split == 'runtime-probe':
        prior = json.loads((LAB/'validation-v30-mlp2-compact-runtime-probe.manifest.json').read_text())
        requests = prior['inputs']
        assert len(requests) == 6 and prior['policy'] == base['policy']
    else:
        valid = set(base['validation_ids'])
        rows = base['inputs'] if args.split == 'development' else [
            row for row in base['training_inputs'] if row['card_id'] in valid]
        if args.split == 'validation':
            rows.sort(key=lambda row: hashlib.sha256(('larger-model-runtime-v1|'+row['card_id']).encode()).hexdigest())
        pre = set(json.loads((LAB/'final-mlp-lora-v1/training-manifest.json').read_text())['preclassified_skip_ids'])
        requests = [{'id':i, **{key:row[key] for key in ('card_id','source_sha256','input_sha256','input')},
                     'preclassified':'skip' if row['card_id'] in pre else None} for i,row in enumerate(rows)]
    model_path = LAB/'models/qwen3.5-27b-4bit'
    derivation_path = LAB/'model-discovery-v2/model-descriptor.json'
    assert sha(derivation_path) == plan['derivation_sha256']
    derivation = json.loads(derivation_path.read_text())
    assert derivation['complete'] and not derivation['extra_quantization']
    assert derivation['all_retained_values_byte_identical']
    policy = base['policy']
    names = list(base['label_mapping'])
    identity = {'name':'mlx-community/Qwen3.5-27B-4bit, original checkpoint, layerwise evaluation',
        'revision':derivation['source_revision']+'; descriptor '+sha(derivation_path),
        'runtime':'mlx-lm 0.32.2; mlx 0.32.4; native BF16; original stored quantized tensors; one layer at a time; complete evidence; cloned standard prefix cache per layer and input',
        'decoding':{'thinking':False,'temperature':0,'decision':'maximum of 31 original single-token label logits'}}
    manifest = {'purpose':'development','split':args.split,'policy':policy,
        'completion_contract':'source-bound-completion-v1',
        'policy_sha256':hashlib.sha256(policy.encode()).hexdigest(),'inputs':requests,
        'model':identity,'label_mapping':base['label_mapping'],'model_files_sha256':derivation['files_sha256'],
        'classification_contract_sha256':classification_contract(ROOT),'training_manifest_sha256':sha(base_path),
        'input_file_sha256':base['input_file_sha256'],'release_file_sha256':base['release_file_sha256'],
        'runner_sha256':sha(Path(__file__)),'engine_sha256':sha(LAB/'layerwise_model_v3.py'),
        'derivation_sha256':sha(derivation_path),'protocol':plan,'dry_run':False}
    write_new_json(args.output.with_suffix('.manifest.json'),manifest)
    emit({'stage':'verifying_original_model','requested':len(requests)})
    for filename,expected in derivation['files_sha256'].items():
        assert sha(model_path/filename) == expected, filename
    tokenizer = AutoTokenizer.from_pretrained(str(model_path),local_files_only=True)
    def template(value):
        original = tokenizer.apply_chat_template([{'role':'system','content':policy},
            {'role':'user','content':json.dumps(value,ensure_ascii=False)}], tokenize=True,
            return_dict=False, add_generation_prompt=True, enable_thinking=False)
        return original
    prompts = [template(row['input']) for row in requests]
    sentinel = template({'sentinel':'CHRONOLOG_POLICY_BOUNDARY'})
    prefix = []
    for offset,token in enumerate(sentinel):
        if not all(offset<len(prompt) and prompt[offset]==token for prompt in prompts):
            break
        prefix.append(token)
    original_labels = [tokenizer.encode(code,add_special_tokens=False) for code in base['label_mapping'].values()]
    assert all(len(tokens)==1 for tokens in original_labels)
    label_rows = [tokens[0] for tokens in original_labels]
    runtime = plan['runtime']
    mx.set_memory_limit(runtime['max_gpu_peak_bytes'])
    mx.set_cache_limit(128*1024**2)
    modeled = [i for i,row in enumerate(requests) if not row['preclassified']]
    reader = TensorReader(model_path, derivation['tensor_sha256'])
    metrics = None
    completed = 0
    stop = None
    try:
        scores,metrics = evaluate(reader,prefix,[prompts[i][len(prefix):] for i in modeled],label_rows,
            chunk_tokens=runtime['chunk_tokens'],max_chunk_seconds=runtime['max_chunk_seconds'],
            max_peak_bytes=runtime['max_gpu_peak_bytes'],emit=emit)
        assert reader.checked == set(reader.tensors), 'not all original stored tensors were verified'
        assert max(metrics['layer_seconds']) <= runtime['max_layer_seconds']
        assert metrics['elapsed_s'] <= (runtime['probe_total_seconds'] if args.split=='runtime-probe' else runtime['full_total_seconds'])
        by_index = dict(zip(modeled,scores))
        with args.output.open('x') as output:
            for index,row in enumerate(requests):
                probabilities = []
                if row['preclassified']:
                    theme = 'skip'
                else:
                    logits = np.asarray(by_index[index],dtype=np.float64)
                    assert logits.shape == (31,) and np.isfinite(logits).all()
                    probabilities = np.exp(logits-logits.max())
                    probabilities = (probabilities/probabilities.sum()).tolist()
                    theme = names[int(logits.argmax())]
                result = {'theme':theme,'reason':'Original 4bit model evaluated layerwise on unchanged complete evidence; automated candidate only.'}
                output.write(json.dumps({'ids':[row['id']],
                    'predictions':[prediction_record(row,result,policy,identity)],
                    'conditional_category_probabilities':probabilities},ensure_ascii=False)+'\n')
                output.flush()
                completed += 1
    except Exception as exc:
        stop = type(exc).__name__+': '+str(exc)
        emit({'stage':'stopped','reason':stop})
    complete = completed == len(requests) and not stop
    result = completion_receipt(manifest,output_batches(args.output),complete,stop,
        runtime_probe_passed=args.split=='runtime-probe' and complete,
        metrics=metrics,peak_gpu_gib=mx.get_peak_memory()/1024**3)
    write_new_json(args.output.with_suffix('.worker-completion.json'),result)
    emit(result)
    return 0 if complete else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split',choices=['runtime-probe','validation','development'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--worker',action='store_true')
    args = parser.parse_args()
    assert all(not path.exists() for path in [args.output,*[args.output.with_suffix(suffix) for suffix in
        ('.manifest.json','.completion.json','.worker-completion.json','.supervisor.json')]])
    freeze = json.loads((LAB/'original4-layerwise-v1/inference-freeze.json').read_text())
    assert freeze['runner_sha256'] == sha(Path(__file__))
    assert freeze['engine_sha256'] == sha(LAB/'layerwise_model_v3.py')
    assert freeze['protocol_sha256'] == sha(PROTOCOL)
    assert freeze['equivalence_sha256'] == sha(LAB/'layerwise-v3/equivalence.json')
    assert freeze['completion_helper_sha256'] == sha(ROOT/'_scripts/run_layerwise_classification.py')
    proof = json.loads((LAB/'layerwise-v3/equivalence.json').read_text())
    assert proof['complete'] and proof['all_scores_exact'] and proof['all_selected_labels_equal']
    plan = json.loads(PROTOCOL.read_text())
    return work(args,plan) if args.worker else supervise(args,plan)


if __name__ == '__main__':
    raise SystemExit(main())
