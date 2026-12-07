"""Read, merge, and atomically write ``data/firsts.yaml``."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from pipeline.collect.common import ROOT, read_yaml

FIRSTS_PATH = ROOT / "data" / "firsts.yaml"

HEADER = """# 能力 × 产品的首次出现记录（由 Stage 2 候选生成与人工确认维护）
#
# 状态说明：
#   - confirmed:    已人工确认的首次出现（矩阵展示 date，必须指向有效 change_id 与原文）
#   - pre_coverage: 能力早于该产品 coverage.start 已存在（矩阵展示“覆盖前”）
#   - candidate:    Stage 2 待人工审核的候选（不展示在公开矩阵中）
#
"""

KEY_ORDER = (
    "capability",
    "product",
    "status",
    "change_id",
    "date",
    "note",
    "proposed_status",
    "confidence",
    "evidence_count",
)


@dataclass(frozen=True)
class MergeFirstsResult:
    total: int
    added: int
    updated: int
    preserved_human: int
    changed_file: bool


def _ordered_row(row: dict[str, Any]) -> dict[str, Any]:
    out = {k: row[k] for k in KEY_ORDER if k in row and row[k] is not None}
    for k, v in row.items():
        if k not in out and v is not None:
            out[k] = v
    return out


def read_firsts(path: Path = FIRSTS_PATH) -> list[dict[str, Any]]:
    data = read_yaml(path) or {}
    rows = data.get("firsts") or []
    return [dict(r) for r in rows]


def write_firsts(rows: list[dict[str, Any]], path: Path = FIRSTS_PATH) -> bool:
    ordered = sorted(
        (_ordered_row(r) for r in rows),
        key=lambda r: (str(r.get("capability", "")), str(r.get("product", ""))),
    )
    if ordered:
        body = yaml.safe_dump(
            {"firsts": ordered},
            allow_unicode=True,
            sort_keys=False,
            width=120,
        )
    else:
        body = "firsts: []\n"
    text = HEADER + body
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return True


def merge_candidates(
    existing: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    *,
    force: bool = False,
) -> tuple[list[dict[str, Any]], MergeFirstsResult]:
    """Merge Stage 2 candidates into existing ``firsts.yaml`` rows.

    Human-decided entries (``confirmed`` or ``pre_coverage``) are always
    preserved unless ``force=True``.
    """
    by_key: dict[tuple[str, str], dict[str, Any]] = {
        (r["capability"], r["product"]): dict(r) for r in existing
    }
    added = 0
    updated = 0
    preserved_human = 0

    for cand in candidates:
        key = (cand["capability"], cand["product"])
        prev = by_key.get(key)
        if prev is not None and prev.get("status") in {"confirmed", "pre_coverage"} and not force:
            preserved_human += 1
            continue
        if prev is None:
            by_key[key] = _ordered_row(cand)
            added += 1
        elif _ordered_row(prev) != _ordered_row(cand):
            by_key[key] = _ordered_row(cand)
            updated += 1

    merged = sorted(by_key.values(), key=lambda r: (r["capability"], r["product"]))
    return merged, MergeFirstsResult(
        total=len(merged),
        added=added,
        updated=updated,
        preserved_human=preserved_human,
        changed_file=(added > 0 or updated > 0),
    )
