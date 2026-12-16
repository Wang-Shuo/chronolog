"""Change store: one JSONL file per product under ``data/changes/``.

Records stay sorted by ``(date, id)`` with fixed key order. Human reviews in
``data/overrides.yaml`` are always applied on top of LLM output and are never
overwritten by re-running the pipeline.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from pipeline.collect.common import ROOT, read_yaml

CHANGES_DIR = ROOT / "data" / "changes"
OVERRIDES_PATH = ROOT / "data" / "overrides.yaml"
KEY_ORDER = (
    "id",
    "release_id",
    "product",
    "date",
    "title",
    "quote",
    "quote_span",
    "level",
    "kind",
    "capabilities",
    "role",
    "proposed_capabilities",
    "llm",
    "review",
)
OVERRIDE_FIELDS = ("title", "level", "kind", "capabilities", "role")


def path_for(product_id: str, root: Path = CHANGES_DIR) -> Path:
    return root / f"{product_id}.jsonl"


def _ordered(record: dict[str, Any]) -> dict[str, Any]:
    unknown = set(record) - set(KEY_ORDER)
    if unknown:
        raise ValueError(f"unknown change keys: {sorted(unknown)}")
    return {key: record[key] for key in KEY_ORDER if key in record}


def read_changes(product_id: str, root: Path = CHANGES_DIR) -> list[dict[str, Any]]:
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


def write_changes(product_id: str, rows: Iterable[dict[str, Any]], root: Path = CHANGES_DIR) -> bool:
    ordered = sorted((_ordered(r) for r in rows), key=lambda r: (r["date"], r["id"]))
    ids = [r["id"] for r in ordered]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate change ids for {product_id}")
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered)
    path = path_for(product_id, root)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".jsonl.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return True


def load_overrides(path: Path = OVERRIDES_PATH) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    data = read_yaml(path) or {}
    overrides = data.get("overrides") or {}
    return dict(overrides) if isinstance(overrides, dict) else {}


def apply_overrides(
    changes: Iterable[dict[str, Any]],
    overrides: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Apply ``data/overrides.yaml`` on top of extracted changes.

    An override with ``skip: true`` suppresses the change completely. Other
    overrides patch allowed editorial fields and mark ``review.status = "human"``.
    """
    out: list[dict[str, Any]] = []
    for change in changes:
        ov = overrides.get(change["id"])
        if not ov:
            out.append(change)
            continue
        if ov.get("skip"):
            continue
        patched = dict(change)
        for field_name in OVERRIDE_FIELDS:
            if field_name in ov and ov[field_name] is not None:
                patched[field_name] = ov[field_name]
        if not patched.get("capabilities"):
            patched["role"] = "none"
        patched["review"] = {
            "status": "human",
            "by": ov.get("reviewed_by") or "author",
            "at": ov.get("reviewed_at"),
        }
        out.append(patched)
    return out


@dataclass
class ChangeMergeResult:
    product: str
    releases_processed: int = 0
    written_changes: int = 0
    changed_file: bool = False
    preserved_human: int = 0


def _retain_quote_ids(
    existing: list[dict[str, Any]],
    incoming: list[dict[str, Any]],
    processed: set[str],
    overrides: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep the initial span-derived ID when an upstream edit moves a unique quote.

    A subsequent extraction still generates the ID for the current span, so
    reconcile by exact text even on reruns where the stored span is up to date.
    Never displace another record or redirect an override on the generated ID.
    """
    previous: dict[tuple[str, str], dict[str, Any] | None] = {}
    for row in existing:
        if row["release_id"] in processed and row.get("quote"):
            key = (row["release_id"], row["quote"])
            previous[key] = None if key in previous else row

    old_ids = {row["id"] for row in existing}
    new_ids = Counter(row["id"] for row in incoming)
    counts = Counter((row["release_id"], row["quote"]) for row in incoming)
    result = []
    for row in incoming:
        key = (row["release_id"], row["quote"])
        old = previous.get(key)
        if (
            old is not None and counts[key] == 1
            and old["id"] not in new_ids and new_ids[row["id"]] == 1
            and row["id"] not in old_ids and row["id"] not in overrides
        ):
            row = {**row, "id": old["id"]}
            if (old.get("review") or {}).get("status") == "human" and old["id"] not in overrides:
                # A standalone human edit has no override file to restore its fields.
                row = {**old, "quote_span": row["quote_span"], "llm": row["llm"]}
        result.append(row)
    return result


def merge_for_releases(
    product_id: str,
    processed_release_ids: set[str],
    incoming_changes: list[dict[str, Any]],
    *,
    overrides: dict[str, dict[str, Any]] | None = None,
    root: Path = CHANGES_DIR,
) -> ChangeMergeResult:
    """Replace auto-generated changes for ``processed_release_ids`` while keeping others.

    Any existing change with ``review.status == "human"`` that was NOT reproduced
    by the LLM (or has an override entry) is preserved so LLM re-runs never lose
    human review decisions.
    """
    ov = overrides if overrides is not None else load_overrides()
    existing = read_changes(product_id, root)
    incoming_changes = _retain_quote_ids(existing, incoming_changes, processed_release_ids, ov)
    kept: list[dict[str, Any]] = []
    preserved_human = 0
    incoming_ids = {c["id"] for c in incoming_changes}

    for row in existing:
        if row["release_id"] not in processed_release_ids:
            kept.append(row)
        elif (row.get("review") or {}).get("status") == "human" and row["id"] not in incoming_ids:
            # Keep manually reviewed records even if a new model run didn't emit the span.
            if not (ov.get(row["id"]) or {}).get("skip"):
                kept.append(row)
                preserved_human += 1

    patched_incoming = apply_overrides(incoming_changes, ov)
    combined = kept + patched_incoming
    changed = write_changes(product_id, combined, root)
    return ChangeMergeResult(
        product=product_id,
        releases_processed=len(processed_release_ids),
        written_changes=len(patched_incoming),
        changed_file=changed,
        preserved_human=preserved_human,
    )
