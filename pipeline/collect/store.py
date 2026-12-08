"""Release store: one JSON Lines file per product under ``data/releases/``.

Records are kept sorted by ``(date, id)`` with a fixed key order, so an
unchanged upstream produces byte-identical files (idempotent runs) and new
releases show up as appended lines in a diff.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from pipeline.collect.common import ROOT, content_hash

RELEASES_DIR = ROOT / "data" / "releases"
KEY_ORDER = ("id", "product", "date", "version", "title", "url", "source_type",
             "content_hash", "first_seen", "missing_since", "body")


def to_record(release: dict[str, Any], first_seen: str) -> dict[str, Any]:
    """Convert a collector release (v1 shape) into a v2 store record."""
    title = release.get("title") or release.get("version") or "Release"
    version = release.get("version") or title
    body = release.get("body") or ""
    return {
        "id": release["release_id"],
        "product": release["product"],
        "date": release["date"],
        "version": version,
        "title": title,
        "url": release.get("source_url") or "",
        "source_type": release.get("source_type") or "",
        "content_hash": content_hash(title, version, body),
        "first_seen": first_seen,
        "body": body,
    }


def _ordered(record: dict[str, Any]) -> dict[str, Any]:
    unknown = set(record) - set(KEY_ORDER)
    if unknown:
        raise ValueError(f"unknown release keys: {sorted(unknown)}")
    return {key: record[key] for key in KEY_ORDER if key in record and record[key] is not None}


def path_for(product_id: str, root: Path = RELEASES_DIR) -> Path:
    return root / f"{product_id}.jsonl"


def read_releases(product_id: str, root: Path = RELEASES_DIR) -> list[dict[str, Any]]:
    path = path_for(product_id, root)
    if not path.exists():
        return []
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{number}: invalid JSON") from exc
    return rows


def write_releases(product_id: str, rows: Iterable[dict[str, Any]], root: Path = RELEASES_DIR) -> bool:
    """Write rows sorted by (date, id). Returns True when the file content changed."""
    ordered = sorted((_ordered(r) for r in rows), key=lambda r: (r["date"], r["id"]))
    ids = [r["id"] for r in ordered]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate release ids for {product_id}")
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered)
    path = path_for(product_id, root)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".jsonl.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return True


@dataclass
class MergeResult:
    product: str
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    suspect: list[str] = field(default_factory=list)
    changed_file: bool = False

    def summary(self) -> dict[str, Any]:
        return {"product": self.product, "added": len(self.added), "updated": len(self.updated),
                "missing": len(self.missing), "suspect": self.suspect, "changed_file": self.changed_file}


SHRINK_RATIO = 0.6
SHRINK_MIN_CHARS = 200


def _degraded(old: dict[str, Any], new: dict[str, Any]) -> bool:
    """A re-collected body that lost most of its text is a parser or page regression."""
    old_len, new_len = len(old.get("body", "")), len(new.get("body", ""))
    return old_len >= SHRINK_MIN_CHARS and new_len < old_len * SHRINK_RATIO


def merge(
    product_id: str,
    incoming: list[dict[str, Any]],
    *,
    today: str,
    complete: bool = False,
    root: Path = RELEASES_DIR,
) -> MergeResult:
    """Merge collected releases into the store.

    New ids are added with ``first_seen=today``. A changed ``content_hash``
    updates the record but keeps ``first_seen``. Records absent from the batch
    are never deleted; when the batch is a ``complete`` traversal of the source,
    they get ``missing_since`` (and lose it again if they reappear).
    """
    result = MergeResult(product_id)
    existing = {r["id"]: r for r in read_releases(product_id, root)}
    seen: set[str] = set()
    for release in incoming:
        if release["product"] != product_id:
            raise ValueError(f"release {release['release_id']} belongs to {release['product']}")
        record = to_record(release, today)
        seen.add(record["id"])
        old = existing.get(record["id"])
        if old is None:
            existing[record["id"]] = record
            result.added.append(record["id"])
            continue
        record["first_seen"] = old["first_seen"]
        # A dropped URL fragment is not a new location: keep the more precise link.
        if old.get("url", "").startswith(record["url"] + "#"):
            record["url"] = old["url"]
        if old.get("content_hash") != record["content_hash"] and _degraded(old, record):
            # Never let a shorter re-collection overwrite archived evidence; report it.
            result.suspect.append(record["id"])
            record = {**old, **({"url": record["url"]} if record["url"] != old.get("url") else {})}
            record.pop("missing_since", None)
            existing[record["id"]] = record
            continue
        if old.get("content_hash") != record["content_hash"] or old.get("url") != record["url"]:
            result.updated.append(record["id"])
            existing[record["id"]] = record
        elif "missing_since" in old:
            existing[record["id"]] = {k: v for k, v in old.items() if k != "missing_since"}
    if complete:
        for rid, row in existing.items():
            if rid not in seen and "missing_since" not in row:
                row["missing_since"] = today
                result.missing.append(rid)
    result.changed_file = write_releases(product_id, existing.values(), root)
    return result
