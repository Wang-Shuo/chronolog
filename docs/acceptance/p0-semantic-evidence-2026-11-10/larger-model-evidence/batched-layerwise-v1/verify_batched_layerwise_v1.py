"""Compare layerwise execution to native whole-model execution on six old inputs."""
import argparse
import copy
import gc
import hashlib
import json
import time
from pathlib import Path

import mlx.core as mx
import numpy as np
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache

from batched_layerwise_model_v1 import TensorReader, evaluate, sha

LAB = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
assert not args.output.exists()
freeze_path = LAB/'batched-layerwise-v1/verification-freeze.json'
freeze = json.loads(freeze_path.read_text())
assert freeze['runner_sha256'] == sha(Path(__file__))
assert freeze['engine_sha256'] == sha(LAB/'batched_layerwise_model_v1.py')
probe_path = LAB/'validation-v30-mlp2-compact-runtime-probe.manifest.json'
assert freeze['input_manifest_sha256'] == sha(probe_path)
probe = json.loads(probe_path.read_text())
rows = probe['inputs']
assert len(rows) == 6
policy = probe['policy']
model_path = LAB/'models/qwen3.5-9b-4bit'
weight_info_path = LAB/'classifier-features-v1/manifest.json'
weight_info = json.loads(weight_info_path.read_text())
for name, expected in weight_info['model_files_sha256'].items():
    assert sha(model_path/name) == expected, name

def emit(record):
    print(json.dumps(record), flush=True)

mx.set_memory_limit(8 * 1024**3)
mx.set_cache_limit(128 * 1024**2)
model, tokenizer = load(str(model_path), tokenizer_config={'local_files_only': True})
def template(value):
    return tokenizer.apply_chat_template([{'role':'system','content':policy},
        {'role':'user','content':json.dumps(value,ensure_ascii=False)}], tokenize=True,
        return_dict=False, add_generation_prompt=True, enable_thinking=False)
prompts = [template(row['input']) for row in rows]
sentinel = template({'sentinel':'CHRONOLOG_POLICY_BOUNDARY'})
prefix = []
for offset, token in enumerate(sentinel):
    if not all(offset < len(prompt) and prompt[offset] == token for prompt in prompts):
        break
    prefix.append(token)
label_tokens = [tokenizer.encode(letter, add_special_tokens=False)
                for letter in probe['label_mapping'].values()]
assert all(len(tokens) == 1 for tokens in label_tokens)
label_rows = [tokens[0] for tokens in label_tokens]
indices = mx.array(label_rows)
def native_forward(tokens, cache):
    for offset in range(0, len(tokens), 32):
        hidden = model.model(mx.array(tokens[offset:offset+32])[None], cache=cache)
        mx.eval(hidden, [entry.state for entry in cache])
    return model.language_model.lm_head(hidden[:,-1])[0,indices]
began = time.monotonic()
common = make_prompt_cache(model)
native_forward(prefix, common)
expected = []
for index, prompt in enumerate(prompts):
    active = copy.deepcopy(common)
    scores = native_forward(prompt[len(prefix):], active)
    mx.eval(scores)
    expected.append(scores.astype(mx.float32).tolist())
    emit({'stage':'native-reference','completed':index+1,'total':len(rows)})
    del active, scores
reference_seconds = time.monotonic()-began
reference_peak = mx.get_peak_memory()/1024**3
del common, model, indices
gc.collect()
mx.clear_cache()
mx.reset_peak_memory()
assert mx.get_active_memory() < 64 * 1024**2
mx.set_memory_limit(3 * 1024**3)
reader = TensorReader(model_path)
actual, metrics = evaluate(reader, prefix, [p[len(prefix):] for p in prompts], label_rows,
                           chunk_tokens=32, max_chunk_seconds=45,
                           max_peak_bytes=3 * 1024**3, emit=emit)
left, right = np.array(expected), np.array(actual)
checks = [{'card_id':r['card_id'], 'exact_scores':bool(np.array_equal(a,b)),
           'max_absolute_logit_difference':float(np.abs(a-b).max()),
           'same_selected_label':int(a.argmax())==int(b.argmax())}
          for r,a,b in zip(rows,left,right)]
result = {'complete':True,'quality_evaluated':False,'expected_labels_used':False,
          'model':'original Qwen3.5-9B 4bit, native BF16',
          'native_chunk_tokens':32,'layerwise_chunk_tokens':32,'microbatch_size':8,'right_padding_only':True,
          'all_scores_exact':all(c['exact_scores'] for c in checks),
          'all_selected_labels_equal':all(c['same_selected_label'] for c in checks),
          'native_seconds':reference_seconds,'native_peak_gpu_gib':reference_peak,
          'layerwise_metrics':metrics,'cases':checks,
          'source_artifacts_sha256':{p.name:sha(p) for p in
              [Path(__file__),LAB/'batched_layerwise_model_v1.py',freeze_path,probe_path,weight_info_path]},
          'limitation':'Six old development inputs verify implementation equivalence, not classification quality or independent acceptance.'}
result['native_logits'] = expected
result['batched_logits'] = actual
with args.output.open('x') as output:
    output.write(json.dumps(result,indent=2)+'\n')
emit({k:v for k,v in result.items() if k not in {'cases','source_artifacts_sha256','layerwise_metrics','native_logits','batched_logits'}})
assert result['all_scores_exact'] and result['all_selected_labels_equal']
