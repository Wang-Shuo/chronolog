"""Compare a pinned larger model under the unchanged symbolic decision policy.

The runtime probe is bounded by time and GPU memory. Label judgments never enter
inference, and neither old validation labels nor holdout records are modified.
"""
import argparse
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.semantic_model import prediction_record, write_new_json

lab = ROOT / '_pipeline/semantic-lab'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--split', choices=['runtime-probe', 'validation', 'development'], required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
assert not args.output.exists() and not args.output.with_suffix('.manifest.json').exists()
training_source = lab / 'expanded-training-v1/manifest.json'
base = json.loads(training_source.read_text())
download_source = lab / 'model-discovery-v1/download-completion.json'
download = json.loads(download_source.read_text())
assert download['complete'] and download['revision'] == '214d996c2b4ff199253670b6f52045c7a0e4dd19'
model_path = lab / 'models/qwen3.5-27b-3bit'
for filename in ['config.json', 'tokenizer_config.json', 'model.safetensors.index.json']:
    assert hashlib.sha256((model_path / filename).read_bytes()).hexdigest() == download['files_sha256'][filename]
pre_source = lab / 'final-mlp-lora-v1/training-manifest.json'
pre_ids = set(json.loads(pre_source.read_text())['preclassified_skip_ids'])
if args.split == 'development':
    rows = base['inputs']
else:
    valid_ids = set(base['validation_ids'])
    rows = [r for r in base['training_inputs'] if r['card_id'] in valid_ids]
    rows.sort(key=lambda r: hashlib.sha256(('larger-model-runtime-v1|' + r['card_id']).encode()).hexdigest())
    if args.split == 'runtime-probe':
        rows = rows[:3]
requests = [{'id': i, **{k: r[k] for k in ['card_id', 'source_sha256', 'input_sha256', 'input']},
             'preclassified': 'skip' if r['card_id'] in pre_ids else None} for i, r in enumerate(rows)]
names = list(base['label_mapping']); policy = base['policy']
identity = {'name': download['model'], 'revision': download['revision'],
            'runtime': 'mlx-lm 0.32.2; mlx 0.32.4; frozen Qwen3.5-27B 3-bit text model; unchanged 31-letter symbolic policy',
            'decoding': {'thinking': False, 'temperature': 0, 'decision': 'maximum logit among the 31 allowed one-token labels'}}
protocol = {'version': 1, 'method': 'Change model capacity/quantization only; original fixed-vocabulary prompt, examples and evidence stay unchanged.',
            'runtime_probe': '3 existing validation inputs chosen by SHA256(larger-model-runtime-v1|card_id), no quality-based selection. Require all valid, average inference <=60s, GPU peak <=14GiB before the complete 133 validation run.',
            'validation_gate': 'All 133 valid and more than 87 exact matches before running the old 90-record development set.',
            'hard_stop': 'After an input exceeding 120s or a recorded GPU peak exceeding 14GiB, stop and retain the incomplete run. Do not expand it.',
            'scope': 'Development only; new independent 180 not selected; logits are not calibrated confidence.'}
manifest = {'purpose': 'development', 'split': args.split, 'policy': policy,
            'policy_sha256': hashlib.sha256(policy.encode()).hexdigest(), 'inputs': requests,
            'model': identity, 'label_mapping': base['label_mapping'], 'model_files_sha256': download['files_sha256'],
            'input_file_sha256': base['input_file_sha256'], 'release_file_sha256': base['release_file_sha256'],
            'training_manifest_sha256': hashlib.sha256(training_source.read_bytes()).hexdigest(),
            'download_completion_sha256': hashlib.sha256(download_source.read_bytes()).hexdigest(),
            'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'protocol': protocol, 'dry_run': False}
write_new_json(args.output.with_suffix('.manifest.json'), manifest)

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
mx.set_cache_limit(256 * 1024 ** 2)
began_load = time.monotonic()
model, tok = load(str(model_path), tokenizer_config={'local_files_only': True})
print(json.dumps({'loaded_in_s': round(time.monotonic() - began_load, 3), 'active_gib': round(mx.get_active_memory() / 1024 ** 3, 3)}), flush=True)

def template(data):
    return tok.apply_chat_template([{'role': 'system', 'content': policy},
                                   {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}],
                                  tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=False)

prompts = [template(r['input']) for r in requests]
sentinel = template({'sentinel': 'CHRONOLOG_POLICY_BOUNDARY'})
prefix = []
for i, token in enumerate(sentinel):
    if not all(i < len(p) and p[i] == token for p in prompts):
        break
    prefix.append(token)
tokens = [tok.encode(base['label_mapping'][name], add_special_tokens=False) for name in names]
assert all(len(t) == 1 for t in tokens) and len({t[0] for t in tokens}) == len(names)
label_ids = mx.array([t[0] for t in tokens])

def forward(token_ids, cache):
    for offset in range(0, len(token_ids), 128):
        hidden = model.model(mx.array(token_ids[offset:offset + 128])[None], cache=cache)
        mx.eval(hidden, [c.state for c in cache])
    return model.language_model.lm_head(hidden[:, -1])[0, label_ids]

shared = make_prompt_cache(model); began_prefix = time.monotonic()
forward(prefix, shared)
print(json.dumps({'shared_tokens': len(prefix), 'prefix_elapsed_s': round(time.monotonic() - began_prefix, 3),
                  'peak_gib': round(mx.get_peak_memory() / 1024 ** 3, 3)}), flush=True)
completed = 0; total_seconds = 0.; stop = None
with args.output.open('x') as output:
    for r, prompt in zip(requests, prompts):
        began = time.monotonic(); probabilities = []
        if r['preclassified']:
            theme = 'skip'
        else:
            logits = forward(prompt[len(prefix):], copy.deepcopy(shared))
            probs = mx.softmax(logits.astype(mx.float32)); mx.eval(probs)
            probabilities = probs.tolist(); theme = names[max(range(len(names)), key=lambda i: probabilities[i])]
        elapsed = time.monotonic() - began; peak = mx.get_peak_memory() / 1024 ** 3
        result = {'theme': theme, 'reason': 'Frozen larger model with the unchanged full-evidence fixed-vocabulary policy; automated candidate only.'}
        row = {'ids': [r['id']], 'predictions': [prediction_record(r, result, policy, identity)],
               'conditional_category_probabilities': probabilities, 'elapsed_s': round(elapsed, 3), 'peak_gpu_gib': round(peak, 3)}
        output.write(json.dumps(row, ensure_ascii=False) + '\n'); output.flush()
        completed += 1; total_seconds += elapsed
        print(json.dumps({'completed': completed, 'total': len(requests), 'elapsed_s': row['elapsed_s'], 'peak_gib': row['peak_gpu_gib']}), flush=True)
        mx.clear_cache()
        if elapsed > 120 or peak > 14:
            stop = 'predeclared time or memory limit exceeded'; break
write_new_json(args.output.with_suffix('.completion.json'), {
    'requested': len(requests), 'valid_predictions': completed, 'complete': completed == len(requests),
    'mean_inference_seconds': round(total_seconds / max(completed, 1), 3),
    'peak_gpu_gib': round(mx.get_peak_memory() / 1024 ** 3, 3), 'stop': stop,
    'runtime_probe_passed': args.split == 'runtime-probe' and completed == 3 and not stop and total_seconds / 3 <= 60})
