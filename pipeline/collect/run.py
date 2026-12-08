"""Collect official release notes into ``data/releases``.

Examples::

    python -m pipeline.collect                       # recent window (30) for every product
    python -m pipeline.collect --products orca,cindy --full
    python -m pipeline.collect --products chatgpt --snapshot chatgpt=/path/page.html
    python -m pipeline.collect --dry-run             # fetch and report, write nothing
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from pipeline.collect import catalog, store
from pipeline.collect.common import ROOT, utc_timestamp, write_json
from pipeline.collect.core import collect_live

RUNS_DIR = ROOT / "_runs"


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be a positive integer")
    return parsed


def parse_snapshot_args(values: list[str]) -> dict[str, Path]:
    snapshots: dict[str, Path] = {}
    for value in values:
        product, separator, raw_path = value.partition("=")
        if not separator or not product.strip() or not raw_path.strip():
            raise argparse.ArgumentTypeError("snapshot must use PRODUCT=/path/to/file")
        path = Path(raw_path).expanduser().resolve()
        if not path.is_file():
            raise argparse.ArgumentTypeError(f"snapshot file does not exist: {path}")
        snapshots[product.strip().casefold()] = path
    return snapshots


def run(
    *,
    products: str | None = None,
    full: bool = False,
    limit: int | None = None,
    snapshots: dict[str, Path] | None = None,
    reconcile: bool = False,
    dry_run: bool = False,
    today: str | None = None,
    catalog_path: Path = catalog.CATALOG_PATH,
    releases_dir: Path = store.RELEASES_DIR,
) -> dict[str, Any]:
    chosen = catalog.select(catalog.load_catalog(catalog_path), products)
    effective_limit = limit if limit is not None else (None if full else 30)
    payload = collect_live([catalog.feed_config(p) for p in chosen], effective_limit,
                           full=full, snapshot_paths=snapshots)
    today = today or datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat()
    by_product: dict[str, list[dict[str, Any]]] = {p.id: [] for p in chosen}
    for release in payload["releases"]:
        by_product[release["product"]].append(release)
    merges = []
    changed_release_ids: dict[str, list[str]] = {}
    complete_ids = {s["product"] for s in payload["sources"] if s.get("complete")}
    for product in chosen:
        source = next(s for s in payload["sources"] if s["product"] == product.id)
        if source["status"] != "success" or dry_run:
            continue
        result = store.merge(product.id, by_product[product.id], today=today,
                             complete=reconcile and product.id in complete_ids, root=releases_dir)
        merges.append(result.summary())
        changed = sorted(set(result.added) | set(result.updated))
        if changed:
            changed_release_ids[product.id] = changed
    report = {
        "started": today, "finished_at": utc_timestamp(), "mode": payload["mode"],
        "limit": effective_limit, "dry_run": dry_run, "reconcile": reconcile,
        "sources": payload["sources"], "errors": payload["errors"], "merges": merges,
        "changed_release_ids": changed_release_ids,
    }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.collect", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--products", help="comma-separated product ids or names (default: all)")
    parser.add_argument("--full", action="store_true", help="traverse the whole available endpoint")
    parser.add_argument("--limit", type=positive_int,
                        help="releases per source (default 30; unlimited with --full)")
    parser.add_argument("--snapshot", action="append", default=[], metavar="PRODUCT=PATH",
                        help="use a saved official page for a blocked source (ChatGPT)")
    parser.add_argument("--reconcile", action="store_true",
                        help="with --full, mark stored releases missing upstream (never deletes)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--today", help="override the first_seen date (YYYY-MM-DD)")
    parser.add_argument(
        "--changed-ids-out",
        help="optional JSON path to write {product_id: [added_or_updated_release_ids]} for incremental Stage 1",
    )
    args = parser.parse_args(argv)
    if args.reconcile and not args.full:
        parser.error("--reconcile requires --full")
    try:
        snapshots = parse_snapshot_args(args.snapshot)
        report = run(products=args.products, full=args.full, limit=args.limit, snapshots=snapshots,
                     reconcile=args.reconcile, dry_run=args.dry_run, today=args.today)
    except (argparse.ArgumentTypeError, catalog.CatalogError) as exc:
        parser.error(str(exc))
    stamp = report["finished_at"].replace(":", "").replace("-", "")
    write_json(RUNS_DIR / f"collect-{stamp}.json", report)
    if args.changed_ids_out:
        write_json(Path(args.changed_ids_out), report.get("changed_release_ids", {}))
    for source in report["sources"]:
        merge = next((m for m in report["merges"] if m["product"] == source["product"]), None)
        status = "FAIL" if source["status"] != "success" else "ok"
        detail = source["error"] if source["error"] else (
            f"{source['count']} fetched" + (f", +{merge['added']} new, {merge['updated']} updated"
                                            + (f", {len(merge['suspect'])} kept (shorter upstream)"
                                               if merge["suspect"] else "")
                                            if merge else ""))
        print(f"{status:4} {source['product']:24} {detail}")
    if report["errors"]:
        print(json.dumps(report["errors"], ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
