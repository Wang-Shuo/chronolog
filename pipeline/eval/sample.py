"""Stratified 50-release benchmark sampler for M2 model selection.

Produces a frozen, version-controlled list in ``data/eval/sample_50.yaml``
covering all 22 products, all 6 product forms, English & Chinese changelogs,
short/medium/long/mega sizes, flagship launches, and known semantic traps.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from pipeline.collect import catalog, store
from pipeline.collect.common import ROOT

EVAL_DIR = ROOT / "data" / "eval"
SAMPLE_PATH = EVAL_DIR / "sample_50.yaml"

# Hand-picked anchor releases (traps, flagships, Chinese edge cases).
ANCHORS: list[tuple[str, str, str]] = [
    ("codex-cli", "codex-cli-2026-04-23-rust-v0-123-0-github-312509536-cebe4f18", "trap:ram-memory"),
    ("claude-code", "claude-code-2026-10-07-v2-1-293-github-405988533-66d1bb8d", "trap:ram-memory"),
    ("cursor", "cursor-2026-07-22-cursor-router-https-cursor-com-changelog-router-af8c2ac4", "trap:auto-model-vs-autonomy"),
    ("claude", "claude-2026-02-05-2026-02-05-46bfa67d", "trap:coding-skills-homonym"),
    ("github-copilot-cli", "github-copilot-cli-2026-03-03-v0-0-421-github-292666876-368c942d", "trap:git-hooks"),
    ("qoder-cn", "qoder-cn-2025-07-19-2-5-15-12669b14", "trap:pure-bugfix-zh"),
    ("cursor", "cursor-2026-10-20-agent-sdk-https-cursor-com-changelog-agent-sdk-00fcb04c", "flagship:agent-sdk"),
    ("chatgpt", "chatgpt-2026-10-26-gpt-6-1-terra-d321b573", "flagship:model-launch"),
    ("claude", "claude-2026-11-20-plugins-page-ab0b0e24", "flagship:plugins-page"),
    ("opencode", "opencode-2026-10-30-v2-2-3-0c0c59eb", "flagship:permission-rules"),
    ("devin", "devin-2026-12-04-2026-12-04-c5ed685b", "flagship:design-mode-plugins"),
]


def size_bucket(length: int) -> str:
    if length < 500:
        return "short"
    if length < 5000:
        return "medium"
    if length <= 14000:
        return "long"
    return "mega"


def build_sample(target_size: int = 50) -> list[dict[str, Any]]:
    products = catalog.load_catalog()
    by_id = {p.id: p for p in products}
    all_releases = {p.id: store.read_releases(p.id) for p in products}

    selected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    counts: dict[str, int] = {p.id: 0 for p in products}

    def add(pid: str, rel: dict[str, Any], stratum: str) -> None:
        if rel["id"] in seen_ids:
            return
        seen_ids.add(rel["id"])
        counts[pid] += 1
        selected.append(
            {
                "release_id": rel["id"],
                "product": pid,
                "form": by_id[pid].form,
                "date": rel["date"],
                "version": rel["version"],
                "chars": len(rel["body"]),
                "size_bucket": size_bucket(len(rel["body"])),
                "stratum": stratum,
            }
        )

    # 1. Include all curated anchors.
    for pid, rid, stratum in ANCHORS:
        rel = next(r for r in all_releases[pid] if r["id"] == rid)
        add(pid, rel, stratum)

    # 2. Ensure at least 3 mega (>14K) releases across different products to test chunking.
    for pid in ("claude-code", "orca", "t3-code"):
        megas = [r for r in reversed(all_releases[pid]) if 16000 <= len(r["body"]) <= 35000 and r["id"] not in seen_ids]
        if not megas:
            megas = [r for r in reversed(all_releases[pid]) if len(r["body"]) > 14000 and r["id"] not in seen_ids]
        if megas:
            add(pid, megas[0], "size:mega")

    # 3. Guarantee every one of the 22 products has at least 2 releases (1 recent + 1 older/diverse).
    for product in products:
        rs = [r for r in all_releases[product.id] if len(r["body"].strip()) >= 40 and r["id"] not in seen_ids]
        if not rs:
            continue
        # Recent release (prefer second-newest to diversify from smoke test, else newest)
        if counts[product.id] < 2:
            recent_pick = rs[-2] if len(rs) >= 2 else rs[-1]
            add(product.id, recent_pick, f"recent:{product.form}")
        # Mid-history release (for historical/first-appearance diversity)
        if counts[product.id] < 2:
            mid_candidates = [r for r in rs if r["id"] not in seen_ids]
            if mid_candidates:
                mid_pick = mid_candidates[len(mid_candidates) // 2]
                add(product.id, mid_pick, f"mid:{product.form}")

    # 4. Fill remaining slots up to target_size with diverse Chinese & orchestrator/assistant releases.
    fill_order = ["codebuddy-code", "cindy", "qoder-cn", "gemini-cli", "windsurf", "cline", "openhands", "kimi-code", "qoder", "google-antigravity"]
    for pid in fill_order:
        if len(selected) >= target_size:
            break
        rs = [r for r in all_releases[pid] if 300 <= len(r["body"]) <= 12000 and r["id"] not in seen_ids]
        if rs:
            pick = rs[(len(rs) * 3) // 4]
            add(pid, pick, f"diverse:{by_id[pid].form}")

    return selected[:target_size]


def main() -> int:
    sample = build_sample(50)
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLE_PATH.write_text(
        "# ChronoLog M2 分层评测样本（50 条发布，覆盖全部 22 产品、6 形态、中英文与语义反例）\n"
        + yaml.safe_dump({"releases": sample}, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    import collections
    print(f"Wrote {len(sample)} releases to {SAMPLE_PATH}")
    print("Products covered:", len({r["product"] for r in sample}))
    print("Forms:", dict(collections.Counter(r["form"] for r in sample)))
    print("Sizes:", dict(collections.Counter(r["size_bucket"] for r in sample)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
