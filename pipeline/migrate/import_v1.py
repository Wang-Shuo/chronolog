"""One-off import of v1 raw collections into ``data/releases`` (M1 baseline).

v1 kept the full raw release bodies only in its run directories
(``_pipeline/<run>/collection.json.gz``). This script takes, for each in-scope
product, the most recent full collection that contains it, and merges it into
the v2 store with ``first_seen`` set to that collection's date. Releases that
have since disappeared upstream therefore stay in the archive.

    python -m pipeline.migrate.import_v1 --pipeline-dir _pipeline
"""

from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

from pipeline.collect import catalog, store
from pipeline.collect.common import ROOT

# Latest v1 full collection per product (verified 2026-12-07).
SNAPSHOTS = {
    "timeline-signal-20261103": ["chatgpt", "claude-code", "cursor"],
    "product-expansion-2026-11-06-r2": ["codex-cli", "gemini-cli", "github-copilot-cli",
                                        "windsurf", "cline", "openhands"],
    "product-expansion-20-2026-11-06-r5": ["claude", "gemini"],
    "next-products-2026-11-07-r3": ["devin"],
    "more-products-2026-11-07-r2": ["kimi-code", "qoder", "microsoft-365-copilot"],
    "trending-products-2026-11-07-r2": ["google-antigravity", "opencode"],
}

# Products whose official source moved after v1. v1 records on or after the new
# source's earliest entry are covered there and are not imported (no duplicates).
CUTOFFS = {
    # support.claude.com release notes -> claude.com/changelog (earliest 2026-04-23)
    "claude": "2026-04-23",
}


def load_collection(path: Path) -> dict:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pipeline-dir", type=Path, default=ROOT / "_pipeline")
    args = parser.parse_args(argv)
    known = {p.id for p in catalog.load_catalog()}
    for run, products in SNAPSHOTS.items():
        data = load_collection(args.pipeline_dir / run / "collection.json.gz")
        if data.get("mode") != "full":
            raise SystemExit(f"{run} is not a full collection")
        for product in products:
            if product not in known:
                raise SystemExit(f"{product} is not in data/products.yaml")
            source = next(s for s in data["sources"] if s["product"] == product)
            if source.get("status") != "success":
                raise SystemExit(f"{run}: {product} did not collect successfully")
            first_seen = (source.get("collected_at") or source.get("acquired_at") or "")[:10]
            releases = [r for r in data["releases"] if r["product"] == product
                        and r["date"] < CUTOFFS.get(product, "9999-12-31")]
            result = store.merge(product, releases, today=first_seen)
            print(f"{product:22} {len(releases):4} releases from {run} (first_seen {first_seen})"
                  f" +{len(result.added)} ~{len(result.updated)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
