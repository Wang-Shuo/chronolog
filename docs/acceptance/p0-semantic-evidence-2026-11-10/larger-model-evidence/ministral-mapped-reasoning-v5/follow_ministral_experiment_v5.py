"""Follow the verified local text checkpoint and the predeclared development gates."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

import ministral_reasoning_v5 as method
from _scripts.semantic_model import write_new_json

OUT = method.OUT
EVIDENCE = method.ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10'
RUNNER = Path(method.__file__)
JOURNAL = OUT / 'pipeline-events.jsonl'


def event(stage, **details):
    value = {'time': datetime.now(timezone.utc).isoformat(), 'stage': stage, **details}
    with JOURNAL.open('a') as handle:
        handle.write(json.dumps(value) + '\n')
    print(json.dumps(value), flush=True)


def check_launch():
    launch = method.read(OUT / 'pipeline-plan.json')
    for name, digest in launch['artifacts_sha256'].items():
        assert method.sha(method.ROOT / name) == digest, name
    assert not (method.ROOT / '_scripts/semantic_candidates.json').exists()


def command(stage, argv, allow_failure=False):
    check_launch()
    event(stage + '-started')
    with (OUT / (stage + '.log')).open('xb') as handle:
        result = subprocess.run([sys.executable, *map(str, argv)], stdout=handle,
                                stderr=subprocess.STDOUT, cwd=method.ROOT)
    event(stage + '-finished', exit_code=result.returncode)
    if result.returncode and not allow_failure:
        raise RuntimeError(stage + ' exited with ' + str(result.returncode))
    return result.returncode


def replay_and_verify(split):
    command(split + '-application-replay', [method.LAB / 'replay_frozen_candidates.py',
        '--predictions', OUT / (split + '-predictions.jsonl'),
        '--output', OUT / (split + '-application.json')])
    command(split + '-verification', [RUNNER, 'verify', '--split', split])


def main():
    assert not JOURNAL.exists()
    assert not (OUT / 'pipeline-plan.json').exists()
    assert not method.PLAN.exists()
    inspection = method.read(method.TOKENIZER_INSPECTION)
    assert inspection['complete'] is True
    assert inspection['artifacts_sha256'][str(RUNNER.relative_to(method.ROOT))] == method.sha(RUNNER)
    parser_check = method.read(OUT / 'parser-verification-final.json')
    assert parser_check['passed'] is True
    assert parser_check['runner_sha256'] == method.sha(RUNNER)
    assert method.read(OUT / 'native-tokenizer-verification.json')['passed'] is True
    artifacts = [Path(__file__), RUNNER, method.TOKENIZER_INSPECTION,
        method.LAB / 'prepare_ministral_reasoning_v5.py', OUT / 'change-scope.json',
        OUT / 'native-tokenizer-verification.json', OUT / 'parser-verification-final.json',
        method.DISCOVERY / 'download-plan.json', method.DISCOVERY / 'download-completion.json',
        method.RECOVERY / 'completion.json', method.RECOVERY / 'protocol.json',
        method.RECOVERY / 'tensor-verification.json', method.LAB / 'verify_ministral_checkpoint_v1.py',
        method.LAB / 'replay_frozen_candidates.py',
        method.ROOT / '_scripts/score_semantic_classification.py',
        method.LAB / 'ministral_mmap_loader_v2.py', method.LAB / 'ministral_uncached_loader_v1.py',
        method.MAPPED / 'completion.json', method.MAPPED / 'tensor-byte-verification.json',
        EVIDENCE / 'confirmatory-sample.json', EVIDENCE / 'confirmatory-labels.json',
        EVIDENCE / 'evaluation-protocol-v2.json']
    write_new_json(OUT / 'pipeline-plan.json', {
        'frozen_at': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Follow independently verified public checkpoint and native strict text loading after stale-index rejection; no new download, deployment, installation, or independent sample selection',
        'steps': ['verify the completed native text checkpoint receipt', 'verify and freeze method',
                  'six resource samples', 'production replay and resource verification',
                  'original133 development run and score', 'production replay and verification',
                  'only if more than96 correct: same-method old90 and production scoring/replay'],
        'download_wait_maximum_seconds': 0,
        'new_independent_samples_selected': False, 'candidate_installed': False,
        'artifacts_sha256': {str(path.relative_to(method.ROOT)): method.sha(path) for path in artifacts},
    })
    result = {'experiment_finished': False, 'pipeline_complete': False,
              'candidate_installed': False, 'new_independent_samples_selected': False,
              'archive_content_uploaded': False, 'old_labels_changed': False}
    try:
        mapped = method.read(method.MAPPED / 'completion.json')
        assert mapped['complete'] is True and mapped['supervisor']['exit_code'] == 0
        assert mapped['supervisor']['watchdog_stop'] is None
        event('checking-verified-local-checkpoint')
        downloaded = method.read(method.RECOVERY / 'completion.json')
        assert downloaded['native_text_model_loaded_strictly'] is True
        assert downloaded['complete'] is True
        assert downloaded['supervisor']['exit_code'] == 0
        assert downloaded['supervisor']['watchdog_stop'] is None
        command('method-freeze', [RUNNER, 'prepare'])
        command('probe-inference', [RUNNER, 'run', '--split', 'probe'])
        replay_and_verify('probe')
        command('validation-inference', [RUNNER, 'run', '--split', 'validation'], allow_failure=True)
        command('validation-scoring', [RUNNER, 'score-validation'])
        validation = method.read(OUT / 'validation-result.json')
        result['validation'] = {key: validation[key] for key in
            ('complete', 'sample_size', 'valid_predictions', 'correct', 'predeclared_expansion_gate_passed')}
        if not validation['complete']:
            raise RuntimeError('incomplete validation; preserved full133 denominator; no expansion')
        replay_and_verify('validation')
        if not validation['predeclared_expansion_gate_passed']:
            result.update(experiment_finished=True, pipeline_complete=True, old90_run=False,
                          decision='Do not expand or install: original133 did not strictly exceed96 correct.')
        else:
            command('development-inference', [RUNNER, 'run', '--split', 'development'], allow_failure=True)
            command('development-scoring', [method.ROOT / '_scripts/score_semantic_classification.py',
                '--sample', EVIDENCE / 'confirmatory-sample.json',
                '--labels', EVIDENCE / 'confirmatory-labels.json',
                '--predictions', OUT / 'development-predictions.jsonl',
                '--output', OUT / 'development-result.json'])
            development = method.read(OUT / 'development-result.json')
            result['old_development'] = {key: development[key] for key in
                ('complete', 'sample_size', 'valid_predictions', 'correct', 'accuracy', 'threshold_met')}
            result['old90_run'] = True
            if not development['complete']:
                raise RuntimeError('incomplete old90; preserved full denominator; no installation')
            replay_and_verify('development')
            result.update(experiment_finished=True, pipeline_complete=True,
                decision='Development experiment complete; inspect the result before any next method or independent evaluation. Never auto-install.')
        result['protocol_sha256'] = method.sha(method.PLAN)
    except Exception as exc:
        result['stop'] = type(exc).__name__ + ': ' + str(exc)
    check_launch()
    write_new_json(OUT / 'pipeline-completion.json', result)
    event('pipeline-finished', **result)
    return 0 if result['pipeline_complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
