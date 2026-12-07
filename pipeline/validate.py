"""Validate v2 data files: products, capabilities, releases, firsts, overrides.

Run directly::

    python -m pipeline.validate
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from pipeline.collect import catalog, store
from pipeline.collect.common import ROOT, parse_date, read_yaml

CAPABILITIES_PATH = ROOT / "data" / "capabilities.yaml"
FIRSTS_PATH = ROOT / "data" / "firsts.yaml"
OVERRIDES_PATH = ROOT / "data" / "overrides.yaml"

TIERS = ("core", "extended")
CAP_STATUSES = ("candidate", "active", "retired")
FIRST_STATUSES = ("confirmed", "candidate", "pre_coverage")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class DataError(ValueError):
    pass


def validate_capabilities(path: Path = CAPABILITIES_PATH) -> dict[str, Any]:
    data = read_yaml(path) or {}
    groups = data.get("groups")
    caps = data.get("capabilities")
    if not isinstance(groups, list) or not groups:
        raise DataError("capabilities.yaml must define a non-empty groups list")
    if not isinstance(caps, list) or not caps:
        raise DataError("capabilities.yaml must define a non-empty capabilities list")

    group_ids: set[str] = set()
    for index, group in enumerate(groups):
        gid = group.get("id")
        if not gid or not catalog.ID_RE.fullmatch(gid):
            raise DataError(f"group #{index}: invalid id {gid!r}")
        if gid in group_ids:
            raise DataError(f"duplicate group id: {gid}")
        if not group.get("name"):
            raise DataError(f"group {gid}: name is required")
        group_ids.add(gid)

    seen_ids: set[str] = set()
    required = ("id", "name", "name_zh", "group", "tier", "forms", "definition", "include", "exclude", "status")
    for index, cap in enumerate(caps):
        cid = cap.get("id") or f"#{index}"
        missing = [k for k in required if not cap.get(k)]
        if missing:
            raise DataError(f"capability {cid}: missing {', '.join(missing)}")
        if not catalog.ID_RE.fullmatch(cap["id"]):
            raise DataError(f"capability {cid}: id must be kebab-case")
        if cap["id"] in seen_ids:
            raise DataError(f"duplicate capability id: {cap['id']}")
        seen_ids.add(cap["id"])
        if cap["group"] not in group_ids:
            raise DataError(f"capability {cid}: unknown group {cap['group']!r}")
        if cap["tier"] not in TIERS:
            raise DataError(f"capability {cid}: tier must be one of {TIERS}")
        if cap["status"] not in CAP_STATUSES:
            raise DataError(f"capability {cid}: status must be one of {CAP_STATUSES}")
        forms = cap["forms"]
        if not isinstance(forms, list) or not forms or any(f not in catalog.FORMS for f in forms):
            raise DataError(f"capability {cid}: invalid forms {forms!r}")
        if len(forms) != len(set(forms)):
            raise DataError(f"capability {cid}: duplicate forms")
        aliases = cap.get("aliases") or []
        norm_aliases = [str(a).strip().casefold() for a in aliases]
        if len(norm_aliases) != len(set(norm_aliases)):
            raise DataError(f"capability {cid}: duplicate aliases")
    return data


def validate_releases(
    products: list[catalog.Product],
    releases_dir: Path = store.RELEASES_DIR,
) -> dict[str, dict[str, Any]]:
    stats: dict[str, dict[str, Any]] = {}
    for product in products:
        path = store.path_for(product.id, releases_dir)
        if not path.exists():
            raise DataError(f"missing release store for {product.id}: {path}")
        rows = store.read_releases(product.id, releases_dir)
        if not rows:
            raise DataError(f"release store for {product.id} is empty")
        keys_seen: set[str] = set()
        prev_sort: tuple[str, str] | None = None
        for row in rows:
            unknown = set(row) - set(store.KEY_ORDER)
            if unknown:
                raise DataError(f"{product.id}: unknown keys {sorted(unknown)}")
            rid = row.get("id", "")
            if not rid or rid in keys_seen:
                raise DataError(f"{product.id}: missing or duplicate release id {rid!r}")
            keys_seen.add(rid)
            if row.get("product") != product.id:
                raise DataError(f"{product.id}/{rid}: product mismatch {row.get('product')!r}")
            for field in ("date", "first_seen"):
                val = row.get(field, "")
                if not ISO_DATE_RE.fullmatch(val):
                    raise DataError(f"{product.id}/{rid}: invalid {field} {val!r}")
                parse_date(val)
            if "missing_since" in row:
                if not ISO_DATE_RE.fullmatch(row["missing_since"]):
                    raise DataError(f"{product.id}/{rid}: invalid missing_since")
                parse_date(row["missing_since"])
            if not row.get("url") or not row.get("content_hash"):
                raise DataError(f"{product.id}/{rid}: url and content_hash are required")
            sort_key = (row["date"], rid)
            if prev_sort is not None and sort_key < prev_sort:
                raise DataError(f"{product.id}: rows are not sorted by (date, id) at {rid}")
            prev_sort = sort_key
        declared_start = product.coverage.get("start")
        if not declared_start:
            raise DataError(f"{product.id}: coverage.start is required in products.yaml")
        if declared_start != rows[0]["date"]:
            raise DataError(
                f"{product.id}: coverage.start ({declared_start}) does not match "
                f"earliest archived release ({rows[0]['date']})"
            )
        stats[product.id] = {
            "count": len(rows),
            "earliest": rows[0]["date"],
            "latest": rows[-1]["date"],
            "bytes": path.stat().st_size,
        }
    return stats


def validate_firsts(
    products: list[catalog.Product],
    cap_data: dict[str, Any],
    path: Path = FIRSTS_PATH,
) -> int:
    data = read_yaml(path) or {}
    rows = data.get("firsts")
    if not isinstance(rows, list):
        raise DataError("firsts.yaml must define a firsts list")
    product_ids = {p.id for p in products}
    cap_ids = {c["id"] for c in cap_data["capabilities"]}
    seen: set[tuple[str, str]] = set()
    for index, row in enumerate(rows):
        cid, pid = row.get("capability"), row.get("product")
        if cid not in cap_ids:
            raise DataError(f"firsts[{index}]: unknown capability {cid!r}")
        if pid not in product_ids:
            raise DataError(f"firsts[{index}]: unknown product {pid!r}")
        if (cid, pid) in seen:
            raise DataError(f"firsts[{index}]: duplicate pair ({cid}, {pid})")
        seen.add((cid, pid))
        status = row.get("status")
        if status not in FIRST_STATUSES:
            raise DataError(f"firsts[{index}]: invalid status {status!r}")
        if status in {"confirmed", "candidate"}:
            if not row.get("change_id") or not ISO_DATE_RE.fullmatch(str(row.get("date", ""))):
                raise DataError(f"firsts[{index}]: {status} requires change_id and YYYY-MM-DD date")
    return len(rows)


def validate_overrides(path: Path = OVERRIDES_PATH) -> int:
    data = read_yaml(path) or {}
    overrides = data.get("overrides")
    if not isinstance(overrides, dict):
        raise DataError("overrides.yaml must define an overrides mapping")
    return len(overrides)


def validate_all(
    *,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = store.RELEASES_DIR,
    firsts_path: Path = FIRSTS_PATH,
    overrides_path: Path = OVERRIDES_PATH,
) -> dict[str, Any]:
    products = catalog.load_catalog(catalog_path)
    cap_data = validate_capabilities(capabilities_path)
    release_stats = validate_releases(products, releases_dir)
    firsts_count = validate_firsts(products, cap_data, firsts_path)
    overrides_count = validate_overrides(overrides_path)
    return {
        "products": len(products),
        "capabilities": len(cap_data["capabilities"]),
        "releases": sum(s["count"] for s in release_stats.values()),
        "firsts": firsts_count,
        "overrides": overrides_count,
        "by_product": release_stats,
    }


def main() -> int:
    try:
        summary = validate_all()
    except (DataError, catalog.CatalogError, ValueError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1
    print(
        f"OK: {summary['products']} products, {summary['capabilities']} capabilities, "
        f"{summary['releases']} releases, {summary['firsts']} firsts, {summary['overrides']} overrides"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
