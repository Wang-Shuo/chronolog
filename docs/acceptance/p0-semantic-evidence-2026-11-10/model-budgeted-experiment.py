"""Development-only bounded reasoning followed by a constrained class token.

No expected labels are read. Every request has its own cache. Reasoning text is
not persisted; the audit output records its hash, token count and stop reason.
"""
import argparse
import copy
import hashlib
import json
import string
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import RUBRIC, prepare_request, prediction_record, write_new_json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--limit', type=int)
parser.add_argument('--thinking-tokens', type=int, default=256)
args = parser.parse_args()
assert args.thinking_tokens > 0 and (args.limit is None or args.limit > 0)
assert not args.output.exists() and not args.output.with_suffix('.manifest.json').exists()
lab = ROOT / '_pipeline/semantic-lab'
sample_path = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/confirmatory-sample.json'
releases_path = ROOT / '_pipeline/p0-refresh-20261110-r6-labels/03-merged/releases.json'
themes = {s['slug']: s for s in read_yaml(ROOT / '_scripts/themes.yaml')['themes']}
names = [*themes, 'skip']
codes = {name: (string.ascii_uppercase + string.ascii_lowercase)[i] for i, name in enumerate(names)}
definitions = [f'{codes[s]} = {s}: {spec["definition"]} Exclude: {spec.get("excludes", "")} Boundary: {spec.get("primary_boundary", "")}' for s, spec in themes.items()]
definitions.append(f'{codes["skip"]} = skip: No standalone change, as defined above.')
policy = RUBRIC.split('Return a JSON array', 1)[0]
policy += '\nConsider only this one record. Briefly identify the actual change and its primary object, checking whether it is a standalone event. Then select the single most specific supported category. Keep private reasoning concise. The final answer must be ONLY the single case-sensitive letter code, without explanation or punctuation.\n'
policy += '\n'.join(definitions)
examples = read_yaml(ROOT / '_scripts/theme_examples.yaml')['examples']
policy += '\nSynthetic teaching examples (not archive evidence):\n'
policy += '\n'.join(json.dumps({'text': e['text'], 'reason': e['reason'], 'category': codes[e['theme']]}, ensure_ascii=False) for e in examples)
cases = json.loads(sample_path.read_text())['cases'][:args.limit]
releases = {r['release_id']: r for r in json.loads(releases_path.read_text())['releases']}
requests = [{'id': i, **prepare_request(c['card'], releases[c['card']['source_release']])} for i, c in enumerate(cases)]
identity = {'name': 'mlx-community/Qwen3.5-9B-4bit', 'revision': '8b2b98c00a6b4d291155e4890773ca8f769aee53',
            'runtime': 'mlx-lm 0.32.2; mlx 0.32.4; independent request caches; bounded reasoning and maximum-logit category',
            'decoding': {'reasoning_budget': args.thinking_tokens, 'temperature': 1.0, 'top_p': 0.95, 'top_k': 20,
                         'presence_penalty': 1.5, 'seed': 20261110, 'final': 'maximum logit among allowed one-token labels'}}
weights_manifest = json.loads((lab / 'development-v7-single.manifest.json').read_text())
write_new_json(args.output.with_suffix('.manifest.json'), {
    'purpose': 'development', 'policy': policy, 'policy_sha256': hashlib.sha256(policy.encode()).hexdigest(),
    'inputs': requests, 'model': identity, 'label_mapping': codes,
    'input_file_sha256': hashlib.sha256(sample_path.read_bytes()).hexdigest(),
    'release_file_sha256': hashlib.sha256(releases_path.read_bytes()).hexdigest(),
    'code_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__), ROOT / '_scripts/semantic_model.py', ROOT / '_scripts/semantic_text.py', ROOT / '_scripts/themes.yaml', ROOT / '_scripts/theme_examples.yaml']},
    'model_files_sha256': weights_manifest['model_files_sha256'], 'dry_run': False,
})

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
from mlx_lm.sample_utils import make_sampler, make_presence_penalty
model, tok = load(str(lab / 'models/qwen3.5-9b-4bit'), tokenizer_config={'local_files_only': True})
def template(content):
    return tok.apply_chat_template([{'role': 'system', 'content': policy}, {'role': 'user', 'content': content}], tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=True)
prompts = [template(json.dumps(r['input'], ensure_ascii=False)) for r in requests]
sentinel = template('CHRONOLOG_POLICY_CACHE_BOUNDARY')
prefix = []
for i, token in enumerate(sentinel):
    if not all(i < len(p) and p[i] == token for p in prompts):
        break
    prefix.append(token)
labels = [tok.encode(codes[name], add_special_tokens=False) for name in names]
assert all(len(t) == 1 for t in labels) and len(set(t[0] for t in labels)) == len(names)
label_ids = mx.array([t[0] for t in labels])
end_think = tok.encode('</think>', add_special_tokens=False)
assert len(end_think) == 1
closing = tok.encode('</think>\n\n', add_special_tokens=False)
sampler = make_sampler(temp=1.0, top_p=0.95, top_k=20)
presence = make_presence_penalty(1.5, args.thinking_tokens)
base_cache = make_prompt_cache(model)
def forward(tokens, cache):
    for off in range(0, len(tokens), 256):
        logits = model(mx.array(tokens[off:off + 256])[None], cache=cache)
        mx.eval(logits, [c.state for c in cache])
    return logits[0, -1]
forward(prefix, base_cache)
print(json.dumps({'shared_policy_tokens': len(prefix), 'requests': len(requests), 'reasoning_budget': args.thinking_tokens}), flush=True)
with args.output.open('x') as output:
    for r, prompt in zip(requests, prompts):
        start = time.monotonic()
        thought = []
        stop = 'preclassified'
        scores = []
        result = {'theme': 'skip', 'reason': 'Source contains only non-event markup or instructions.'}
        if not r['preclassified']:
            mx.random.seed(20261110 + r['id'])
            cache = copy.deepcopy(base_cache)
            logits = forward(prompt[len(prefix):], cache)
            stop = 'budget'
            for _ in range(args.thinking_tokens):
                adjusted = presence(mx.array(thought, dtype=mx.int32), logits[None]) if thought else logits[None]
                token = int(sampler(adjusted - mx.logsumexp(adjusted, axis=-1, keepdims=True)).item())
                if token == end_think[0]:
                    stop = 'model_finished'
                    break
                if token in tok.eos_token_ids:
                    stop = 'unexpected_eos'
                    break
                thought.append(token)
                logits = forward([token], cache)
            logits = forward(closing, cache)
            probs = mx.softmax(logits[label_ids])
            mx.eval(probs)
            scores = probs.tolist()
            result = {'theme': names[max(range(len(scores)), key=scores.__getitem__)],
                      'reason': 'Bounded evidence reasoning followed by fixed-vocabulary selection; automated candidate only.'}
        row = {'ids': [r['id']], 'predictions': [prediction_record(r, result, policy, identity)],
               'reasoning_tokens': len(thought), 'reasoning_sha256': hashlib.sha256(json.dumps(thought).encode()).hexdigest(),
               'reasoning_stop': stop, 'conditional_category_probabilities': scores, 'elapsed_s': round(time.monotonic() - start, 2)}
        output.write(json.dumps(row, ensure_ascii=False) + '\n')
        output.flush()
        print(json.dumps({k: row[k] for k in ['ids', 'reasoning_tokens', 'reasoning_stop', 'elapsed_s']}), flush=True)
        mx.clear_cache()
