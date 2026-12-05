"""Predeclare full180 coverage with sparse-stratum quotas; never select cards."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).resolve().parent
OUT = EVIDENCE / "independent-evaluation-design-v3"
PROTOCOL = EVIDENCE / "evaluation-protocol-v3.json"
SOURCE = EVIDENCE / "official-source-readiness-evidence-v1/official-source-readiness-v3"
QUOTA_SEED = "p0-semantic-180-sparse-strata-quota-allocation-20261111-v3"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    assert not OUT.exists() and not PROTOCOL.exists()
    previous = read(EVIDENCE / "evaluation-protocol-v2.json")
    source = read(SOURCE / "result.json")
    proof = read(SOURCE / "verification.json")
    assert source["complete"] and proof["verified"]
    assert source["new_ordinary_candidates"] == 0 and proof["maximum_under_original_per_stratum_quotas"] == 178
    assert all(r["changed_parsed_bodies"] == 0 for r in proof["historical_raw_body_checks"])
    assert not source["new_independent_sample_selected"] and not source["original_evaluation_protocol_changed"]
    source_plan = read(SOURCE / "protocol.json")
    for name, digest in source_plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    strata = [{"product": s["product"], "period": s["period"], "population_count": s["original_count"],
               "eligible_count": s["eligible_count"], "sample_quota": min(2, s["eligible_count"])}
              for s in source["original_population_strata"]]
    assert len(strata) == 90 and len({s["product"] for s in strata}) == 45
    assert all(s["eligible_count"] >= 1 for s in strata)
    assert sum(s["sample_quota"] for s in strata) == 178
    # Only stratum metadata is hashed here. No card ID enters a selection hash.
    eligible_for_extra = [s for s in strata if s["eligible_count"] >= 3]
    ranked = sorted(eligible_for_extra, key=lambda s: hashlib.sha256(
        (QUOTA_SEED + "|" + s["product"] + "|" + s["period"]).encode()).hexdigest())
    extra = []
    for row in ranked:
        if row["product"] in {s["product"] for s in extra}:
            continue
        row["sample_quota"] += 1
        extra.append(row)
        if len(extra) == 2:
            break
    assert len(extra) == 2 and sum(s["sample_quota"] for s in strata) == 180
    assert all(1 <= s["sample_quota"] <= s["eligible_count"] for s in strata)
    for row in strata:
        row["estimation_weight_per_stratum"] = "1/90"
        row["estimation_weight_per_record"] = str(Fraction(1, 90 * row["sample_quota"]))
        row["census_of_current_eligible_stratum"] = row["sample_quota"] == row["eligible_count"]
    OUT.mkdir()
    allocation = {"status": "quota allocation only; no card selection",
                  "quota_seed": QUOTA_SEED, "strata": strata,
                  "extra_quota_strata": [{k: r[k] for k in ["product", "period", "eligible_count", "sample_quota"]} for r in extra],
                  "sample_size": 180, "products": 45, "stratum_count": 90,
                  "sparse_strata": [{k: r[k] for k in ["product", "period", "eligible_count", "sample_quota"]}
                                    for r in strata if r["sample_quota"] == 1],
                  "card_selection_hashes_computed": False, "selected_card_ids": [],
                  "population_sha256": sha(ROOT / "_pipeline/p0-20261110/before-cards.json"),
                  "current_exclusion_snapshot_sha256": sha(SOURCE / "current-exclusion-ids.json"),
                  "current_development_registry_sha256": sha(EVIDENCE / "development-exclusions-v2.json")}
    write(OUT / "allocation.json", allocation)
    revised = {**previous,
        "version": 3,
        "status": "predeclared quota revision; final classifier/population/exclusions not frozen and no new holdout selected",
        "supersedes_unselected_design": "v2 remains unchanged as historical evidence; its180-case quotas were infeasible before any new selection or labeling",
        "revision_reason": "DeepSeek API/later and Granola/later each have one eligible record. A fresh read of both official endpoints found no new releases or changed parsed bodies. Preserve180 observations, all45 products, all90 product/period strata and the90% quality target.",
        "population": previous["population"],
        "exclusion_snapshot": str((SOURCE / "current-exclusion-ids.json").relative_to(ROOT)),
        "quota_allocation": "Start with min(2,eligible_count) in every stratum. Require at least one record in every stratum. Allocate the two remaining slots to strata with at least3 eligible records, in ascending SHA256(quota_seed|product|period), with at most one extra slot per product. No source content, labels, category scores or card-selection hashes enter allocation.",
        "quota_seed": QUOTA_SEED,
        "allocation_path": str((OUT / "allocation.json").relative_to(ROOT)),
        "allocation_sha256": sha(OUT / "allocation.json"),
        "selection": "After final classifier/input cleaning/taxonomy/model/application path, population and exclusions are frozen, select exactly each predeclared stratum quota using the unchanged v2 within-stratum seed and ascending SHA256(seed|card_id). Do not compute those hashes before the freeze gate. If any frozen count or fingerprint differs, stop and reconcile the still-unselected design before inspecting records.",
        "seed": previous["seed"],
        "freeze_before_selection": [*previous["freeze_before_selection"], "The full90-stratum quota allocation and both scoring formulas; all current eligibility counts must be reproduced"],
        "scoring": "Exact single-label agreement; missing, invalid, unresolved and failed predictions count as incorrect. Raw accuracy=correct/180. Equal-product/period accuracy=sum(correct_h/quota_h for all90 strata)/90. Require BOTH raw accuracy>=0.90 and equal-product/period accuracy>=0.90. Do not remove sparse strata, retired cases, failures or unreviewed cases from either denominator.",
        "numeric_target": 0.9,
        "raw_correct_required": 162,
        "balanced_accuracy_target": 0.9,
        "uncertainty": "Report the raw180 proportion and its descriptive Wilson binomial interval, plus all90 per-stratum numerators/denominators and the equal-product/period estimate. Report a design-based standard error using stratified finite-population correction where estimable; a census stratum contributes no sampling variance. State that the raw binomial interval is not a confidence interval for the weighted estimate or a card-count-weighted census.",
        "interpretation": "Unequal quotas retain the v2 equal-product/period estimand through1/90 stratum weights. The raw180 pass condition is retained as an additional gate. This is a preselection design change without sample inspection, not post-score resampling or a reduced quality threshold. Agent-assisted labels are not independent human signoff. Neither development results nor passing numeric gates alone complete the entire P0.",
        "failure_policy": previous["failure_policy"],
        "new_holdout_selected": False,
        "classifier_frozen": False,
        "selection_allowed_now": False,
        "input_artifacts_sha256": {
            str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), EVIDENCE / "evaluation-protocol-v2.json",
                ROOT / "_pipeline/p0-20261110/before-cards.json", EVIDENCE / "development-exclusions-v2.json",
                SOURCE / "result.json", SOURCE / "verification.json", SOURCE / "protocol.json", SOURCE / "current-exclusion-ids.json"]},
    }
    write(PROTOCOL, revised)
    print(json.dumps({"protocol_version": 3, "planned_sample_size": 180, "products": 45, "strata": 90,
                      "sparse_strata": allocation["sparse_strata"], "extra_quota_strata": allocation["extra_quota_strata"],
                      "raw_correct_required": 162, "balanced_accuracy_required": 0.9,
                      "new_holdout_selected": False, "selection_allowed_now": False}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
