"""Stage 2 first-appearance candidate gatherer, strong-model adjudicator, and audit report."""

from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date as dt_date
from pathlib import Path
from typing import Any

from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.collect.common import ROOT, content_hash, parse_date, read_yaml, utc_timestamp, write_json
from pipeline.firsts import store as firsts_store
from pipeline.llm import (
    DEFAULT_CACHE_DIR,
    DiskCache,
    LLMError,
    LLMProvider,
    OpenAIProvider,
    TokenUsage,
    estimate_cost_usd,
    load_dotenv,
)
from pipeline.process import store as change_store
from pipeline.process.extract import CAPABILITIES_PATH, RUNS_DIR

STAGE2_PROMPT_VERSION = "stage2-v1"
DEFAULT_STRONG_MODEL = "gpt-6.2-sol"
DEFAULT_STRONG_EFFORT = "low"

VERDICTS = ("first", "pre_coverage", "reject")
CONFIDENCES = ("high", "medium", "low")

STAGE2_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["verdict", "chosen_change_id", "confidence", "reason"],
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "chosen_change_id": {"type": "string"},
        "confidence": {"type": "string", "enum": list(CONFIDENCES)},
        "reason": {"type": "string"},
    },
}


@dataclass(frozen=True)
class EvidenceCell:
    capability_id: str
    capability: dict[str, Any]
    product: catalog.Product
    evidence_count: int
    earliest_date: str
    days_after_coverage_start: int
    candidates: list[dict[str, Any]]


@dataclass
class AdjudicationOutcome:
    capability_id: str
    product_id: str
    verdict: str
    confidence: str
    reason: str
    row: dict[str, Any] | None = None
    usage: TokenUsage = field(default_factory=TokenUsage)
    cost_usd: float = 0.0
    cached: bool = False
    error: str | None = None


def build_stage2_system_prompt() -> str:
    return "\n".join(
        [
            "你是 ChronoLog 的能力演进史审校员。你的任务是根据某产品归档中关于某项能力的最早几条官方更新记录，以及该产品的归档覆盖起点（coverage.start 与 known_gaps），裁定该能力在该产品中的首次出现状态。",
            "",
            "## 三种裁定结论（verdict）",
            "1. `first`：归档中存在明确记录表明该产品在覆盖范围内**首次推出/引入**该能力。",
            "   - 典型信号：原文使用 Introducing / Added support for / Now supports / Launch / 新增 / 推出 / 上线 等推出措辞，或即使作为实验性/Beta 功能首次亮相。",
            "   - `chosen_change_id` 必须从候选列表的 `change_id` 中原样选出最早的那条**真正推出**记录（若更早有一条只是预告或顺带提及而随后一条才正式上线，选首次真正可用的那条；若第一条就是上线，选第一条）。",
            "2. `pre_coverage`：该产品显然具备此能力，但它在 `coverage.start` 之前就已存在，归档中没有其首次发布记录。",
            "   - 典型信号：归档中最早的数条记录全部是对该既有能力的 bug 修复（Fixed...）、细节改进（Improved...）、参数调整、兼容性修复或扩展，没有任何一条是在介绍/推出该能力本身；尤其当该产品 `known_gaps` 说明覆盖起点晚于产品上线日，且最早提及就以理所当然的语气引用该能力时。",
            "   - 例外注意：若某新产品的 `coverage.start` 本身就是早期版本（如 0.0.x / 0.1.0），且最早记录确实在介绍新能力，应判 `first` 而非 `pre_coverage`。",
            "   - `chosen_change_id` 填归档中最早证明该能力已存在的那条候选 `change_id`。",
            "3. `reject`：所有候选记录其实都是 Stage 1 的误归类或边缘提及，不能证明该产品真正具备此能力（严格对照能力定义的 `计入` 与 `反例`）。",
            "   - `chosen_change_id` 填空字符串 `\"\"`。",
            "",
            "## 严格要求",
            "- 严禁编造 `change_id`，只能从下方候选中逐字符复制（或 `reject` 时填空字符串）。",
            "- `reason` 用 1 句客观简洁的中文（15–70 字）说明裁定依据，直接引用原文关键事实（如“首个提及即修复 MCP 连接问题，表明覆盖起点前已支持”或“官方首次宣布推出 Hooks 生命周期回调”）。",
            "- `confidence`：`high`（证据充分明确）、`medium`（略有歧义但倾向清晰）、`low`（难以确定，需人工重点复核）。",
        ]
    )


def build_stage2_user_prompt(cell: EvidenceCell) -> str:
    cap = cell.capability
    prod = cell.product
    cov = prod.coverage
    lines = [
        f"能力：`{cap['id']}`（{cap['name']} / {cap['name_zh']}，tier: {cap['tier']}）",
        f"定义：{cap['definition']}",
        f"计入：{cap['include']}",
        f"反例：{cap['exclude']}",
        f"别名：{', '.join(str(a) for a in (cap.get('aliases') or []))}",
        "",
        f"产品：{prod.name}（`{prod.id}`，form: `{prod.form}`，vendor: {prod.vendor}）",
        f"覆盖起点：{cov.get('start', '')}（最早提及距起点 {cell.days_after_coverage_start} 天）",
        f"覆盖范围：{cov.get('scope', '')}",
        f"已知缺口：{cov.get('known_gaps', '')}",
        f"该能力在归档中累计出现次数：{cell.evidence_count}",
        "",
        "以下为按时间先后挑选的最早候选变化记录：",
    ]
    for idx, ch in enumerate(cell.candidates, 1):
        quote = (ch.get("quote") or "").replace("\r\n", "\n").strip()
        if len(quote) > 600:
            quote = quote[:600] + " [...]"
        lines.extend(
            [
                f"[{idx}] change_id: {ch['id']}",
                f"    date: {ch['date']} | version: {ch.get('version', '')} | level: {ch['level']} | kind: {ch['kind']} | stage1_role: {ch['role']}",
                f"    title: {ch['title']}",
                f"    quote: {quote}",
            ]
        )
    return "\n".join(lines)


def _load_release_id_filter(path: Path) -> set[str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return {str(x) for x in raw if x}
    if isinstance(raw, dict):
        ids: set[str] = set()
        for vals in raw.values():
            if isinstance(vals, list):
                ids.update(str(x) for x in vals if x)
        return ids
    raise ValueError(f"Unsupported release-ids-file JSON structure in {path}")


def gather_evidence(
    products: list[catalog.Product],
    cap_data: dict[str, Any],
    *,
    changes_dir: Path = change_store.CHANGES_DIR,
    releases_dir: Path = release_store.RELEASES_DIR,
    tier: str = "all",
    capability_filter: set[str] | None = None,
    release_ids_filter: set[str] | None = None,
    max_candidates: int = 6,
) -> list[EvidenceCell]:
    """Collect chronological earliest evidence for every applicable (capability, product) cell.

    When ``release_ids_filter`` is provided, only ``(capability, product)`` cells touched by
    at least one change belonging to those release IDs are returned (still carrying full
    chronological evidence for accurate adjudication).
    """
    if release_ids_filter is not None and not release_ids_filter:
        return []
    active_caps = [
        c
        for c in cap_data["capabilities"]
        if c.get("status") == "active"
        and (tier == "all" or c.get("tier") == tier)
        and (capability_filter is None or c["id"] in capability_filter)
    ]
    caps_by_id = {c["id"]: c for c in active_caps}

    cells: list[EvidenceCell] = []
    for prod in products:
        changes = change_store.read_changes(prod.id, changes_dir)
        if not changes:
            continue
        touched_caps: set[str] | None = None
        if release_ids_filter is not None:
            touched_caps = {
                cid
                for ch in changes
                if ch.get("release_id") in release_ids_filter
                for cid in (ch.get("capabilities") or [])
                if cid in caps_by_id
            }
            if not touched_caps:
                continue
        rel_versions = {
            r["id"]: r.get("version", "") for r in release_store.read_releases(prod.id, releases_dir)
        }
        by_cap: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for ch in changes:
            for cid in ch.get("capabilities") or []:
                if touched_caps is not None and cid not in touched_caps:
                    continue
                cap = caps_by_id.get(cid)
                if cap is not None and prod.form in cap["forms"]:
                    by_cap[cid].append(ch)

        cov_start = parse_date(prod.coverage["start"])
        for cid in sorted(by_cap):
            items = sorted(by_cap[cid], key=lambda c: (c["date"], c["id"]))
            # Keep the earliest 4 mentions + earliest 2 explicit first/launch mentions (deduplicated).
            chosen_ids: set[str] = set()
            selected: list[dict[str, Any]] = []
            for ch in items[:4]:
                chosen_ids.add(ch["id"])
                selected.append(ch)
            for ch in items:
                if len(selected) >= max_candidates:
                    break
                if ch["id"] in chosen_ids:
                    continue
                if ch.get("role") == "first" or ch.get("kind") == "launch":
                    chosen_ids.add(ch["id"])
                    selected.append(ch)
            if len(selected) < max_candidates:
                for ch in items:
                    if len(selected) >= max_candidates:
                        break
                    if ch["id"] not in chosen_ids:
                        chosen_ids.add(ch["id"])
                        selected.append(ch)
            selected.sort(key=lambda c: (c["date"], c["id"]))

            enriched = [
                {
                    "id": ch["id"],
                    "release_id": ch["release_id"],
                    "date": ch["date"],
                    "version": rel_versions.get(ch["release_id"], ""),
                    "level": ch["level"],
                    "kind": ch["kind"],
                    "role": ch["role"],
                    "title": ch["title"],
                    "quote": ch["quote"],
                }
                for ch in selected
            ]
            earliest_dt: dt_date = parse_date(items[0]["date"])
            cells.append(
                EvidenceCell(
                    capability_id=cid,
                    capability=caps_by_id[cid],
                    product=prod,
                    evidence_count=len(items),
                    earliest_date=items[0]["date"],
                    days_after_coverage_start=(earliest_dt - cov_start).days,
                    candidates=enriched,
                )
            )
    cells.sort(key=lambda c: (c.capability_id, c.product.id))
    return cells


def adjudicate_cell(
    cell: EvidenceCell,
    *,
    provider: LLMProvider,
    model: str = DEFAULT_STRONG_MODEL,
    reasoning_effort: str | None = DEFAULT_STRONG_EFFORT,
    system_prompt: str | None = None,
    prompt_version: str = STAGE2_PROMPT_VERSION,
    cache: DiskCache | None = None,
    use_cache: bool = True,
) -> AdjudicationOutcome:
    """Adjudicate one (capability, product) cell with strict change_id/date hard guards."""
    sys_prompt = system_prompt if system_prompt is not None else build_stage2_system_prompt()
    user_prompt = build_stage2_user_prompt(cell)
    cache_model = f"{model}@{reasoning_effort}" if reasoning_effort else model
    input_hash = content_hash(sys_prompt, user_prompt)

    data: dict[str, Any] | None = None
    usage = TokenUsage()
    was_cached = False
    if use_cache and cache is not None:
        cached = cache.get(cache_model, prompt_version, input_hash)
        if cached is not None and isinstance(cached.get("data"), dict):
            data = cached["data"]
            usage = TokenUsage.from_dict(cached.get("usage"))
            was_cached = True

    if data is None:
        last_exc: Exception | None = None
        for _attempt in range(2):
            try:
                resp = provider.complete_json(
                    model=model,
                    system=sys_prompt,
                    user=user_prompt,
                    schema_name="chronolog_stage2_first",
                    schema=STAGE2_SCHEMA,
                    max_output_tokens=2048,
                    reasoning_effort=reasoning_effort,
                )
                data = resp.data
                usage = resp.usage
                if cache is not None:
                    cache.set(
                        cache_model,
                        prompt_version,
                        input_hash,
                        {
                            "model": model,
                            "reasoning_effort": reasoning_effort,
                            "resolved_model": resp.resolved_model,
                            "prompt_version": prompt_version,
                            "input_hash": input_hash,
                            "cached_at": utc_timestamp(),
                            "usage": usage.to_dict(),
                            "latency_ms": resp.latency_ms,
                            "data": data,
                        },
                    )
                break
            except LLMError as exc:
                last_exc = exc
        if data is None:
            return AdjudicationOutcome(
                capability_id=cell.capability_id,
                product_id=cell.product.id,
                verdict="error",
                confidence="low",
                reason="",
                error=str(last_exc),
            )

    cost = estimate_cost_usd(model, usage)
    verdict = str(data.get("verdict") or "")
    confidence = str(data.get("confidence") or "low")
    reason = " ".join(str(data.get("reason") or "").split()).strip()
    chosen_id = str(data.get("chosen_change_id") or "").strip()

    if verdict not in VERDICTS:
        return AdjudicationOutcome(
            capability_id=cell.capability_id,
            product_id=cell.product.id,
            verdict="error",
            confidence="low",
            reason=reason,
            usage=usage,
            cost_usd=cost,
            cached=was_cached,
            error=f"invalid verdict {verdict!r}",
        )
    if confidence not in CONFIDENCES:
        confidence = "medium"

    if verdict == "reject":
        return AdjudicationOutcome(
            capability_id=cell.capability_id,
            product_id=cell.product.id,
            verdict="reject",
            confidence=confidence,
            reason=reason,
            row=None,
            usage=usage,
            cost_usd=cost,
            cached=was_cached,
        )

    cands_by_id = {c["id"]: c for c in cell.candidates}
    chosen = cands_by_id.get(chosen_id)
    if chosen is None:
        if verdict == "pre_coverage":
            chosen = cell.candidates[0]
        else:
            return AdjudicationOutcome(
                capability_id=cell.capability_id,
                product_id=cell.product.id,
                verdict="error",
                confidence="low",
                reason=reason,
                usage=usage,
                cost_usd=cost,
                cached=was_cached,
                error=f"hallucinated chosen_change_id {chosen_id!r}",
            )

    row = {
        "capability": cell.capability_id,
        "product": cell.product.id,
        "status": "candidate",
        "change_id": chosen["id"],
        "date": chosen["date"],
        "note": reason,
        "proposed_status": "confirmed" if verdict == "first" else "pre_coverage",
        "confidence": confidence,
        "evidence_count": cell.evidence_count,
    }
    return AdjudicationOutcome(
        capability_id=cell.capability_id,
        product_id=cell.product.id,
        verdict=verdict,
        confidence=confidence,
        reason=reason,
        row=row,
        usage=usage,
        cost_usd=cost,
        cached=was_cached,
    )


def generate_firsts(
    *,
    products_arg: str | None = None,
    capabilities_arg: str | None = None,
    tier: str = "all",
    model: str | None = None,
    reasoning_effort: str | None = None,
    workers: int = 8,
    force: bool = False,
    dry_run: bool = False,
    use_cache: bool = True,
    release_ids_filter: set[str] | None = None,
    progress: bool = False,
    provider: LLMProvider | None = None,
    cache: DiskCache | None = None,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
    changes_dir: Path = change_store.CHANGES_DIR,
    firsts_path: Path = firsts_store.FIRSTS_PATH,
) -> dict[str, Any]:
    load_dotenv()
    resolved_model = model or os.environ.get("CHRONOLOG_MODEL_STRONG") or DEFAULT_STRONG_MODEL
    resolved_effort = (
        reasoning_effort
        if reasoning_effort is not None
        else (os.environ.get("CHRONOLOG_STRONG_REASONING_EFFORT") or DEFAULT_STRONG_EFFORT)
    )
    products = catalog.select(catalog.load_catalog(catalog_path), products_arg)
    cap_data = read_yaml(capabilities_path) or {}
    cap_filter = (
        {c.strip() for c in capabilities_arg.split(",") if c.strip()} if capabilities_arg else None
    )

    existing = firsts_store.read_firsts(firsts_path) if firsts_path.exists() else []
    locked_keys = {
        (r["capability"], r["product"])
        for r in existing
        if r.get("status") in {"confirmed", "pre_coverage"}
    }

    all_cells = gather_evidence(
        products,
        cap_data,
        changes_dir=changes_dir,
        releases_dir=releases_dir,
        tier=tier,
        capability_filter=cap_filter,
        release_ids_filter=release_ids_filter,
    )
    cells = [
        c for c in all_cells if force or (c.capability_id, c.product.id) not in locked_keys
    ]
    skipped_locked = len(all_cells) - len(cells)

    llm_provider = provider if (provider is not None or not cells) else OpenAIProvider()
    disk_cache = cache if cache is not None else DiskCache(DEFAULT_CACHE_DIR)
    sys_prompt = build_stage2_system_prompt()
    t0 = time.monotonic()

    def _run_one(cell: EvidenceCell) -> AdjudicationOutcome:
        assert llm_provider is not None
        return adjudicate_cell(
            cell,
            provider=llm_provider,
            model=resolved_model,
            reasoning_effort=resolved_effort,
            system_prompt=sys_prompt,
            cache=disk_cache,
            use_cache=use_cache,
        )

    outcomes: list[AdjudicationOutcome] = []
    if cells:
        # Warm the prompt cache with cell #1 before fanning out.
        outcomes.append(_run_one(cells[0]))
        rest = cells[1:]
        if workers > 1 and len(rest) > 1:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                outcomes.extend(pool.map(_run_one, rest))
        else:
            outcomes.extend(_run_one(c) for c in rest)

    total_usage = TokenUsage()
    total_cost = 0.0
    cache_hits = 0
    candidate_rows: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    verdict_counts: dict[str, int] = defaultdict(int)

    for out in outcomes:
        total_usage = TokenUsage(
            input_tokens=total_usage.input_tokens + out.usage.input_tokens,
            cached_input_tokens=total_usage.cached_input_tokens + out.usage.cached_input_tokens,
            output_tokens=total_usage.output_tokens + out.usage.output_tokens,
            reasoning_tokens=total_usage.reasoning_tokens + out.usage.reasoning_tokens,
        )
        total_cost += out.cost_usd
        if out.cached:
            cache_hits += 1
        verdict_counts[out.verdict] += 1
        if out.error:
            errors.append(
                {"capability": out.capability_id, "product": out.product_id, "error": out.error}
            )
        elif out.verdict == "reject":
            rejected.append(
                {
                    "capability": out.capability_id,
                    "product": out.product_id,
                    "confidence": out.confidence,
                    "reason": out.reason,
                }
            )
        elif out.row is not None:
            candidate_rows.append(out.row)

    merged, merge_res = firsts_store.merge_candidates(existing, candidate_rows, force=force)
    wrote_file = False
    if not dry_run and candidate_rows:
        wrote_file = firsts_store.write_firsts(merged, firsts_path)

    elapsed = round(time.monotonic() - t0, 2)
    if progress:
        print(
            f"Stage 2 DONE model={resolved_model}@{resolved_effort} cells={len(cells)} "
            f"(skipped_locked={skipped_locked}) verdicts={dict(verdict_counts)} "
            f"cache={cache_hits}/{len(cells)} cost=${total_cost:.4f} wall={elapsed}s",
            flush=True,
        )
    return {
        "finished_at": utc_timestamp(),
        "model": resolved_model,
        "reasoning_effort": resolved_effort,
        "prompt_version": STAGE2_PROMPT_VERSION,
        "tier": tier,
        "dry_run": dry_run,
        "cells_evaluated": len(cells),
        "skipped_locked": skipped_locked,
        "verdict_counts": dict(verdict_counts),
        "cache_hits": cache_hits,
        "usage": total_usage.to_dict(),
        "estimated_cost_usd": round(total_cost, 6),
        "elapsed_sec": elapsed,
        "merge": {
            "total": merge_res.total,
            "added": merge_res.added,
            "updated": merge_res.updated,
            "preserved_human": merge_res.preserved_human,
            "wrote_file": wrote_file,
        },
        "rejected": rejected,
        "errors": errors,
    }


def render_audit_markdown(
    *,
    firsts_path: Path = firsts_store.FIRSTS_PATH,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    changes_dir: Path = change_store.CHANGES_DIR,
    releases_dir: Path = release_store.RELEASES_DIR,
    include_finalized: bool = False,
) -> str:
    """Render a human-readable audit ledger of ``firsts.yaml``."""
    products = {p.id: p for p in catalog.load_catalog(catalog_path)}
    cap_data = read_yaml(capabilities_path) or {}
    caps = {c["id"]: c for c in cap_data["capabilities"]}
    rows = firsts_store.read_firsts(firsts_path)

    changes_by_id: dict[str, dict[str, Any]] = {}
    release_urls: dict[str, str] = {}
    for pid in products:
        for r in release_store.read_releases(pid, releases_dir):
            release_urls[r["id"]] = r["url"]
        for ch in change_store.read_changes(pid, changes_dir):
            changes_by_id[ch["id"]] = ch

    by_status: dict[str, int] = defaultdict(int)
    by_prop: dict[str, int] = defaultdict(int)
    for r in rows:
        by_status[r["status"]] += 1
        if r["status"] == "candidate":
            by_prop[str(r.get("proposed_status") or "confirmed")] += 1

    lines = [
        "# 首次出现记录审校台账（Stage 2）",
        "",
        f"- 总条目：{len(rows)}（`confirmed`: {by_status['confirmed']}，`pre_coverage`: {by_status['pre_coverage']}，`candidate`: {by_status['candidate']}）",
    ]
    if by_status["candidate"]:
        lines.append(
            f"- 待审候选中：建议确认为首次发布 `{by_prop['confirmed']}` 项，建议标为覆盖前 `{by_prop['pre_coverage']}` 项。"
        )
    lines.append("")

    for tier_label, tier_key in (("核心层（30 项，矩阵默认展示）", "core"), ("扩展层（30 项，默认折叠）", "extended")):
        tier_rows = [
            r
            for r in rows
            if caps.get(r["capability"], {}).get("tier") == tier_key
            and (include_finalized or r["status"] == "candidate")
        ]
        lines.append(f"## {tier_label}（{len(tier_rows)} 项）")
        lines.append("")
        if not tier_rows:
            lines.append("无待审候选。")
            lines.append("")
            continue
        lines.append("| 能力 | 产品 | 状态 | 日期 | 证据标题与裁定依据 |")
        lines.append("|---|---|---|---|---|")
        for r in tier_rows:
            cap = caps[r["capability"]]
            prod = products[r["product"]]
            ch = changes_by_id.get(r.get("change_id", ""), {})
            url = release_urls.get(ch.get("release_id", ""), "")
            title = ch.get("title", r.get("change_id", ""))
            title_cell = f"[{title}]({url})" if url else title
            note = (r.get("note") or "").replace("|", "\\|")
            title_cell = title_cell.replace("|", "\\|")
            status_cell = (
                f"`candidate→{r.get('proposed_status', 'confirmed')}` ({r.get('confidence', '')})"
                if r["status"] == "candidate"
                else f"`{r['status']}`"
            )
            lines.append(
                f"| `{cap['id']}` ({cap['name_zh']}) | {prod.name} | {status_cell} "
                f"| {r.get('date', '')} | {title_cell} — {note} |"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.firsts", description=__doc__)
    parser.add_argument("--products", help="comma-separated product ids (default: all)")
    parser.add_argument("--capabilities", help="comma-separated capability ids (default: all)")
    parser.add_argument("--tier", choices=("all", "core", "extended"), default="all")
    parser.add_argument("--model", help=f"strong OpenAI model (default: {DEFAULT_STRONG_MODEL})")
    parser.add_argument("--reasoning-effort", help=f"reasoning_effort (default: {DEFAULT_STRONG_EFFORT})")
    parser.add_argument("--workers", type=int, default=8, help="concurrent workers (default: 8)")
    parser.add_argument("--force", action="store_true", help="re-evaluate locked confirmed/pre_coverage rows")
    parser.add_argument("--dry-run", action="store_true", help="adjudicate without writing data/firsts.yaml")
    parser.add_argument("--no-cache", action="store_true", help="bypass disk cache")
    parser.add_argument(
        "--release-ids-file",
        help="JSON file from `pipeline.collect --changed-ids-out` restricting Stage 2 to newly touched (capability, product) pairs",
    )
    parser.add_argument("--audit-md", help="optional path to write a Markdown audit summary")
    args = parser.parse_args(argv)

    release_ids_filter = (
        _load_release_id_filter(Path(args.release_ids_file)) if args.release_ids_file else None
    )
    report = generate_firsts(
        products_arg=args.products,
        capabilities_arg=args.capabilities,
        tier=args.tier,
        model=args.model,
        reasoning_effort=args.reasoning_effort,
        workers=args.workers,
        force=args.force,
        dry_run=args.dry_run,
        use_cache=not args.no_cache,
        release_ids_filter=release_ids_filter,
        progress=True,
    )
    stamp = report["finished_at"].replace(":", "").replace("-", "")
    write_json(RUNS_DIR / f"firsts-{stamp}.json", report)
    if args.audit_md:
        Path(args.audit_md).write_text(render_audit_markdown(), encoding="utf-8")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
