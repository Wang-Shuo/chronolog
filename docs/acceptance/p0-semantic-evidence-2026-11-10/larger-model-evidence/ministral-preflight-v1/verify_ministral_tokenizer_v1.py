"""Check public HF token IDs against the checkpoint's native Tekken byte vocabulary."""
import base64
import json
from pathlib import Path

from ministral_reasoning_v1 import MODEL, OUT, ROOT, read, sha
from _scripts.semantic_model import write_new_json

native = read(MODEL / 'tekken.json')
converted = read(MODEL / 'tokenizer.json')
vocab = converted['model']['vocab']
offset = native['config']['default_num_special_tokens']
assert offset == 1000 and len(vocab) == 131072
values = list(range(ord('!'), ord('~') + 1)) + list(range(ord('¡'), ord('¬') + 1)) + list(range(ord('®'), ord('ÿ') + 1))
codes = values[:]
extra = 0
for byte in range(256):
    if byte not in values:
        values.append(byte)
        codes.append(256 + extra)
        extra += 1
encoder = {byte: chr(code) for byte, code in zip(values, codes)}
normal_count = 0
for entry in native['vocab']:
    expected = entry['rank'] + offset
    if expected >= len(vocab):
        continue
    encoded = ''.join(encoder[byte] for byte in base64.b64decode(entry['token_bytes']))
    assert vocab[encoded] == expected
    normal_count += 1
special_count = 0
for entry in native['special_tokens']:
    assert vocab[entry['token_str']] == entry['rank']
    special_count += 1
assert normal_count + special_count == len(vocab)
assert converted['normalizer'] is None
result = {
    'passed': True,
    'native_byte_token_ids_exactly_matched': normal_count,
    'native_special_token_ids_exactly_matched': special_count,
    'full_vocabulary_matched': len(vocab),
    'scope': 'All native byte and special token IDs match the public HF conversion; no model inference or quality claim.',
    'artifacts_sha256': {str(path.relative_to(ROOT)): sha(path) for path in
        [Path(__file__), MODEL / 'tekken.json', MODEL / 'tokenizer.json']},
}
write_new_json(OUT / 'native-tokenizer-verification.json', result)
print(json.dumps({key: value for key, value in result.items() if key != 'artifacts_sha256'}))
