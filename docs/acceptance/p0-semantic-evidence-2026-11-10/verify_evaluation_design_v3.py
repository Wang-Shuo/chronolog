"""Check all180 quotas and equal-product scoring without selecting any card."""
import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).resolve().parent
OUT = EVIDENCE / "independent-evaluation-design-v3"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score_counts(strata, correct):
    assert len(strata) == len(correct) == 90
    assert all(0 <= c <= s["sample_quota"] for s, c in zip(strata, correct))
    raw = Fraction(sum(correct), 180)
    balanced = sum((Fraction(c, s["sample_quota"]) for s, c in zip(strata, correct)), Fraction()) / 90
    return {"raw": str(raw), "balanced": str(balanced), "correct": sum(correct),
            "pass": raw >= Fraction(9, 10) and balanced >= Fraction(9, 10)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    protocol = read(EVIDENCE / "evaluation-protocol-v3.json")
    previous = read(EVIDENCE / "evaluation-protocol-v2.json")
    for path, digest in protocol["input_artifacts_sha256"].items():
        assert sha(ROOT / path) == digest, path
    allocation_path = ROOT / protocol["allocation_path"]
    assert sha(allocation_path) == protocol["allocation_sha256"]
    allocation = read(allocation_path)
    assert not allocation["selected_card_ids"] and not allocation["card_selection_hashes_computed"]
    assert not protocol["new_holdout_selected"] and not protocol["classifier_frozen"] and not protocol["selection_allowed_now"]
    for key in ["population", "exclusions", "strata", "seed", "planned_sample_size", "prediction", "label_view", "label_rule", "numeric_target", "failure_policy"]:
        assert protocol[key] == previous[key], key
    assert protocol["planned_sample_size"] == 180 and protocol["raw_correct_required"] == 162
    assert protocol["numeric_target"] == protocol["balanced_accuracy_target"] == 0.9
    excluded = set(read(ROOT / protocol["exclusion_snapshot"])["card_ids"])
    original = read(ROOT / "_pipeline/p0-20261110/before-cards.json")
    by_product = defaultdict(list)
    for row in original:
        if row["kind"] != "digest":
            by_product[row["product"]].append((row["date"], row["card_id"]))
    counts = {}
    for product, rows in by_product.items():
        ordered = sorted(rows)
        mid = len(ordered) // 2
        for period, group in [("earlier", ordered[:mid]), ("later", ordered[mid:])]:
            counts[(product, period)] = (len(group), sum(cid not in excluded for _, cid in group))
    strata = allocation["strata"]
    assert len(strata) == len(counts) == 90 and len(by_product) == 45
    assert {(s["product"], s["period"]): (s["population_count"], s["eligible_count"]) for s in strata} == counts
    candidates = sorted([key for key, (_, n) in counts.items() if n >= 3],
                        key=lambda key: hashlib.sha256((protocol["quota_seed"] + "|" + "|".join(key)).encode()).hexdigest())
    selected_strata = []
    for key in candidates:
        if key[0] not in {other[0] for other in selected_strata}:
            selected_strata.append(key)
        if len(selected_strata) == 2:
            break
    assert set(selected_strata) == {(r["product"], r["period"]) for r in allocation["extra_quota_strata"]}
    product_weights = defaultdict(Fraction)
    total_weight = Fraction()
    for row in strata:
        key = row["product"], row["period"]
        expected = min(2, row["eligible_count"]) + int(key in selected_strata)
        assert row["sample_quota"] == expected and 1 <= expected <= row["eligible_count"]
        weight = Fraction(row["estimation_weight_per_record"]) * expected
        assert weight == Fraction(row["estimation_weight_per_stratum"]) == Fraction(1, 90)
        product_weights[row["product"]] += weight
        total_weight += weight
    assert total_weight == 1 and all(w == Fraction(1, 45) for w in product_weights.values())
    assert sum(s["sample_quota"] for s in strata) == 180
    quotas = [s["sample_quota"] for s in strata]
    regular = [i for i, q in enumerate(quotas) if q == 2]
    sparse = [i for i, q in enumerate(quotas) if q == 1]
    extra = [i for i, q in enumerate(quotas) if q == 3]
    assert len(sparse) == len(extra) == 2
    raw_only = quotas.copy()
    for i in [*sparse, *regular[:8]]:
        raw_only[i] = 0
    balanced_only = quotas.copy()
    for i in [*extra, *regular[:7]]:
        balanced_only[i] = 0
    examples = {"all_correct": score_counts(strata, quotas), "all_incorrect": score_counts(strata, [0] * 90),
                "raw90_but_balanced_below90": score_counts(strata, raw_only),
                "balanced90_but_raw_below90": score_counts(strata, balanced_only)}
    assert examples["all_correct"]["pass"]
    assert all(not examples[key]["pass"] for key in ["all_incorrect", "raw90_but_balanced_below90", "balanced90_but_raw_below90"])
    result = {"verified": True, "verifier_sha256": sha(Path(__file__)),
              "protocol_sha256": sha(EVIDENCE / "evaluation-protocol-v3.json"), "allocation_sha256": sha(allocation_path),
              "products": 45, "strata": 90, "planned_sample_size": 180,
              "quota_histogram": {str(q): quotas.count(q) for q in sorted(set(quotas))},
              "all_strata_have_sufficient_eligible_records": True,
              "source_population_unchanged_from_v2": True, "within_stratum_sampling_seed_unchanged": True,
              "all_product_weights": "1/45", "all_stratum_weights": "1/90", "total_weight": "1",
              "both90_percent_gates_verified_with_exact_rational_arithmetic": True,
              "arithmetic_examples_only_not_model_results": examples,
              "card_selection_hashes_computed": False, "new_holdout_selected": False,
              "selection_allowed_now": False, "P0_accuracy_requirement_met": False,
              "interpretation": "Preselection design feasibility only. No prediction, new sample, accuracy result or classifier acceptance."}
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        assert (OUT / "verification.json").read_text() == payload
    else:
        with (OUT / "verification.json").open("x") as stream:
            stream.write(payload)
    print(payload)


if __name__ == "__main__":
    main()
