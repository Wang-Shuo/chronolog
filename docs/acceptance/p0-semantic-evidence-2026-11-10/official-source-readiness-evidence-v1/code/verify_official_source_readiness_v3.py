"""Verify source IDs/bodies and independently recompute metadata-only quotas."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "_pipeline/semantic-lab"
OUT = LAB / "official-source-readiness-v3"
EVIDENCE = ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10"
HISTORY = {
    "deepseek-api": ROOT / "_pipeline/product-expansion-20/complete-collection.json.gz",
    "granola": ROOT / "_pipeline/trending-products-2026-11-07-r1/collection.json.gz",
}


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compute_strata(rows, excluded):
    by_product = defaultdict(list)
    for row in rows:
        if row["kind"] != "digest":
            by_product[row["product"]].append((row["date"], row["card_id"]))
    result = {}
    for product, records in by_product.items():
        ordered = sorted(records)
        mid = len(ordered) // 2
        for period, half in [("earlier", ordered[:mid]), ("later", ordered[mid:])]:
            result[(product, period)] = (len(half), sum(cid not in excluded for _, cid in half))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result, plan = read(OUT / "result.json"), read(OUT / "protocol.json")
    assert result["complete"] and result["protocol_sha256"] == sha(OUT / "protocol.json")
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    baseline = read(ROOT / "_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json")["releases"]
    body_checks = []
    for product, path in HISTORY.items():
        saved = json.loads(gzip.decompress(path.read_bytes()))
        old = {r["release_id"]: r for r in saved["releases"] if r["product"] == product}
        current_path = LAB / "official-source-readiness-v2" / product / "parsed-releases.json"
        fresh = {r["release_id"]: r for r in read(current_path)["releases"]}
        archived = {r["release_id"]: r for r in baseline if r["product"] == product}
        assert old.keys() == fresh.keys() == archived.keys()
        assert all(all(old[cid][key] == archived[cid][key] for key in
                       ["product", "product_name", "date", "version", "title", "source_url", "source_type", "source_summary"])
                   for cid in old)
        equal = sum(old[cid]["body"] == fresh[cid]["body"] for cid in old)
        body_checks.append({"product": product, "historical_raw_collection": str(path.relative_to(ROOT)),
                            "historical_file_sha256": sha(path), "current_parsed_file_sha256": sha(current_path),
                            "release_count": len(old), "byte_equal_parsed_bodies": equal,
                            "changed_parsed_bodies": len(old) - equal, "historical_metadata_matches_archive": True})
    ordinary_source = ROOT / "_pipeline/p0-20261110/before-cards.json"
    original = read(ordinary_source)
    additions = read(OUT / "new-ordinary-records.json")["cards"]
    metadata = read(OUT / "proposed-population-metadata.json")["records"]
    expected_metadata = [{key: row[key] for key in ["card_id", "product", "date", "kind", "source_release"]}
                         for row in [*original, *additions]]
    assert metadata == expected_metadata
    previous = set(read(EVIDENCE / "independent-evaluation-readiness-v1/exclusion-ids.json")["card_ids"])
    registry = read(EVIDENCE / "development-exclusions-v2.json")["records"]
    excluded = previous | {r["card_id"] for r in registry}
    assert excluded == set(read(OUT / "current-exclusion-ids.json")["card_ids"])
    old_registry = read(LAB / "official-source-readiness-v1/development-exclusions-before.json")["records"]
    registration = read(LAB / "official-source-readiness-v1/exclusion-registration.json")
    assert registry == [*old_registry, *registration["added"]]
    original_counts = compute_strata(original, excluded)
    proposed_counts = compute_strata(metadata, excluded)
    for observed, key in [(original_counts, "original_population_strata"), (proposed_counts, "hypothetical_expanded_population_strata")]:
        assert observed == {(row["product"], row["period"]): (row["original_count"], row["eligible_count"]) for row in result[key]}
    assert len(original_counts) == len(proposed_counts) == 90
    assert not additions and sum(row[1] for row in original_counts.values()) == 13106
    assert not (ROOT / "_scripts/semantic_candidates.json").exists()
    verification = {"verified": True, "verifier_sha256": sha(Path(__file__)),
                    "protocol_sha256": sha(OUT / "protocol.json"), "source_fingerprints_verified": len(plan["input_artifacts_sha256"]),
                    "historical_raw_body_checks": body_checks, "new_ordinary_candidates": len(additions),
                    "current_exclusion_count": len(excluded), "all_previous_registry_records_preserved": len(old_registry),
                    "additional_incidental_title_exclusions": len(registration["added"]),
                    "independently_recomputed_strata": len(original_counts),
                    "eligible_original_ordinary_count": sum(row[1] for row in original_counts.values()),
                    "maximum_under_original_per_stratum_quotas": sum(min(2, row[1]) for row in original_counts.values()),
                    "original_evaluation_protocol_changed": False, "production_updated": False,
                    "new_independent_sample_selected": False,
                    "interpretation": "Within both configured official endpoints, the checked dated releases and parsed historical bodies show no additions/changes to supply the missing strata. This does not assert the absence of unlisted product changes."}
    text = json.dumps(verification, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        assert (OUT / "verification.json").read_text() == text
    else:
        with (OUT / "verification.json").open("x") as stream:
            stream.write(text)
    print(json.dumps(verification, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
