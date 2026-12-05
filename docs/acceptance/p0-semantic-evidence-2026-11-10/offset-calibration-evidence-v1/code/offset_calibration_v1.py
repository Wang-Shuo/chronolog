"""Bounded cached-logit feasibility experiment; never independent acceptance.

Fit one global additive offset per public category, using only the existing597
training records. Choose regularization by source-release-group cross-validation
within those597; the existing133 validation labels never enter fitting/selection.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "_pipeline/semantic-lab"
SOURCE = LAB / "classifier-features-v3"
OUTPUT = LAB / "offset-calibration-v1"
PLAN = OUTPUT / "protocol.json"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def objective(scores, targets, bias, regularization):
    value = scores + bias
    maximum = value.max(axis=1, keepdims=True)
    exponentials = np.exp(value - maximum)
    probabilities = exponentials / exponentials.sum(axis=1, keepdims=True)
    log_partition = maximum[:, 0] + np.log(exponentials.sum(axis=1))
    nll = np.mean(log_partition - value[np.arange(len(targets)), targets])
    value = nll + 0.5 * regularization * np.dot(bias, bias)
    gradient = probabilities.mean(axis=0) - np.bincount(targets, minlength=scores.shape[1]) / len(targets)
    gradient += regularization * bias
    hessian = np.diag(probabilities.mean(axis=0)) - probabilities.T @ probabilities / len(targets)
    hessian += regularization * np.eye(scores.shape[1])
    return float(value), gradient, hessian


def fit(scores, targets, regularization):
    bias = np.zeros(scores.shape[1], dtype=np.float64)
    accepted_losses = []
    for iteration in range(100):
        loss, gradient, hessian = objective(scores, targets, bias, regularization)
        accepted_losses.append(loss)
        if np.max(np.abs(gradient)) <= 1e-9:
            return bias, {"iterations": iteration, "loss": loss,
                          "gradient_inf_norm": float(np.max(np.abs(gradient))),
                          "accepted_losses": accepted_losses}
        direction = np.linalg.solve(hessian, gradient)
        decrement = float(gradient @ direction)
        assert decrement > 0 and np.isfinite(decrement)
        step = 1.0
        for _ in range(60):
            proposed = bias - step * direction
            new_loss = objective(scores, targets, proposed, regularization)[0]
            if new_loss <= loss - 1e-4 * step * decrement:
                bias = proposed
                break
            step *= 0.5
        else:
            raise AssertionError("Newton line search failed; do not score an unconverged fit")
    raise AssertionError("Offset fit did not converge within the frozen100 steps")


def math_check():
    rng = np.random.default_rng(1729)
    scores = rng.normal(size=(17, 5))
    targets = rng.integers(0, 5, size=17)
    bias = rng.normal(size=5)
    regularization, epsilon = 0.03, 1e-5
    loss, gradient, hessian = objective(scores, targets, bias, regularization)
    numeric_gradient, numeric_hessian = [], []
    for index in range(5):
        step = np.zeros(5); step[index] = epsilon
        high = objective(scores, targets, bias + step, regularization)
        low = objective(scores, targets, bias - step, regularization)
        numeric_gradient.append((high[0] - low[0]) / (2 * epsilon))
        numeric_hessian.append((high[1] - low[1]) / (2 * epsilon))
    gradient_error = float(np.max(np.abs(gradient - numeric_gradient)))
    hessian_error = float(np.max(np.abs(hessian - np.array(numeric_hessian).T)))
    optimum, receipt = fit(scores, targets, regularization)
    assert gradient_error < 1e-8 and hessian_error < 1e-8
    assert np.allclose(np.argmax(scores, axis=1), np.argmax(scores + 13.0, axis=1))
    assert receipt["gradient_inf_norm"] <= 1e-9
    assert all(b <= a + 1e-12 for a, b in zip(receipt["accepted_losses"], receipt["accepted_losses"][1:]))
    return {"gradient_finite_difference_max_error": gradient_error,
            "hessian_finite_difference_max_error": hessian_error,
            "solver_converged": True, "optimum": optimum.tolist(), "solver": receipt}


def prepare():
    assert not OUTPUT.exists()
    manifest = read(SOURCE / "manifest.json")
    completion = read(SOURCE / "completion.json")
    assert completion["complete"] and sha(SOURCE / "features.npz") == completion["features_sha256"]
    rows = manifest["training_inputs"]
    train_ids, valid_ids = set(manifest["training_ids"]), set(manifest["validation_ids"])
    train = [r for r in rows if r["card_id"] in train_ids]
    valid = [r for r in rows if r["card_id"] in valid_ids]
    assert len(train) == 597 and len(valid) == 133 and not train_ids & valid_ids
    assert not ({r["group"] for r in train} & {r["group"] for r in valid})
    seed = "chronolog-category-offset-release-cv-v1"
    folds = {r["card_id"]: int(hashlib.sha256((seed + "|" + r["group"]).encode()).hexdigest(), 16) % 5
             for r in train if r["kind"] != "synthetic"}
    assert len(folds) == 561
    files = [Path(__file__), SOURCE / "manifest.json", SOURCE / "completion.json", SOURCE / "features.npz",
             LAB / "expanded-training-v1/manifest.json", LAB / "final-mlp-lora-v1/training-manifest.json",
             ROOT / "_scripts/themes.yaml", ROOT / "_scripts/semantic_model.py", ROOT / "_scripts/semantic_text.py"]
    OUTPUT.mkdir()
    write(PLAN, {
        "frozen_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "Cached9B feasibility screening for a lower-dimensional supervised correction; no production or independent accuracy claim",
        "hypothesis": "The prior high-dimensional supervised correction generalized poorly; one global offset per class may correct systematic choice bias with fewer fitted parameters.",
        "method": "Argmax(native31 category logits plus one learned global offset per category). No product/record-specific rules or hidden-state parameters.",
        "model": manifest["model"], "label_order": list(manifest["label_mapping"]),
        "training_ids": sorted(train_ids), "validation_ids": sorted(valid_ids),
        "folds": folds, "fold_seed": seed, "fold_count": 5,
        "synthetic_policy": "The existing36 synthetic teaching records are included in every training fold and never scored as held-out archive evidence.",
        "deterministic_non_events": "Preserve the existing source-bound preclassified skip IDs; exclude those rows from fitting but keep them in every score denominator.",
        "regularization_grid": [None, 1.0, 0.1, 0.01, 0.001, 0.0001],
        "none_means": "Identity baseline; all offsets zero, no fit",
        "optimizer": "float64 damped Newton, analytic gradient/Hessian, Armijo1e-4, max100 iterations, gradient infinity norm<=1e-9",
        "loss": "Mean cross-entropy plus0.5*lambda*sum(offset**2); no class or sample reweighting",
        "selection": "Largest pooled exact agreement across561 source-release-group held-out training records, then smallest raw NLL, then identity/stronger regularization. Never fit/select using the133 validation labels.",
        "cv_gate": {"minimum_net_gain": 8, "required_count": 561},
        "validation_gate": {"known_baseline": 79, "minimum_correct": 84, "required_count": 133},
        "expansion": "Only both gates passing permits preparing a separately frozen27B experiment. These feasibility thresholds do not replace the P0 independent90% requirement.",
        "old90": "No new old90 predictions, scoring, fitting or hyperparameter selection in this diagnostic",
        "new_holdout_selected": False, "candidate_installed": False, "old_labels_changed": False,
        "numpy_version": np.__version__, "input_artifacts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files},
        "environment_probe": "SciPy is absent; no dependency installed. The method is frozen with an explicit NumPy Newton solver before fitting.",
        "cache_limit": "Cached feature extraction reports quantized shape-related score differences despite820/820 baseline category agreement. Any successful candidate requires final native-path verification before quality claims.",
    })
    print(json.dumps({"frozen": True, "parameters": 31, "training": 597, "cv_archive_count": 561,
                      "cv_gate_net_gain": 8, "validation_gate_correct": 84, "new_holdout_selected": False}), flush=True)


def run():
    started = time.monotonic()
    plan = read(PLAN)
    assert not (OUTPUT / "completion.json").exists() and np.__version__ == plan["numpy_version"]
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    write(OUTPUT / "math-verification.json", math_check())
    manifest = read(SOURCE / "manifest.json")
    rows = manifest["training_inputs"]
    names = plan["label_order"]
    assert names == list(manifest["label_mapping"])
    logits = np.load(SOURCE / "features.npz")["logits"][:len(rows)].astype(np.float64)
    assert logits.shape == (730, 31) and np.isfinite(logits).all()
    flags = set(read(LAB / "final-mlp-lora-v1/training-manifest.json")["preclassified_skip_ids"])
    skip = names.index("skip")
    train = [i for i, r in enumerate(rows) if r["card_id"] in plan["training_ids"]]
    real = [i for i in train if rows[i]["kind"] != "synthetic"]
    target = {i: names.index(rows[i]["theme"]) for i in train}

    def predictions(indices, bias):
        chosen = np.argmax(logits[indices] + bias, axis=1)
        return [skip if rows[i]["card_id"] in flags else int(c) for i, c in zip(indices, chosen)]

    def raw_nll(indices, bias, known_targets):
        return objective(logits[indices], np.array([known_targets[i] for i in indices]), bias, 0)[0]

    configurations = []
    for regularization in plan["regularization_grid"]:
        fold_results, guessed, losses = [], {}, []
        for fold in range(plan["fold_count"]):
            held = [i for i in real if plan["folds"][rows[i]["card_id"]] == fold]
            fit_indices = [i for i in train if i not in held and rows[i]["card_id"] not in flags]
            assert held and fit_indices
            assert not ({rows[i]["group"] for i in held} & {rows[i]["group"] for i in fit_indices})
            if regularization is None:
                bias, solver = np.zeros(31), {"identity": True}
            else:
                bias, solver = fit(logits[fit_indices], np.array([target[i] for i in fit_indices]), regularization)
            values = predictions(held, bias)
            guessed.update(zip(held, values))
            loss = raw_nll(held, bias, target)
            losses.append(loss * len(held))
            fold_results.append({"fold": fold, "count": len(held), "fit_count": len(fit_indices),
                                 "correct": sum(value == target[i] for i, value in zip(held, values)),
                                 "nll": loss, "offsets": bias.tolist(), "solver": solver})
        assert set(guessed) == set(real)
        result = {"lambda": regularization, "count": len(real),
                  "correct": sum(guessed[i] == target[i] for i in real),
                  "nll": sum(losses) / len(real), "folds": fold_results,
                  "predictions": [{"card_id": rows[i]["card_id"], "expected": names[target[i]],
                                   "predicted": names[guessed[i]]} for i in real]}
        configurations.append(result)
        print(json.dumps({key: result[key] for key in ["lambda", "count", "correct", "nll"]}), flush=True)
    selected = min(configurations, key=lambda r: (-r["correct"], r["nll"],
                   -(float("inf") if r["lambda"] is None else r["lambda"])))
    baseline = configurations[0]
    cv_passed = selected["correct"] - baseline["correct"] >= plan["cv_gate"]["minimum_net_gain"]
    write(OUTPUT / "cross-validation.json", {"configurations": configurations, "selected_lambda": selected["lambda"],
          "selected_correct": selected["correct"], "baseline_correct": baseline["correct"],
          "net_gain": selected["correct"] - baseline["correct"], "gate_passed": cv_passed})
    validation = None
    if cv_passed:
        fit_indices = [i for i in train if rows[i]["card_id"] not in flags]
        bias, solver = fit(logits[fit_indices], np.array([target[i] for i in fit_indices]), selected["lambda"])
        write(OUTPUT / "fitted-offsets.json", {"lambda": selected["lambda"], "label_order": names,
              "offsets": bias.tolist(), "solver": solver, "fit_ids": [rows[i]["card_id"] for i in fit_indices]})
        valid = [i for i, row in enumerate(rows) if row["card_id"] in plan["validation_ids"]]
        guessed = predictions(valid, bias)
        write(OUTPUT / "validation-predictions.json", [{"card_id": rows[i]["card_id"], "predicted": names[value]}
              for i, value in zip(valid, guessed)])
        expected = [names.index(rows[i]["theme"]) for i in valid]
        original = predictions(valid, np.zeros(31))
        validation = {"count": len(valid), "correct": sum(a == b for a, b in zip(guessed, expected)),
                      "baseline_correct": sum(a == b for a, b in zip(original, expected)),
                      "corrected": sum(a != y and b == y for a, b, y in zip(original, guessed, expected)),
                      "regressed": sum(a == y and b != y for a, b, y in zip(original, guessed, expected))}
        assert validation["count"] == 133 and validation["baseline_correct"] == plan["validation_gate"]["known_baseline"]
        validation["gate_passed"] = validation["correct"] >= plan["validation_gate"]["minimum_correct"]
        write(OUTPUT / "validation-result.json", validation)
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    receipt = {"complete": True, "scope": plan["purpose"], "protocol_sha256": sha(PLAN),
               "elapsed_seconds": time.monotonic() - started, "cv_baseline_correct": baseline["correct"],
               "cv_selected_correct": selected["correct"], "cv_count": len(real), "cv_gate_passed": cv_passed,
               "validation": validation, "prepare27b": bool(cv_passed and validation and validation["gate_passed"]),
               "new_holdout_selected": False, "old90_scored": False, "candidate_installed": False,
               "old_labels_changed": False,
               "output_artifacts_sha256": {p.name: sha(p) for p in sorted(OUTPUT.glob("*.json"))}}
    write(OUTPUT / "completion.json", receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run"])
    arguments = parser.parse_args()
    prepare() if arguments.mode == "prepare" else run()
