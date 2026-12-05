"""Offline classification must retain complete inputs and terminate failed workers."""
from copy import deepcopy
import json
import hashlib
from pathlib import Path
import sys

import pytest

from _scripts.run_layerwise_classification import (
    freeze_model_files, main, prepare_inputs, supervise, symbol_policy, token_batches,
)
from _scripts.extract import load_theme_vocabulary

ROOT = Path(__file__).resolve().parents[1]


def sample():
    card = {'card_id': 'sample-1', 'product': 'sample', 'product_name': 'Sample',
            'date': '2026-11-10', 'source_release': 'release-1', 'title': 'New picker layout',
            'kind': 'change', 'theme': 'model-support',
            'evidence': [{'quote': 'The picker now has larger buttons.',
                          'source_release': 'https://example.com/release'}]}
    release = {'release_id': 'release-1', 'product': 'sample', 'date': '2026-11-10',
               'title': 'Interface update'}
    return card, release


def test_complete_inputs_are_preserved_and_previous_labels_never_enter_requests():
    card, release = sample()
    snapshot = deepcopy(card)
    requests, omitted = prepare_inputs([card], [release], 'confirmatory', 10000)
    changed = {**card, 'theme': 'voice', 'theme_review': {'theme': 'voice'}}
    assert prepare_inputs([changed], [release], 'confirmatory', 10000)[0] == requests
    assert card == snapshot and omitted == 0
    assert requests[0]['input']['evidence'] == ['The picker now has larger buttons.']
    with pytest.raises(ValueError, match='must not be truncated'):
        prepare_inputs([card], [release], 'confirmatory', 10)
    with pytest.raises(ValueError, match='duplicate source release'):
        prepare_inputs([card], [release, release], 'confirmatory', 10000)
    with pytest.raises(ValueError, match='distinct ordinary cards'):
        prepare_inputs([card, card], [release], 'confirmatory', 10000)


def test_confirmatory_sample_cannot_shrink_by_omitting_digest_records():
    card, release = sample()
    digest = {**card, 'card_id': 'digest-1', 'kind': 'digest'}
    with pytest.raises(ValueError, match='cannot omit'):
        prepare_inputs([card, digest], [release], 'confirmatory', 10000)
    requests, omitted = prepare_inputs([card, digest], [release], 'archive', 10000)
    assert len(requests) == 1 and omitted == 1


def test_token_groups_preserve_order_and_reject_unrepresentable_complete_inputs():
    prompts = [[1, 2], [3, 4, 5], [6], [7, 8, 9, 10]]
    groups = token_batches(prompts, 2, 5)
    assert [index for group in groups for index in group] == list(range(len(prompts)))
    assert all(sum(len(prompts[index]) for index in group) <= 5 for group in groups)
    with pytest.raises(ValueError, match='must not be truncated'):
        token_batches([[1] * 6], 2, 5)
    with pytest.raises(ValueError, match='positive'):
        token_batches(prompts, 0, 5)


def test_symbolic_policy_reuses_all_public_definitions_and_validates_examples():
    themes = load_theme_vocabulary(ROOT/'_scripts/themes.yaml')
    policy, mapping = symbol_policy(themes, [])
    assert set(mapping) == {*themes, 'skip'} and len(set(mapping.values())) == len(mapping)
    assert all(spec['definition'] in policy for spec in themes.values())
    with pytest.raises(ValueError, match='teaching example'):
        symbol_policy(themes, [{'text': 'An example', 'reason': 'A reason', 'theme': 'invented'}])


def test_dry_run_freezes_inputs_without_loading_gpu_dependencies(tmp_path, monkeypatch):
    card, release = sample()
    source = tmp_path/'cards.json'; source.write_text(json.dumps([card]))
    releases = tmp_path/'releases.json'; releases.write_text(json.dumps({'releases': [release]}))
    model = tmp_path/'model'; model.mkdir()
    output = tmp_path/'predictions.jsonl'
    monkeypatch.setitem(sys.modules, 'mlx', None)
    monkeypatch.setitem(sys.modules, 'transformers', None)
    args = ['--input', str(source), '--releases', str(releases), '--output', str(output),
            '--model', str(model), '--model-name', 'test/model', '--model-revision', 'test',
            '--purpose', 'confirmatory', '--dry-run']
    assert main(args) == 0
    manifest = json.loads(output.with_suffix('.manifest.json').read_text())
    assert manifest['dry_run'] and len(manifest['inputs']) == 1
    assert manifest['completion_contract'] == 'source-bound-completion-v1'
    assert not output.exists() and not output.with_suffix('.completion.json').exists()
    with pytest.raises(SystemExit):
        main(args)


@pytest.mark.parametrize('value', ['nan', 'inf', '-1', '0'])
def test_nonfinite_or_nonpositive_resource_limits_are_rejected(tmp_path, value):
    with pytest.raises(SystemExit):
        main(['--input', str(tmp_path/'unused'), '--releases', str(tmp_path/'unused'),
              '--output', str(tmp_path/'out.jsonl'), '--model', str(tmp_path),
              '--model-name', 'test/model', '--model-revision', 'test',
              '--purpose', 'development', '--dry-run', '--max-gpu-gib', value])


def test_watchdog_stops_its_unresponsive_child_and_observes_successful_exit():
    stopped = supervise([sys.executable, '-c', 'import time; time.sleep(10)'], 0.1, 2)
    assert stopped['exit_code'] != 0 and stopped['watchdog_stop']
    completed = supervise([sys.executable, '-c', 'print("worker finished")'], 5, 5)
    assert completed['exit_code'] == 0 and completed['watchdog_stop'] is None


def test_pinned_model_verification_includes_metadata_and_rejects_wrong_identity(tmp_path):
    model = tmp_path/'model'; model.mkdir()
    (model/'model-1.safetensors').write_bytes(b'test weights')
    (model/'model.safetensors.index.json').write_text(json.dumps({'weight_map': {'w': 'model-1.safetensors'}}))
    (model/'config.json').write_text('{}')
    (model/'README.md').write_text('Published metadata')
    expected = {'complete': True, 'model': 'test/model', 'revision': 'pinned',
                'files_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in model.iterdir()}}
    pin = tmp_path/'download.json'; pin.write_text(json.dumps(expected))
    assert freeze_model_files(model, pin, 'test/model', 'pinned') == expected['files_sha256']
    for name, revision in [('another/model', 'pinned'), ('test/model', 'other')]:
        with pytest.raises(ValueError, match='model/revision'):
            freeze_model_files(model, pin, name, revision)
    (model/'README.md').write_text('Changed metadata')
    with pytest.raises(ValueError, match='differs'):
        freeze_model_files(model, pin, 'test/model', 'pinned')
    (model/'extra.safetensors').write_bytes(b'unpinned extra weights')
    with pytest.raises(ValueError, match='every inference file'):
        freeze_model_files(model, pin, 'test/model', 'pinned')


def test_total_deadline_stops_a_child_even_while_it_reports_progress():
    result = supervise([sys.executable, '-u', '-c',
        'import time\nwhile True:\n print("progress", flush=True)\n time.sleep(0.02)'], 5, 0.15)
    assert result['exit_code'] != 0
    assert result['watchdog_stop'] == 'worker total runtime deadline exceeded'
