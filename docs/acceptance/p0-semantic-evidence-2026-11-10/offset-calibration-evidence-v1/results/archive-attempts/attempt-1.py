"""Preserve the failed feasibility path and link already archived frozen inputs."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "_pipeline/semantic-lab"
SOURCE = LAB / "offset-calibration-v1"
EVIDENCE = ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10"
OUTPUT = EVIDENCE / "offset-calibration-evidence-v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def main():
    assert not OUTPUT.exists()
    plan = read(SOURCE / "protocol.json")
    completion = read(SOURCE / "completion.json")
    check = read(SOURCE / "independent-verification.json")
    cv = read(SOURCE / "cross-validation.json")
    assert completion["complete"] and check["verified"] and not completion["prepare27b"]
    assert completion["validation"]["correct"] == 79
    references = {
        "_pipeline/semantic-lab/classifier-features-v3/manifest.json": "final-mlp-adaptation-evidence/classifier-features-v3/manifest.json",
        "_pipeline/semantic-lab/classifier-features-v3/completion.json": "final-mlp-adaptation-evidence/classifier-features-v3/completion.json",
        "_pipeline/semantic-lab/classifier-features-v3/features.npz": "final-mlp-adaptation-evidence/classifier-features-v3/features.npz",
        "_pipeline/semantic-lab/expanded-training-v1/manifest.json": "training-expansion-evidence/expanded-training-v1/manifest.json",
        "_pipeline/semantic-lab/final-mlp-lora-v1/training-manifest.json": "final-mlp-adaptation-evidence/final-mlp-lora-v1/training-manifest.json",
    }
    reference_proofs = []
    for source, archived in references.items():
        digest = plan["input_artifacts_sha256"][source]
        assert sha(ROOT / source) == sha(EVIDENCE / archived) == digest, source
        reference_proofs.append({"source": source, "existing_archive": str((EVIDENCE / archived).relative_to(ROOT)), "sha256": digest})
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    for name, digest in completion["output_artifacts_sha256"].items():
        assert sha(SOURCE / name) == digest, name
    conclusion = {
        "result": "Do not expand the global per-category offset diagnostic to27B or old90; validation gate failed.",
        "method": "31 shared category offsets, selected entirely inside the existing597 training records by release-group cross-validation.",
        "cv_results": [{k: r[k] for k in ("lambda", "count", "correct", "nll")} for r in cv["configurations"]],
        "selected_lambda": cv["selected_lambda"], "cv_baseline_correct": 337, "cv_selected_correct": 347,
        "cv_count": 561, "validation": completion["validation"],
        "uncertainty": "A failed cached9B feasibility probe; it does not establish how this method would perform with27B or on unseen archive records.",
        "original_frozen_result": "28/90 unchanged", "best_existing_development_result": "74/90 unchanged",
        "best_existing_grouped_validation_result": "96/133 unchanged", "P0_numeric_target": 0.9,
        "native_inference_started": False, "old90_scored": False, "new_holdout_selected": False,
        "candidate_installed": False, "production_files_changed": False, "all_input_ids_previously_excluded": True,
        "independent180_design_constraint": "DeepSeek API/later and Granola/later each have only1 eligible record; original quotas remain impossible. No protocol change.",
    }
    with (SOURCE / "conclusion.json").open("x") as stream:
        json.dump(conclusion, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    OUTPUT.mkdir()
    copied = {}
    files = [(p, OUTPUT / "results" / p.name) for p in sorted(SOURCE.iterdir()) if p.is_file()]
    files += [(LAB / name, OUTPUT / "code" / name) for name in
              ["offset_calibration_v1.py", "verify_offset_calibration_v1.py", "archive_offset_calibration_v1.py"]]
    files += [(ROOT / name, OUTPUT / "production-inputs" / Path(name).name) for name in
              ["_scripts/themes.yaml", "_scripts/semantic_model.py", "_scripts/semantic_text.py"]]
    for source, target in files:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        assert sha(source) == sha(target)
        copied[str(target.relative_to(OUTPUT))] = {"source": str(source.relative_to(ROOT)), "sha256": sha(target)}
    evidence = {"complete": True, "scope": "Cached offset diagnostic and failed feasibility gate; no new model run or product installation",
                "copied_files": copied, "existing_frozen_input_archives": reference_proofs,
                "archive_file_count": len(copied), "referenced_input_count": len(reference_proofs)}
    with (OUTPUT / "evidence-manifest.json").open("x") as stream:
        json.dump(evidence, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"archived_files": len(copied), "verified_existing_input_archives": len(reference_proofs),
                      "validation_correct": 79, "validation_count": 133, "prepare27b": False}, indent=2))


if __name__ == "__main__":
    main()
