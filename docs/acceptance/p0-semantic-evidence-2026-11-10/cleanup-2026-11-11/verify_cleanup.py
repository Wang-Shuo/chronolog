"""Read-only closeout verification; does not restore models or select samples."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
EVIDENCE = OUT.parent
sys.path.insert(0, str(ROOT))
from _scripts.operations import code_snapshot
from _scripts.transaction import snapshot


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def verify():
    records = read(OUT / 'experiment-records-manifest.json')
    archive = OUT / records['archive']
    assert sha(archive) == records['archive_sha256']
    verified = {}
    training = None
    with tarfile.open(archive, 'r|gz') as tf:
        for member in tf:
            assert member.name in records['files']
            if member.islnk():
                actual = verified[member.linkname]
            else:
                assert member.isfile()
                with tf.extractfile(member) as handle:
                    data = handle.read()
                actual = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
                if member.name == '_pipeline/semantic-lab/expanded-training-v1/manifest.json':
                    training = json.loads(data)
            assert actual == records['files'][member.name]
            verified[member.name] = actual
    assert verified == records['files'] and training is not None

    models = read(OUT / 'model-inventory.json')
    metadata = OUT / 'model-metadata.tar.gz'
    assert sha(metadata) == models['metadata_archive_sha256']
    expected = {row['path']: row['sha256'] for row in models['files'] if 'sha256' in row}
    with tarfile.open(metadata, 'r:gz') as tf:
        assert set(tf.getnames()) == set(expected)
        for name, digest in expected.items():
            assert hashlib.sha256(tf.extractfile(name).read()).hexdigest() == digest

    history = EVIDENCE / 'training-label-audit-v2'
    evidence_manifest = read(history / 'evidence-manifest.json')
    for name, digest in evidence_manifest['files_sha256'].items():
        assert sha(history / name) == digest
    for name, digest in evidence_manifest['references_sha256'].items():
        actual = verified[name]['sha256'] if name in verified else sha(ROOT / name)
        assert actual == digest
    assert read(OUT / 'pre-cleanup-audit.log')['verified'] is True

    audit_status = read(OUT / 'final-training-audit-status.json')
    audit = OUT / 'final-training-audit'
    for name, digest in audit_status['files_sha256'].items():
        assert sha(audit / name) == digest
        assert verified['_pipeline/semantic-lab/training-label-audit-full-v2/' + name]['sha256'] == digest
    views = read(audit / 'source-view.json')
    protocol = read(audit / 'protocol.json')
    assert len(views) == 561
    assert [row['card_id'] for row in views] == protocol['selected_card_ids']
    judgments = read(audit / 'inherited-judgments.json')
    assert len(judgments) == 88
    for path in sorted(audit.glob('judgments-*.json')):
        judgments += read(path)
    assert [row['index'] for row in judgments] == list(range(252))
    assert sum(row['status'] != 'clear' for row in judgments) == 34
    assert all(row['proposed_theme'] in training['label_mapping'] and row['reason'].strip()
               and row['status'] in ('clear', 'needs-independent-adjudication') for row in judgments)
    assert not audit_status['used_for_training'] and not audit_status['new_independent_sample_selected']

    build = read(history / 'build-r13-verification.json')
    assert code_snapshot(ROOT) == build['code_sha256']
    vault = snapshot(ROOT)
    vault_sha = hashlib.sha256(json.dumps(vault, sort_keys=True).encode()).hexdigest()
    assert vault_sha == build['vault_snapshot_sha256']
    assert len(vault) == 32737
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    removed = []
    for report in ('model-cleanup.json', 'artifact-cleanup.json'):
        removed.extend(read(OUT / report)['removed_directories'])
    assert all(not (ROOT / name).exists() for name in removed)
    tests = (OUT / 'tests-after-cleanup.log').read_text()
    assert re.search(r'\b786 passed in [\d.]+s', tests)
    return {
        'verified': True,
        'verifier_sha256': sha(Path(__file__)),
        'experiment_archive_sha256': records['archive_sha256'],
        'archived_records_verified': len(verified),
        'model_metadata_files_verified': len(expected),
        'historical_evidence_files_verified': len(evidence_manifest['files_sha256']),
        'historical_input_references_verified': len(evidence_manifest['references_sha256']),
        'final_training_reviewed': len(judgments), 'final_training_total': len(views),
        'final_training_remaining': len(views) - len(judgments), 'ambiguous_judgments': 34,
        'production_code_matches_tested_r13': True,
        'vault_snapshot_sha256': vault_sha, 'vault_file_count': len(vault),
        'removed_directories_verified': len(removed), 'full_tests_passed': 786,
        'candidate_installed': False, 'new_independent_sample_selected': False,
        'model_retrained': False, 'p0_90_percent_quality_gate_passed': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    if args.check:
        assert read(OUT / 'verification.json') == result
    print(json.dumps(result, ensure_ascii=False, indent=2))
