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
from pipeline.process import guards as change_guards
from pipeline.process import store as change_store
from pipeline.process.schema import KINDS, LEVELS, ROLES

CAPABILITIES_PATH = ROOT / "data" / "capabilities.yaml"
CHANGES_DIR = change_store.CHANGES_DIR
FIRSTS_PATH = ROOT / "data" / "firsts.yaml"
OVERRIDES_PATH = ROOT / "data" / "overrides.yaml"
WEEKLY_DIR = ROOT / "content" / "weekly"

TIERS = ("core", "extended")
CAP_STATUSES = ("candidate", "active", "retired")
FIRST_STATUSES = ("confirmed", "candidate", "pre_coverage")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WEEK_ID_RE = re.compile(r"^\d{4}-w\d{2}$")
MAX_WEEKLY_PER_PRODUCT = 2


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


def validate_changes(
    products: list[catalog.Product],
    cap_data: dict[str, Any],
    releases_dir: Path = store.RELEASES_DIR,
    changes_dir: Path = CHANGES_DIR,
) -> int:
    """Validate every present ``data/changes/<product>.jsonl`` against hard invariants."""
    active_caps = {c["id"]: c for c in cap_data["capabilities"] if c.get("status") == "active"}
    total = 0
    for product in products:
        path = change_store.path_for(product.id, changes_dir)
        if not path.exists():
            continue
        releases = {r["id"]: r for r in store.read_releases(product.id, releases_dir)}
        rows = change_store.read_changes(product.id, changes_dir)
        seen_ids: set[str] = set()
        prev_sort: tuple[str, str] | None = None
        for row in rows:
            unknown = set(row) - set(change_store.KEY_ORDER)
            if unknown:
                raise DataError(f"changes/{product.id}: unknown keys {sorted(unknown)}")
            cid = row.get("id", "")
            if not cid or cid in seen_ids:
                raise DataError(f"changes/{product.id}: missing or duplicate id {cid!r}")
            seen_ids.add(cid)
            if row.get("product") != product.id:
                raise DataError(f"changes/{product.id}/{cid}: product mismatch")
            rel = releases.get(row.get("release_id", ""))
            if rel is None:
                raise DataError(f"changes/{product.id}/{cid}: unknown release_id {row.get('release_id')!r}")
            if row.get("date") != rel["date"]:
                raise DataError(f"changes/{product.id}/{cid}: date disagrees with release")
            span = row.get("quote_span")
            quote = row.get("quote", "")
            if (
                not isinstance(span, list)
                or len(span) != 2
                or not all(isinstance(x, int) for x in span)
                or span[0] < 0
                or span[1] <= span[0]
                or rel["body"][span[0]:span[1]] != quote
            ):
                raise DataError(f"changes/{product.id}/{cid}: quote is not verbatim release.body[span]")
            title_err = change_guards.validate_title(str(row.get("title", "")))
            if title_err:
                raise DataError(f"changes/{product.id}/{cid}: {title_err}")
            if row.get("level") not in LEVELS or row.get("kind") not in KINDS or row.get("role") not in ROLES:
                raise DataError(f"changes/{product.id}/{cid}: invalid level/kind/role")
            caps = row.get("capabilities")
            if not isinstance(caps, list) or len(caps) != len(set(caps)):
                raise DataError(f"changes/{product.id}/{cid}: invalid capabilities")
            for cap_id in caps:
                cap = active_caps.get(cap_id)
                if cap is None or product.form not in cap["forms"]:
                    raise DataError(f"changes/{product.id}/{cid}: invalid or out-of-form capability {cap_id!r}")
            if not caps and row["role"] != "none":
                raise DataError(f"changes/{product.id}/{cid}: role must be 'none' when capabilities is empty")
            llm = row.get("llm") or {}
            if not all(llm.get(k) for k in ("model", "prompt_version", "input_hash")):
                raise DataError(f"changes/{product.id}/{cid}: missing llm provenance fields")
            sort_key = (row["date"], cid)
            if prev_sort is not None and sort_key < prev_sort:
                raise DataError(f"changes/{product.id}: rows not sorted by (date, id) at {cid}")
            prev_sort = sort_key
        total += len(rows)
    return total


def validate_firsts(
    products: list[catalog.Product],
    cap_data: dict[str, Any],
    path: Path = FIRSTS_PATH,
    changes_dir: Path = CHANGES_DIR,
) -> int:
    data = read_yaml(path) or {}
    rows = data.get("firsts")
    if not isinstance(rows, list):
        raise DataError("firsts.yaml must define a firsts list")
    products_by_id = {p.id: p for p in products}
    caps_by_id = {c["id"]: c for c in cap_data["capabilities"]}

    # Lazy-load existing change stores per product for cross-reference checks.
    changes_by_product: dict[str, dict[str, dict[str, Any]]] = {}

    def _changes_for(pid: str) -> dict[str, dict[str, Any]] | None:
        if pid not in changes_by_product:
            cpath = change_store.path_for(pid, changes_dir)
            if not cpath.exists():
                return None
            changes_by_product[pid] = {
                ch["id"]: ch for ch in change_store.read_changes(pid, changes_dir)
            }
        return changes_by_product[pid]

    seen: set[tuple[str, str]] = set()
    prev_key: tuple[str, str] | None = None
    for index, row in enumerate(rows):
        cid, pid = row.get("capability"), row.get("product")
        cap = caps_by_id.get(cid)
        if cap is None:
            raise DataError(f"firsts[{index}]: unknown capability {cid!r}")
        prod = products_by_id.get(pid)
        if prod is None:
            raise DataError(f"firsts[{index}]: unknown product {pid!r}")
        if prod.form not in cap["forms"]:
            raise DataError(
                f"firsts[{index}]: capability {cid!r} does not apply to {pid!r} (form={prod.form})"
            )
        pair = (cid, pid)
        if pair in seen:
            raise DataError(f"firsts[{index}]: duplicate pair {pair}")
        if prev_key is not None and pair < prev_key:
            raise DataError(f"firsts[{index}]: rows not sorted by (capability, product) at {pair}")
        seen.add(pair)
        prev_key = pair

        status = row.get("status")
        if status not in FIRST_STATUSES:
            raise DataError(f"firsts[{index}]: invalid status {status!r}")
        if status == "candidate" and "proposed_status" in row:
            if row["proposed_status"] not in ("confirmed", "pre_coverage"):
                raise DataError(f"firsts[{index}]: invalid proposed_status {row['proposed_status']!r}")

        change_id = row.get("change_id")
        date_val = row.get("date")
        if status in {"confirmed", "candidate"}:
            if not change_id or not ISO_DATE_RE.fullmatch(str(date_val or "")):
                raise DataError(f"firsts[{index}]: {status} requires change_id and YYYY-MM-DD date")
            parse_date(str(date_val))
        elif date_val:
            if not ISO_DATE_RE.fullmatch(str(date_val)):
                raise DataError(f"firsts[{index}]: invalid date {date_val!r}")
            parse_date(str(date_val))

        if change_id:
            prod_changes = _changes_for(pid)
            if prod_changes is not None:
                ch = prod_changes.get(change_id)
                if ch is None:
                    raise DataError(
                        f"firsts[{index}]: change_id {change_id!r} not found in data/changes/{pid}.jsonl"
                    )
                if date_val and ch["date"] != date_val:
                    raise DataError(
                        f"firsts[{index}]: date {date_val!r} disagrees with change {change_id!r} ({ch['date']!r})"
                    )
                if cid not in (ch.get("capabilities") or []):
                    raise DataError(
                        f"firsts[{index}]: change {change_id!r} is not tagged with capability {cid!r}"
                    )
    return len(rows)


def validate_overrides(path: Path = OVERRIDES_PATH) -> int:
    data = read_yaml(path) or {}
    overrides = data.get("overrides")
    if not isinstance(overrides, dict):
        raise DataError("overrides.yaml must define an overrides mapping")
    return len(overrides)


def validate_weekly(
    products: list[catalog.Product],
    cap_data: dict[str, Any],
    weekly_dir: Path = WEEKLY_DIR,
    changes_dir: Path = CHANGES_DIR,
) -> int:
    """Validate ``content/weekly/*.md`` frontmatter, change_id refs, and per-product caps."""
    if not weekly_dir.exists():
        return 0
    files = sorted(weekly_dir.glob("*.md"))
    if not files:
        return 0

    import yaml

    active_caps = {c["id"] for c in cap_data["capabilities"] if c.get("status") == "active"}
    changes_by_id: dict[str, dict[str, Any]] = {}
    for prod in products:
        if change_store.path_for(prod.id, changes_dir).exists():
            for ch in change_store.read_changes(prod.id, changes_dir):
                changes_by_id[ch["id"]] = ch

    seen_issues: set[int] = set()
    for path in files:
        raw = path.read_text(encoding="utf-8")
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", raw, re.DOTALL)
        if not m:
            raise DataError(f"weekly {path.name}: missing YAML frontmatter")
        meta = yaml.safe_load(m.group(1)) or {}
        if not isinstance(meta, dict):
            raise DataError(f"weekly {path.name}: frontmatter must be a mapping")

        week = str(meta.get("week") or "")
        if not WEEK_ID_RE.fullmatch(week) or week != path.stem:
            raise DataError(f"weekly {path.name}: week {week!r} must match filename stem and YYYY-wNN")

        issue_num = meta.get("issue_number")
        if not isinstance(issue_num, int) or issue_num <= 0:
            raise DataError(f"weekly {path.name}: issue_number must be a positive integer")
        if issue_num in seen_issues:
            raise DataError(f"weekly {path.name}: duplicate issue_number {issue_num}")
        seen_issues.add(issue_num)

        published = str(meta.get("published") or "")
        if not ISO_DATE_RE.fullmatch(published):
            raise DataError(f"weekly {path.name}: invalid published date {published!r}")
        parse_date(published)

        rng = meta.get("range")
        if not isinstance(rng, list) or len(rng) != 2:
            raise DataError(f"weekly {path.name}: range must be a 2-element [start, end] list")
        start_s, end_s = str(rng[0]), str(rng[1])
        if not ISO_DATE_RE.fullmatch(start_s) or not ISO_DATE_RE.fullmatch(end_s):
            raise DataError(f"weekly {path.name}: invalid range dates {rng!r}")
        if parse_date(start_s) > parse_date(end_s):
            raise DataError(f"weekly {path.name}: range start {start_s} > end {end_s}")

        for req in ("headline", "lede"):
            if not str(meta.get(req) or "").strip():
                raise DataError(f"weekly {path.name}: missing {req}")

        featured = meta.get("featured_capability")
        if featured and str(featured) not in active_caps:
            raise DataError(f"weekly {path.name}: featured_capability {featured!r} is not an active capability")

        items = meta.get("items")
        if not isinstance(items, list) or not items:
            raise DataError(f"weekly {path.name}: items must be a non-empty list")

        seen_cids: set[str] = set()
        per_prod: dict[str, int] = {}
        for idx, item in enumerate(items):
            if not isinstance(item, dict) or not item.get("change_id"):
                raise DataError(f"weekly {path.name}: items[{idx}] missing change_id")
            cid = str(item["change_id"])
            if cid in seen_cids:
                raise DataError(f"weekly {path.name}: duplicate change_id {cid!r}")
            seen_cids.add(cid)
            if changes_by_id:
                ch = changes_by_id.get(cid)
                if ch is None:
                    raise DataError(f"weekly {path.name}: unknown change_id {cid!r}")
                pid = ch["product"]
                per_prod[pid] = per_prod.get(pid, 0) + 1
                if per_prod[pid] > MAX_WEEKLY_PER_PRODUCT:
                    raise DataError(
                        f"weekly {path.name}: product {pid!r} exceeds max {MAX_WEEKLY_PER_PRODUCT} items"
                    )
    return len(files)


def validate_all(
    *,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = store.RELEASES_DIR,
    changes_dir: Path = CHANGES_DIR,
    firsts_path: Path = FIRSTS_PATH,
    overrides_path: Path = OVERRIDES_PATH,
    weekly_dir: Path = WEEKLY_DIR,
) -> dict[str, Any]:
    products = catalog.load_catalog(catalog_path)
    cap_data = validate_capabilities(capabilities_path)
    release_stats = validate_releases(products, releases_dir)
    changes_count = validate_changes(products, cap_data, releases_dir, changes_dir)
    firsts_count = validate_firsts(products, cap_data, firsts_path, changes_dir)
    overrides_count = validate_overrides(overrides_path)
    weekly_count = validate_weekly(products, cap_data, weekly_dir, changes_dir)
    return {
        "products": len(products),
        "capabilities": len(cap_data["capabilities"]),
        "releases": sum(s["count"] for s in release_stats.values()),
        "changes": changes_count,
        "firsts": firsts_count,
        "overrides": overrides_count,
        "weekly": weekly_count,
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
        f"{summary['releases']} releases, {summary['changes']} changes, "
        f"{summary['firsts']} firsts, {summary['overrides']} overrides, {summary['weekly']} weekly"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
