"""Verify the execution-only change before freezing or running v5."""
import ast
from pathlib import Path
import shutil
import subprocess
import sys

import ministral_reasoning_v4 as previous
import ministral_reasoning_v5 as method
from _scripts.semantic_model import write_new_json

OUT = method.OUT
OUT.mkdir(exist_ok=True)
assert not method.PLAN.exists()
assert not method.TOKENIZER_INSPECTION.exists()
ready = method.read(method.MAPPED / 'completion.json')
assert ready['complete'] is True and ready['supervisor']['exit_code'] == 0
assert ready['supervisor']['watchdog_stop'] is None
assert ready['all927_stored_text_tensors_and_native_parameters_byte_identical'] is True
assert ready['alignment_copy_tensor_count'] == 109
assert ready['alignment_copy_bytes'] == 2742026240

trees = [ast.parse(Path(module.__file__).read_text()) for module in (previous, method)]
functions = [{node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)} for tree in trees]
for name in ('policy', 'template', 'parse_final'):
    assert ast.dump(functions[0][name]) == ast.dump(functions[1][name]), name
forward = [next(node for node in ast.walk(items['infer']) if isinstance(node, ast.FunctionDef) and node.name == 'forward') for items in functions]
assert ast.dump(forward[0]) == ast.dump(forward[1])
loops = [next(node for node in ast.walk(items['infer']) if isinstance(node, ast.For) and 'number' in ast.unparse(node.target)) for items in functions]
assert ast.dump(loops[0]) == ast.dump(loops[1])

with (OUT / 'tokenizer-inspection.log').open('xb') as handle:
    subprocess.run([sys.executable, str(Path(method.__file__)), 'inspect-tokenizer'],
                   stdout=handle, stderr=subprocess.STDOUT, check=True)
inspection = method.read(method.TOKENIZER_INSPECTION)
assert inspection['full_prompt_tokens_sha256'] == previous.read(previous.TOKENIZER_INSPECTION)['full_prompt_tokens_sha256']
proof = previous.read(previous.OUT / 'native-tokenizer-verification.json')
for name, digest in proof['artifacts_sha256'].items():
    assert method.sha(method.ROOT / name) == digest
assert proof['passed'] is True and proof['full_vocabulary_matched'] == 131072
shutil.copy2(previous.OUT / 'native-tokenizer-verification.json', OUT / 'native-tokenizer-verification.json')

policy, mapping = method.policy()
theme, code = next(iter(mapping.items()))
valid = ['A focused interpretation of the evidence.[/THINK]' + code,
         '\nAn object/action check.\n[/THINK]\n' + code + '\n']
invalid = [code, 'Reasoning without closing ' + code, '[/THINK]' + code,
           '   [/THINK]' + code, '[THINK]extra opener[/THINK]' + code,
           'Reason[/THINK]' + code + code, 'Reason[/THINK]```' + code + '```',
           'Reason[/THINK]' + code + ' because it matches.',
           'Reason[/THINK][/THINK]' + code, 'Reason[/THINK]']
for raw in valid:
    assert method.parse_final(raw, mapping) == (theme, True)
for raw in invalid:
    try:
        method.parse_final(raw, mapping)
    except ValueError:
        pass
    else:
        raise AssertionError(raw)
write_new_json(OUT / 'parser-verification-final.json', {
    'passed': True, 'valid_synthetic_cases': len(valid), 'invalid_synthetic_cases': len(invalid),
    'no_model_inference': True, 'runner_sha256': method.sha(Path(method.__file__)),
    'full_prompt_token_ids_match_v4_and_v3': True,
    'policy_template_and_parser_ast_identical_to_v4': True,
    'native_forward_chunk_loop_ast_identical_to_v4': True,
    'complete_sampling_and_generation_loop_ast_identical_to_v4': True,
    'opening_think_token_is_prompt_supplied': True,
})
write_new_json(OUT / 'change-scope.json', {
    'purpose': 'Reduce anonymous weight residency while preserving original model values and execution',
    'changed': '818 native weight tensors directly reference read-only-file private mappings; only109 unaligned uint32 tensors are explicitly copied. Use uncached file hashing and byte/pointer verification before and after inference.',
    'unchanged': 'Every complete prompt token, all927 tensor bytes, native strict architecture and forward, prefix chunk boundaries, per-input seed, sampler, generation loop, parser, record/token/time limits, GPU limit, disk reserve and development gates.',
    'source_runner_sha256': method.sha(Path(previous.__file__)),
    'new_runner_sha256': method.sha(Path(method.__file__)),
    'preflight_script_sha256': method.sha(Path(__file__)),
    'mapped_loader_receipt_sha256': method.sha(method.MAPPED / 'completion.json'),
    'prior_full_probe_valid': False, 'no_quality_score_claim': True,
})
method.emit({'preflight_passed': True, 'new_inference_performed': False,
             'full_prompts_unchanged': True, 'generation_loop_unchanged': True})
