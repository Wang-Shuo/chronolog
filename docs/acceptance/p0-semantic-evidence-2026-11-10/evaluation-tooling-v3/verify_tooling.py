"""Recheck tooling compatibility, application fidelity and archive integrity."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
EVIDENCE = OUT.parent
sys.path.insert(0, str(ROOT))

from _scripts.extract import load_theme_vocabulary
from _scripts.operations import code_snapshot
from _scripts.score_semantic_classification import score
from _scripts.semantic_evaluation import replay_run
from _scripts.semantic_model import write_new_json
from _scripts.transaction import snapshot


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    themes = load_theme_vocabulary(ROOT / '_scripts/themes.yaml')
    old_script = EVIDENCE / 'completion-scoring-v1/score_semantic_classification.py'
    spec = importlib.util.spec_from_file_location('prior_score', old_script)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    lab = ROOT / '_pipeline/semantic-lab/observation-ensemble-v1'
    sample = read(EVIDENCE / 'confirmatory-sample.json')
    labels = read(EVIDENCE / 'confirmatory-labels.json')
    manifest = read(lab / 'development.manifest.json')
    batches = [json.loads(line) for line in (lab / 'development.jsonl').read_text().splitlines() if line.strip()]
    completion = read(lab / 'development.completion.json')
    previous = old.score(sample, labels, manifest, batches, themes, completion=completion)
    current = score(sample, labels, manifest, batches, themes, completion=completion)
    assert previous == current and current['complete'] and current['correct'] == 74 and current['sample_size'] == 90
    compatibility = read(OUT / 'legacy-compatibility.json')
    for path, digest in compatibility['artifacts_sha256'].items():
        assert sha(ROOT / path) == digest
    original = {c['card_id']: c for c in read(ROOT / '_pipeline/p0-20261110/before-cards.json')}
    releases = read(ROOT / '_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json')['releases']
    for split in ('validation', 'development'):
        manifest = read(lab / (split + '.manifest.json'))
        batches = [json.loads(line) for line in (lab / (split + '.jsonl')).read_text().splitlines() if line.strip()]
        completion = read(lab / (split + '.completion.json'))
        sample = {'scope': 'Previously viewed development records only; not a new independent sample.',
                  'cases': [{'card': original[row['card_id']]} for row in manifest['inputs']]}
        assert replay_run(sample, releases, manifest, batches, themes, ROOT, completion) == read(OUT / (split + '-replay.json'))
    vault = snapshot(ROOT)
    vault_sha = hashlib.sha256(json.dumps(vault, sort_keys=True).encode()).hexdigest()
    build = read(EVIDENCE / 'build-r11-verification.json')
    assert vault_sha == build['vault_snapshot_sha256']
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    code = code_snapshot(ROOT)
    previous_tested = read(EVIDENCE / 'completion-scoring-v1/verification.json')
    prior_code = {**build['code_sha256'], **{key: previous_tested['artifacts_sha256'][key]
                  for key in previous_tested['changed_code_after_r11_build']}}
    changed = sorted(key for key, digest in code.items() if prior_code.get(key) != digest)
    expected_changes = sorted(['_scripts/replay_semantic_classification.py',
                               '_scripts/score_semantic_classification.py',
                               '_scripts/semantic_evaluation.py', 'tests/test_semantic_evaluation.py'])
    assert changed == expected_changes and set(prior_code) <= set(code)
    assert '74 passed in 6.55s' in (OUT / 'targeted-tests.log').read_text()
    assert '786 passed in 95.06s' in (OUT / 'full-tests.log').read_text()
    proof = {'verified': True, 'verifier_sha256': sha(Path(__file__)),
             'archive_identical_to_r11_build': True, 'vault_file_count': len(vault), 'vault_snapshot_sha256': vault_sha,
             'legacy_development_score_unchanged': '74/90', 'known_development_replay_counts': [133, 90],
             'changed_source_since_762_tested_snapshot': changed,
             'current_code_sha256': code, 'targeted_tests_passed': 74, 'full_tests_passed': 786,
             'candidate_installed': False, 'new_inference': False, 'new_holdout_selected': False,
             'scope': 'Tooling and archive-integrity verification only; no independent quality result or P0 approval.'}
    if args.check:
        assert read(OUT / 'verification.json') == proof
        archive = read(OUT / 'evidence-manifest.json')
        for path, digest in archive['files_sha256'].items():
            assert sha(OUT / path) == digest
        for path, info in archive['source_copies'].items():
            assert sha(ROOT / path) == info['sha256'] == sha(OUT / info['copy'])
    else:
        write_new_json(OUT / 'verification.json', proof)
    print(json.dumps({key: value for key, value in proof.items() if key != 'current_code_sha256'}, indent=2))


if __name__ == '__main__':
    main()
