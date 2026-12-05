"""Independently recompute saved offset predictions and convex stationarity."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "_pipeline/semantic-lab"
OUT = LAB / "offset-calibration-v1"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    plan = read(OUT / "protocol.json")
    completion = read(OUT / "completion.json")
    assert completion["complete"] and completion["protocol_sha256"] == sha(OUT / "protocol.json")
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    for name, digest in completion["output_artifacts_sha256"].items():
        assert sha(OUT / name) == digest, name
    manifest = read(LAB / "classifier-features-v3/manifest.json")
    rows = manifest["training_inputs"]
    by_id = {row["card_id"]: i for i, row in enumerate(rows)}
    logits = np.load(LAB / "classifier-features-v3/features.npz")["logits"][:730].astype(np.float64)
    names = plan["label_order"]
    target = np.array([names.index(row["theme"]) for row in rows])
    flags = set(read(LAB / "final-mlp-lora-v1/training-manifest.json")["preclassified_skip_ids"])
    train = [by_id[cid] for cid in plan["training_ids"]]
    valid = [by_id[cid] for cid in plan["validation_ids"]]
    assert not set(train) & set(valid)
    assert not {rows[i]["group"] for i in train} & {rows[i]["group"] for i in valid}
    assert len(train) == 597 and len(valid) == 133
    excluded = set(read(ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10/independent-evaluation-readiness-v1/exclusion-ids.json")["card_ids"])
    archive_ids = {row["card_id"] for row in rows if row["kind"] != "synthetic"}
    assert archive_ids <= excluded
    group_folds = defaultdict(set)
    for cid, fold in plan["folds"].items():
        group = rows[by_id[cid]]["group"]
        expected = int(hashlib.sha256((plan["fold_seed"] + "|" + group).encode()).hexdigest(), 16) % 5
        assert fold == expected
        group_folds[group].add(fold)
    assert all(len(values) == 1 for values in group_folds.values())
    gradients = []

    def check_optimum(indices, offsets, regularization):
        scores = logits[indices] + offsets
        probabilities = np.exp(scores - np.max(scores, axis=1)[:, None])
        probabilities /= probabilities.sum(axis=1)[:, None]
        labels = np.eye(31)[target[indices]]
        gradient = np.mean(probabilities - labels, axis=0) + regularization * offsets
        residual = float(np.max(np.abs(gradient)))
        assert residual <= 1e-9
        gradients.append(residual)

    def guess(indices, offsets):
        values = np.argmax(logits[indices] + offsets, axis=1)
        return {rows[i]["card_id"]: "skip" if rows[i]["card_id"] in flags else names[int(value)]
                for i, value in zip(indices, values)}

    cv = read(OUT / "cross-validation.json")
    prediction_checks = 0
    for configuration in cv["configurations"]:
        recomputed = {}
        fold_correct = 0
        for fold in configuration["folds"]:
            held = [by_id[cid] for cid, number in plan["folds"].items() if number == fold["fold"]]
            fit = [i for i in train if i not in held and rows[i]["card_id"] not in flags]
            offsets = np.array(fold["offsets"])
            assert len(fit) == fold["fit_count"] and len(held) == fold["count"]
            assert not {rows[i]["group"] for i in held} & {rows[i]["group"] for i in fit}
            if configuration["lambda"] is None:
                assert np.all(offsets == 0)
            else:
                check_optimum(fit, offsets, configuration["lambda"])
            predicted = guess(held, offsets)
            correct = sum(value == rows[by_id[cid]]["theme"] for cid, value in predicted.items())
            assert correct == fold["correct"]
            fold_correct += correct
            recomputed.update(predicted)
        saved = {row["card_id"]: row["predicted"] for row in configuration["predictions"]}
        assert len(recomputed) == 561 and recomputed == saved
        assert fold_correct == configuration["correct"]
        prediction_checks += len(recomputed)
    selected = sorted(cv["configurations"], key=lambda r: (-r["correct"], r["nll"],
                      -(float("inf") if r["lambda"] is None else r["lambda"])))[0]
    assert selected["lambda"] == cv["selected_lambda"]
    assert cv["net_gain"] == selected["correct"] - cv["configurations"][0]["correct"] == 10
    weights = read(OUT / "fitted-offsets.json")
    fit = [i for i in train if rows[i]["card_id"] not in flags]
    assert set(weights["fit_ids"]) == {rows[i]["card_id"] for i in fit}
    assert weights["lambda"] == cv["selected_lambda"]
    offsets = np.array(weights["offsets"])
    check_optimum(fit, offsets, weights["lambda"])
    predicted = guess(valid, offsets)
    assert predicted == {r["card_id"]: r["predicted"] for r in read(OUT / "validation-predictions.json")}
    assert sum(predicted[rows[i]["card_id"]] == rows[i]["theme"] for i in valid) == 79
    assert completion["validation"]["correct"] == 79 and not completion["prepare27b"]
    assert not (ROOT / "_scripts/semantic_candidates.json").exists()
    result = {
        "verified": True, "protocol_sha256": sha(OUT / "protocol.json"),
        "verifier_sha256": sha(Path(__file__)), "source_fingerprints_verified": len(plan["input_artifacts_sha256"]),
        "all_cv_predictions_recomputed": prediction_checks, "validation_predictions_recomputed": len(valid),
        "nonidentity_convex_optima_verified": len(gradients), "maximum_gradient_residual": max(gradients),
        "source_release_groups_do_not_cross_folds": True, "validation_not_in_training": True,
        "all_real_training_validation_ids_already_excluded": len(archive_ids),
        "selected_lambda": cv["selected_lambda"], "cv_net_gain": cv["net_gain"],
        "validation_correct": 79, "validation_gate_passed": False, "prepare27b": False,
        "new_holdout_selected": False, "candidate_installed": False,
    }
    with (OUT / "independent-verification.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
