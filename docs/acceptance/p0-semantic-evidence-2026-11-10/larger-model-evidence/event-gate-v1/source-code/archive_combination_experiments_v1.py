"""Verify and preserve the completed combination experiments without changing product data."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / '_pipeline/semantic-lab'
ARCHIVE = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10/larger-model-evidence'
sys.path.insert(0, str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.run_layerwise_classification import output_batches
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def verify(folder, split, expected_count):
    target = LAB / folder / (split + '.jsonl')
    manifest = read(target.with_suffix('.manifest.json'))
    completion = read(target.with_suffix('.completion.json'))
    bundle = bundle_from_run(manifest, output_batches(target), ROOT,
                             load_theme_vocabulary(ROOT / '_scripts/themes.yaml'),
                             completion=completion)
    assert len(bundle['predictions']) == expected_count
    application = read(LAB / folder / (split + '-application.json'))
    assert application['exact_output_replay'] is True
    assert application['source_fingerprints_preserved'] is True
    assert application['editorial_reviews_supplied'] == 0
    assert application['production_bundle_installed'] is False
    assert application['application_report']['reviewed_overrides'] == 0
    assert application['selected_inputs'] == expected_count
    assert completion['supervisor'] == read(target.with_suffix('.supervisor.json'))
    return bundle


def archive(folder, scripts, conclusion):
    source = LAB / folder
    destination = ARCHIVE / folder
    assert not destination.exists(), 'refusing to overwrite an archive'
    protocol = read(source / 'protocol.json')
    for name, digest in protocol['artifacts_sha256'].items():
        assert sha(ROOT / name) == digest, name
    conclusion['protocol_sha256'] = sha(source / 'protocol.json')
    conclusion['recorded_at'] = datetime.now(timezone.utc).isoformat()
    write_new_json(source / 'conclusion.json', conclusion)
    destination.mkdir()
    source_hashes, archived_hashes = {}, {}
    for path in sorted(source.iterdir()):
        assert path.is_file()
        copy = destination / path.name
        shutil.copy2(path, copy)
        digest = sha(path)
        assert sha(copy) == digest
        source_hashes[str(path.relative_to(ROOT))] = digest
        archived_hashes[str(copy.relative_to(ROOT))] = digest
    code = destination / 'source-code'
    code.mkdir()
    for path in scripts + [Path(__file__)]:
        copy = code / path.name
        shutil.copy2(path, copy)
        digest = sha(path)
        assert sha(copy) == digest
        source_hashes[str(path.relative_to(ROOT))] = digest
        archived_hashes[str(copy.relative_to(ROOT))] = digest
    write_new_json(destination / 'evidence-manifest.json', {
        'experiment_finished': True,
        'quality_target_met': False,
        'candidate_installed': False,
        'source_files_sha256': source_hashes,
        'archived_files_sha256': archived_hashes,
        'protocol_dependencies_sha256': protocol['artifacts_sha256'],
        'copied_files_verified': len(archived_hashes),
    })
    print(json.dumps({'archived': folder, 'verified_files': len(archived_hashes)}))


def main():
    assert not (ROOT / '_scripts/semantic_candidates.json').exists()
    source = LAB / 'observation-ensemble-v1'
    validation = read(source / 'validation-result.json')
    development = read(source / 'development-result.json')
    assert validation['selected_weight'] == 0.25
    assert [r['correct'] for r in validation['results']] == [94, 96, 94, 94, 95]
    assert validation['selected_correct'] == 96
    assert validation['predeclared_expansion_gate_passed'] is True
    assert development['complete'] is True and development['correct'] == 74
    assert development['threshold_met'] is False
    verify('observation-ensemble-v1', 'validation', 133)
    verify('observation-ensemble-v1', 'development', 90)
    common = {
        'experiment_finished': True,
        'original_frozen_result_unchanged': {'correct': 28, 'total': 90},
        'old_labels_changed': False,
        'new_independent_samples_selected': False,
        'candidate_installed': False,
        'all_final_completion_receipts_valid': True,
        'all_production_application_replays_passed': True,
        'editorial_reviews_supplied': 0,
        'all_complete_sources_preserved': True,
        'limitation': 'Previously known development records and agent-assisted labels; no independent quality acceptance. Global mixture weights were selected only using original133, but constituent old90 scores were already known.',
    }
    archive('observation-ensemble-v1', [LAB / 'observation_ensemble_v1.py',
            LAB / 'combine_precision_predictions_v1.py', LAB / 'replay_frozen_candidates.py'], {
        **common,
        'method': 'Fixed global probability mixture: original3 classifier 37.5%, original4 classifier 37.5%, fact-observation-v3 classifier 25%.',
        'validation': {'sample_size': 133, 'correct': 96, 'agreement': 96/133,
                       'expansion_minimum_exclusive': 95, 'gate_passed': True},
        'old_development': {'sample_size': 90, 'correct': 74, 'agreement': 74/90,
                            'previous_best_correct': 73, 'improved': True,
                            'target': 0.9, 'target_met': False},
        'decision': 'Preserve as the new best development result; do not install or select new independent samples because the target is still unmet.',
    })
    source = LAB / 'event-gate-v1'
    result = read(source / 'validation-result.json')
    assert result['complete'] is True and result['correct'] == 95
    assert len(result['changed_card_ids']) == 2
    assert result['predeclared_expansion_gate_passed'] is False
    assert not (source / 'development.jsonl').exists()
    verify('event-gate-v1', 'validation', 133)
    archive('event-gate-v1', [LAB / 'event_gate_v1.py', LAB / 'fact_observation_v3.py',
            LAB / 'combine_precision_predictions_v1.py', LAB / 'replay_frozen_candidates.py'], {
        **common,
        'method': 'Force skip only for valid source-only event=none observations; otherwise retain observation-ensemble-v1.',
        'validation': {'sample_size': 133, 'correct': 95, 'agreement': 95/133,
                       'previous_best_correct': 96, 'changed_predictions': 2,
                       'expansion_minimum_exclusive': 96, 'gate_passed': False},
        'old90_run': False,
        'best_development_result_unchanged': {'correct': 74, 'total': 90},
        'decision': 'Reject this hard event gate. Preserve every output; do not extend to old90, install the candidate, or select independent samples.',
    })


if __name__ == '__main__':
    main()
