"""Offline source-availability comparison, preserving failed v1/v2 evidence.

The original merged releases intentionally omit bodies. Compare their stable
identities/metadata; never claim an unavailable historical-body comparison.
Only counts and dates are printed, not new IDs, titles, quotations or themes.
"""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.collect import load_sources
from _scripts.extract import extract_cards_from_release, load_theme_vocabulary
from _scripts.product_feeds import parse_html
from _scripts.trending_feeds import parse_granola

LAB = ROOT / "_pipeline/semantic-lab"
FETCHED = LAB / "official-source-readiness-v2"
OUT = LAB / "official-source-readiness-v3"
EVIDENCE = ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10"
BASELINE = ROOT / "_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json"
POPULATION = ROOT / "_pipeline/p0-20261110/before-cards.json"
REGISTRY = EVIDENCE / "development-exclusions-v2.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def count_strata(records, excluded):
    groups = defaultdict(list)
    for card in records:
        if card["kind"] != "digest":
            groups[card["product"]].append(card)
    assert len(groups) == 45
    result = []
    for product, cards in sorted(groups.items()):
        cards.sort(key=lambda c: (c["date"], c["card_id"]))
        mid = len(cards) // 2
        for period, half in [("earlier", cards[:mid]), ("later", cards[mid:])]:
            eligible = sum(card["card_id"] not in excluded for card in half)
            result.append({"product": product, "period": period, "original_count": len(half),
                           "eligible_count": eligible, "required_count": 2, "quota_possible": eligible >= 2})
    return result


def main():
    assert not OUT.exists()
    prior_plan = read(FETCHED / "protocol.json")
    prior = read(FETCHED / "result.json")
    assert not prior["complete"] and all(r["retrieval_complete"] for r in prior["reports"])
    assert all(r["error_type"] == "KeyError" and r["error"] == "'body'" for r in prior["reports"])
    for name, digest in prior_plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    files = [Path(__file__), FETCHED / "protocol.json", FETCHED / "result.json",
             BASELINE, POPULATION, REGISTRY, EVIDENCE / "evaluation-protocol-v2.json",
             EVIDENCE / "independent-evaluation-readiness-v1/exclusion-ids.json"]
    files.extend(ROOT / name for name in prior_plan["input_artifacts_sha256"])
    for product in prior_plan["products"]:
        files.extend(FETCHED / product["name"] / name for name in
                     ["response.html", "parsed-releases.json", "new-ordinary-candidates.json", "report.json"])
    OUT.mkdir()
    plan = {"frozen_at": datetime.now(timezone.utc).isoformat(), "purpose": "Offline availability and quota feasibility only; no population replacement or sample selection",
            "method_change": "The baseline merged release records lack body. Compare only release IDs and shared metadata; historical body equality remains unverified.",
            "hypothetical_population": "Original full ordinary population, including subsequently retired cards, plus ordinary cards in newly present releases from the two saved official responses. Do not delete absent historical releases or reclassify old records.",
            "strata": "For each of45 products, sort full proposed ordinary records by(date,card_id); split at floor(n/2) before excluding known IDs; require2 from each half.",
            "exclusions": "Union the prior complete exclusion snapshot and the current development registry, including incidental title-bearing path exposures.",
            "limitations": "Counts do not prove that new records are independent events, that all historical content is unchanged, or that source-level coverage is complete. Classifier and final population remain unfrozen; no new holdout selected.",
            "input_artifacts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files}}
    write(OUT / "protocol.json", plan)
    baseline = read(BASELINE)["releases"]
    original = read(POPULATION)
    original_ids = {r["card_id"] for r in original}
    vocabulary = load_theme_vocabulary(ROOT / "_scripts/themes.yaml")
    products = {p["name"]: p for p in load_sources(ROOT / "_scripts/sources.yaml")}
    additions, reports = [], []
    for name in ["deepseek-api", "granola"]:
        product = products[name]
        source = FETCHED / name
        fetch_report = read(source / "report.json")
        assert fetch_report["http_status"] == 200 and sha(source / "response.html") == fetch_report["response_sha256"]
        html = (source / "response.html").read_text()
        releases = parse_granola(product, html) if name == "granola" else parse_html(product, html)
        assert releases == read(source / "parsed-releases.json")["releases"]
        old = {r["release_id"]: r for r in baseline if r["product"] == name}
        current_ids = {r["release_id"] for r in releases}
        fresh = [r for r in releases if r["release_id"] not in old]
        cards = [c for release in fresh for c in extract_cards_from_release(release, vocabulary) if c["kind"] != "digest"]
        assert cards == read(source / "new-ordinary-candidates.json")["cards"]
        assert not {c["card_id"] for c in cards} & original_ids
        additions.extend(cards)
        reports.append({"product": name, "official_url": product["url"], "http_status": 200,
                        "response_sha256": sha(source / "response.html"), "same_response_reparsed": True,
                        "archived_release_count": len(old), "fetched_release_count": len(releases),
                        "archived_latest_date": max(r["date"] for r in old.values()),
                        "fetched_latest_date": max(r["date"] for r in releases),
                        "newly_present_release_count": len(fresh), "new_ordinary_candidate_count": len(cards),
                        "new_release_date_range": [min(r["date"] for r in fresh), max(r["date"] for r in fresh)] if fresh else None,
                        "absent_archived_release_count": len(set(old) - current_ids),
                        "changed_existing_metadata_count": sum(any(r[k] != old[r["release_id"]][k] for k in
                                                                ["date", "version", "title", "source_url", "source_summary"])
                                                               for r in releases if r["release_id"] in old),
                        "historical_body_comparison": "not available; baseline merged releases do not include body"})
    assert len({c["card_id"] for c in additions}) == len(additions)
    previous_excluded = set(read(EVIDENCE / "independent-evaluation-readiness-v1/exclusion-ids.json")["card_ids"])
    excluded = previous_excluded | {r["card_id"] for r in read(REGISTRY)["records"]}
    current = count_strata(original, excluded)
    proposed = count_strata([*original, *additions], excluded)
    write(OUT / "new-ordinary-records.json", {"purpose": "Machine-only source candidates; not viewed, labeled, selected or installed", "cards": additions})
    write(OUT / "current-exclusion-ids.json", {"card_ids": sorted(excluded)})
    write(OUT / "proposed-population-metadata.json", {"purpose": "Full original population metadata plus machine-counted additions, not a development sample or exclusion source",
          "records": [{k: r[k] for k in ["card_id", "product", "date", "kind", "source_release"]} for r in [*original, *additions]]})
    result = {"complete": True, "reports": reports, "original_archive_count": len(original),
              "original_ordinary_count": sum(c["kind"] != "digest" for c in original),
              "new_ordinary_candidates": len(additions), "current_exclusion_count": len(excluded),
              "additional_incidental_title_exclusions": len(excluded - previous_excluded),
              "current_eligible_count": sum(s["eligible_count"] for s in current),
              "proposed_eligible_count": sum(s["eligible_count"] for s in proposed),
              "original_population_strata": current, "hypothetical_expanded_population_strata": proposed,
              "original_deficient_strata": [s for s in current if not s["quota_possible"]],
              "hypothetical_deficient_strata": [s for s in proposed if not s["quota_possible"]],
              "hypothetical180_count_feasible": all(s["quota_possible"] for s in proposed),
              "original_evaluation_protocol_changed": False, "production_updated": False,
              "final_classifier_frozen": False, "new_independent_sample_selected": False,
              "new_ids_titles_quotes_or_themes_emitted": False, "protocol_sha256": sha(OUT / "protocol.json")}
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    write(OUT / "result.json", result)
    print(json.dumps({k: result[k] for k in ["complete", "reports", "new_ordinary_candidates", "current_eligible_count",
          "proposed_eligible_count", "original_deficient_strata", "hypothetical_deficient_strata", "hypothetical180_count_feasible",
          "original_evaluation_protocol_changed", "production_updated", "new_independent_sample_selected"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
