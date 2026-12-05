"""Archive isolated official-source checks, including failures and raw bodies."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "_pipeline/semantic-lab"
EVIDENCE = ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10"
OUT = EVIDENCE / "official-source-readiness-evidence-v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def main():
    assert not OUT.exists()
    final = LAB / "official-source-readiness-v3"
    result = read(final / "result.json")
    proof = read(final / "verification.json")
    assert result["complete"] and proof["verified"]
    assert all(r["changed_parsed_bodies"] == 0 for r in proof["historical_raw_body_checks"])
    assert result["new_ordinary_candidates"] == 0 and not result["hypothetical180_count_feasible"]
    conclusion = {
        "checked_on": "2026-11-11", "result": "Both official endpoints have the same47 dated releases and byte-equal parsed bodies as the saved historical collections. No new source records are available to fill the two deficient strata.",
        "sources": [{"product": r["product"], "release_count": r["release_count"],
                     "unchanged_parsed_bodies": r["byte_equal_parsed_bodies"]} for r in proof["historical_raw_body_checks"]],
        "new_ordinary_candidates": 0, "current_eligible_ordinary_count": 13106,
        "current_exclusion_count": 1566, "additional_incidental_title_exclusions": 5,
        "unchanged_quota_capacity": 178, "planned_sample_size": 180,
        "original_deficient_strata": result["original_deficient_strata"],
        "scope": "Configured official update endpoints only; not proof that no unlisted product changes exist.",
        "prior_failures_preserved": ["v1 sandbox DNS failures", "v2 summary comparison attempted unavailable body field in merged archive metadata"],
        "recovery": "v3 reparsed the same saved successful HTTP responses offline; then compared bodies with pre-existing raw historical collection archives.",
        "new_source_contents_displayed": False, "new_holdout_selected": False, "protocol_replaced": False,
        "production_refreshed": False, "acquisition_metadata_updated_in_product": False,
        "candidate_installed": False, "classification_accuracy_improved": False,
        "next_constraint": "The current v2 quotas require a future source-state change or an explicitly predeclared different evaluation design. The90% semantic-quality requirement remains unmet independently of this sampling issue.",
    }
    with (final / "conclusion.json").open("x") as stream:
        json.dump(conclusion, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    OUT.mkdir()
    files = []
    for version in ["v1", "v2", "v3"]:
        source = LAB / ("official-source-readiness-" + version)
        files.extend((p, OUT / source.name / p.relative_to(source)) for p in sorted(source.rglob("*")) if p.is_file())
    files.append((LAB / "official-source-readiness-v3-run.log", OUT / "official-source-readiness-v3/run.log"))
    for name in ["official_source_readiness_v1.py", "official_source_readiness_v2.py", "official_source_readiness_v3.py",
                 "verify_official_source_readiness_v3.py", "archive_official_source_readiness_v1.py"]:
        files.append((LAB / name, OUT / "code" / name))
    for row in proof["historical_raw_body_checks"]:
        source = ROOT / row["historical_raw_collection"]
        assert sha(source) == row["historical_file_sha256"]
        files.append((source, OUT / "historical-raw-collections" / (row["product"] + ".json.gz")))
    copied = {}
    for source, target in files:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        assert sha(source) == sha(target)
        copied[str(target.relative_to(OUT))] = {"source": str(source.relative_to(ROOT)), "sha256": sha(target)}
    manifest = {"complete": True, "scope": "Read-only official-source availability and current quota audit; all prior failures preserved",
                "copied_files": copied, "archive_file_count": len(copied), "new_independent_sample_selected": False,
                "whole_population_metadata_role": "proposed-population-metadata.json is a full population metadata ledger, never an exposure/exclusion source"}
    with (OUT / "evidence-manifest.json").open("x") as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"archived_files": len(copied), "official_releases_compared": 47,
                      "unchanged_parsed_bodies": 47, "new_ordinary_candidates": 0,
                      "current_eligible_ordinary_count": 13106, "quota_capacity": 178}, indent=2))


if __name__ == "__main__":
    main()
