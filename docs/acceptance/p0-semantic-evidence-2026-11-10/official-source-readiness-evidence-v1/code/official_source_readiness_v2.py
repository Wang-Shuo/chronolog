"""Read two official sources into isolated evidence; emit aggregate counts only."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import httpx
from _scripts.collect import load_sources
from _scripts.extract import extract_cards_from_release, load_theme_vocabulary
from _scripts.product_feeds import parse_html
from _scripts.trending_feeds import parse_granola

LAB = ROOT / "_pipeline/semantic-lab"
OUT = LAB / "official-source-readiness-v2"
EVIDENCE = ROOT / "docs/acceptance/p0-semantic-evidence-2026-11-10"
SOURCE = ROOT / "_scripts/sources.yaml"
BASELINE = ROOT / "_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json"
POPULATION = ROOT / "_pipeline/p0-20261110/before-cards.json"
PLAN = OUT / "protocol.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def prepare():
    assert OUT.is_dir() and not PLAN.exists()
    products = [p for p in load_sources(SOURCE) if p["name"] in {"deepseek-api", "granola"}]
    assert len(products) == 2
    files = [Path(__file__), SOURCE, BASELINE, POPULATION, ROOT / "_scripts/collect.py",
             ROOT / "_scripts/common.py", ROOT / "_scripts/product_feeds.py", ROOT / "_scripts/trending_feeds.py",
             ROOT / "_scripts/extract.py", ROOT / "_scripts/themes.yaml", ROOT / "_scripts/semantic_text.py",
             EVIDENCE / "evaluation-protocol-v2.json", EVIDENCE / "development-exclusions-v2.json",
             LAB / "official_source_readiness_v1.py", LAB / "official-source-readiness-v1/protocol.json",
             LAB / "official-source-readiness-v1/result.json"]
    write(PLAN, {"purpose": "Assess whether official source additions could support a future separately predeclared population; never replace the original v2 population silently.",
                "frozen_at": datetime.now(timezone.utc).isoformat(), "products": products,
                "http": {"method": "GET", "timeout_seconds": 45, "max_response_bytes": 8388608,
                         "credentials": "none", "archive_content_uploaded": False},
                "comparison": "Compare stable release IDs, count newly appearing dated releases and ordinary cards from the existing extractor. Emit no release/card IDs, titles, quotations or themes.",
                "scope_limit": "This is a source availability check, not a classification trial, new sampling design, eligibility proof, sample selection, archive refresh or acquisition timestamp update.",
                "model_input": "No model is invoked and no source text is displayed to the model.",
                "input_artifacts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files}})
    print(json.dumps({"frozen": True, "products": [p["name"] for p in products], "production_refresh": False}))


def fetch(product, baseline, vocabulary):
    target = OUT / product["name"]
    target.mkdir()
    started = time.monotonic()
    report = {"product": product["name"], "url": product["url"], "retrieval_complete": False,
              "parsing_complete": False, "production_updated": False, "sample_selected": False}
    try:
        with httpx.stream("GET", product["url"], timeout=45, follow_redirects=True) as response:
            report.update(http_status=response.status_code, final_url=str(response.url),
                          response_headers={k: response.headers[k] for k in
                                            ["date", "etag", "last-modified", "content-type", "content-length"] if k in response.headers})
            raw = bytearray()
            for chunk in response.iter_bytes():
                raw.extend(chunk)
                if len(raw) > 8388608:
                    raise ValueError("Official response exceeded the frozen8MiB bound")
            (target / "response.html").write_bytes(raw)
            report["response_sha256"] = sha(target / "response.html")
            report["response_bytes"] = len(raw)
            response.raise_for_status()
            encoding = response.encoding or "utf-8"
        report["retrieval_complete"] = True
        html = bytes(raw).decode(encoding)
        releases = parse_granola(product, html) if product["name"] == "granola" else parse_html(product, html)
        assert releases and len({r["release_id"] for r in releases}) == len(releases)
        old = {r["release_id"]: r for r in baseline if r["product"] == product["name"]}
        ids = {r["release_id"] for r in releases}
        fresh = [r for r in releases if r["release_id"] not in old]
        ordinary = []
        for release in fresh:
            ordinary.extend(card for card in extract_cards_from_release(release, vocabulary) if card["kind"] != "digest")
        write(target / "parsed-releases.json", {"releases": releases})
        write(target / "new-ordinary-candidates.json", {"scope": "Machine-counted only; not selected, viewed, labeled or approved as evaluation records", "cards": ordinary})
        report.update(parsing_complete=True, archived_release_count=len(old), fetched_release_count=len(releases),
                      archived_latest_date=max(r["date"] for r in old.values()), fetched_latest_date=max(r["date"] for r in releases),
                      newly_present_release_count=len(fresh), absent_archived_release_count=len(set(old) - ids),
                      changed_existing_body_count=sum(r["body"] != old[r["release_id"]]["body"] for r in releases if r["release_id"] in old),
                      new_ordinary_card_candidate_count=len(ordinary),
                      new_release_date_range=[min(r["date"] for r in fresh), max(r["date"] for r in fresh)] if fresh else None,
                      parsed_releases_sha256=sha(target / "parsed-releases.json"),
                      new_ordinary_candidates_sha256=sha(target / "new-ordinary-candidates.json"))
    except Exception as error:
        report.update(error_type=type(error).__name__, error=str(error))
    report["elapsed_seconds"] = time.monotonic() - started
    report["checked_at"] = datetime.now(timezone.utc).isoformat()
    write(target / "report.json", report)
    return report


def run():
    plan = read(PLAN)
    assert not (OUT / "result.json").exists()
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    baseline = read(BASELINE)["releases"]
    vocabulary = load_theme_vocabulary(ROOT / "_scripts/themes.yaml")
    with ThreadPoolExecutor(max_workers=2) as pool:
        reports = list(pool.map(lambda p: fetch(p, baseline, vocabulary), plan["products"]))
    for name, digest in plan["input_artifacts_sha256"].items():
        assert sha(ROOT / name) == digest, name
    result = {"complete": all(r["parsing_complete"] for r in reports), "protocol_sha256": sha(PLAN),
              "reports": reports, "original_evaluation_protocol_changed": False,
              "production_updated": False, "new_independent_sample_selected": False,
              "interpretation": "New ordinary counts, if any, do not alone establish evaluation eligibility or authorize replacing the original population."}
    write(OUT / "result.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["complete"] else 2


if __name__ == "__main__":
    if sys.argv[1:] == ["prepare"]:
        prepare()
    elif sys.argv[1:] == ["run"]:
        raise SystemExit(run())
    else:
        raise SystemExit("Use prepare or run")
