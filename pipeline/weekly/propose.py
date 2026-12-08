"""Stage 3: propose candidate capabilities from unmapped major/notable changes in a week."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from pipeline.collect import catalog
from pipeline.collect.common import content_hash, read_yaml, utc_timestamp
from pipeline.firsts.adjudicate import DEFAULT_STRONG_EFFORT, DEFAULT_STRONG_MODEL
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
from pipeline.process.extract import CAPABILITIES_PATH
from pipeline.weekly import parse_iso_week

STAGE3_PROMPT_VERSION = "stage3-v1"

STAGE3_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["candidate_capabilities", "alias_suggestions"],
    "properties": {
        "candidate_capabilities": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": [
                    "id",
                    "name",
                    "name_zh",
                    "group",
                    "tier",
                    "forms",
                    "aliases",
                    "definition",
                    "include",
                    "exclude",
                    "evidence_change_ids",
                    "rationale",
                ],
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "name_zh": {"type": "string"},
                    "group": {"type": "string"},
                    "tier": {"type": "string", "enum": ["core", "extended"]},
                    "forms": {
                        "type": "array",
                        "items": {"type": "string", "enum": list(catalog.FORMS)},
                    },
                    "aliases": {"type": "array", "items": {"type": "string"}},
                    "definition": {"type": "string"},
                    "include": {"type": "string"},
                    "exclude": {"type": "string"},
                    "evidence_change_ids": {"type": "array", "items": {"type": "string"}},
                    "rationale": {"type": "string"},
                },
            },
        },
        "alias_suggestions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["capability_id", "suggested_alias", "evidence_change_ids", "rationale"],
                "properties": {
                    "capability_id": {"type": "string"},
                    "suggested_alias": {"type": "string"},
                    "evidence_change_ids": {"type": "array", "items": {"type": "string"}},
                    "rationale": {"type": "string"},
                },
            },
        },
    },
}


@dataclass
class ProposalResult:
    week: str
    range: tuple[str, str]
    unmapped_count: int
    candidates: list[dict[str, Any]] = field(default_factory=list)
    alias_suggestions: list[dict[str, Any]] = field(default_factory=list)
    dropped: list[dict[str, str]] = field(default_factory=list)
    applied_ids: list[str] = field(default_factory=list)
    model: str = DEFAULT_STRONG_MODEL
    reasoning_effort: str | None = DEFAULT_STRONG_EFFORT
    usage: TokenUsage = field(default_factory=TokenUsage)
    cost_usd: float = 0.0
    cached: bool = False
    elapsed_sec: float = 0.0
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "week": self.week,
            "range": list(self.range),
            "unmapped_count": self.unmapped_count,
            "candidates": self.candidates,
            "alias_suggestions": self.alias_suggestions,
            "dropped": self.dropped,
            "applied_ids": self.applied_ids,
            "model": self.model,
            "reasoning_effort": self.reasoning_effort,
            "usage": self.usage.to_dict(),
            "cost_usd": round(self.cost_usd, 6),
            "cached": self.cached,
            "elapsed_sec": self.elapsed_sec,
            "error": self.error,
        }


def gather_unmapped_changes(
    week_id: str,
    products: list[catalog.Product],
    *,
    changes_dir: Path = change_store.CHANGES_DIR,
    levels: tuple[str, ...] = ("major", "notable"),
    max_items: int = 80,
) -> tuple[tuple[str, str], list[dict[str, Any]]]:
    """Return unmapped major/notable changes within ``week_id`` (Mon–Sun)."""
    monday, sunday = parse_iso_week(week_id)
    start_iso, end_iso = monday.isoformat(), sunday.isoformat()
    level_rank = {"major": 0, "notable": 1, "routine": 2}
    unmapped: list[dict[str, Any]] = []
    for prod in products:
        for ch in change_store.read_changes(prod.id, changes_dir):
            if not (start_iso <= ch["date"] <= end_iso):
                continue
            if ch.get("capabilities"):
                continue
            if ch.get("level") not in levels:
                continue
            unmapped.append(ch)
    unmapped.sort(key=lambda c: (level_rank.get(c["level"], 9), c["date"], c["id"]))
    return (start_iso, end_iso), unmapped[:max_items]


def build_stage3_system_prompt(cap_data: dict[str, Any]) -> str:
    group_lines = [f"- `{g['id']}`: {g['name']}" for g in cap_data.get("groups", [])]
    cap_lines = [
        f"- `{c['id']}` ({c['name']} / {c['name_zh']}, {c['group']}, {c['status']}): {c['definition']}"
        for c in cap_data.get("capabilities", [])
    ]
    return "\n".join(
        [
            "你是 ChronoLog 的能力分类架构师。你的任务是审阅本周未能归入现有能力清单的 `major` / `notable` 产品变化，判断是否应该：",
            "1. 向能力注册表提议**新的候选能力**（`candidate_capabilities`），仅当它代表一项**跨产品可迁移的通用产品能力**（而不是某个产品的专属模型版本号、特定 UI 微调、价格变动、Bug 修复或单一厂商专属功能）；",
            "2. 或向现有能力补充**别名合并建议**（`alias_suggestions`），如果某条变化其实属于现有能力但因术语不同被漏归。",
            "",
            "## 宁缺毋滥原则",
            "- 绝大多数未归类变化（例如新模型接入、定价调整、普通 CLI 标志、特定集成修复）**不应该**触发新能力提议；如果本周没有值得新增的跨产品能力，请直接返回空数组 `[]`。",
            "- 提议的新能力 `id` 必须是小写 kebab-case（如 `voice-interruption`），不得与已有能力 ID 重复。",
            "- `group` 必须严格从下方分组 ID 中选择；`forms` 必须从 `cli | ide | desktop | cloud | orchestrator | assistant` 中选择。",
            "- `evidence_change_ids` 必须逐字符复制下方列表中的 `change_id`，严禁编造。",
            "- 每次提议不超过 3 项候选能力、不超过 5 项别名建议。",
            "",
            "## 现有分组",
            *group_lines,
            "",
            "## 现有能力清单",
            *cap_lines,
        ]
    )


def build_stage3_user_prompt(
    week_id: str,
    date_range: tuple[str, str],
    unmapped: list[dict[str, Any]],
    products_by_id: dict[str, catalog.Product],
) -> str:
    lines = [
        f"周次：{week_id}（{date_range[0]} 至 {date_range[1]}）",
        f"本周未归类 major/notable 变化共 {len(unmapped)} 条：",
        "",
    ]
    for idx, ch in enumerate(unmapped, 1):
        prod = products_by_id.get(ch["product"])
        pname = f"{prod.name} ({prod.form})" if prod else ch["product"]
        quote = " ".join((ch.get("quote") or "").split())
        if len(quote) > 280:
            quote = quote[:280] + "…"
        lines.append(
            f"[{idx}] change_id: {ch['id']} | product: {pname} | date: {ch['date']} | level: {ch['level']} | kind: {ch['kind']}"
        )
        lines.append(f"    title: {ch['title']}")
        lines.append(f"    quote: {quote}")
    return "\n".join(lines)


def _apply_candidates_to_yaml(
    candidates: list[dict[str, Any]],
    capabilities_path: Path,
) -> list[str]:
    """Append validated ``status: candidate`` entries to ``data/capabilities.yaml`` safely."""
    if not candidates:
        return []
    raw_text = capabilities_path.read_text(encoding="utf-8")
    existing = yaml.safe_load(raw_text) or {}
    existing_ids = {c["id"] for c in existing.get("capabilities", [])}

    new_entries: list[dict[str, Any]] = []
    for cand in candidates:
        if cand["id"] in existing_ids:
            continue
        new_entries.append(
            {
                "id": cand["id"],
                "name": cand["name"],
                "name_zh": cand["name_zh"],
                "group": cand["group"],
                "tier": cand["tier"],
                "status": "candidate",
                "forms": list(cand["forms"]),
                "aliases": list(cand["aliases"]),
                "definition": cand["definition"],
                "include": cand["include"],
                "exclude": cand["exclude"],
            }
        )
    if not new_entries:
        return []

    # Match the existing indentation of sequence items under `capabilities:` (0 or 2 spaces).
    indent = "  "
    in_caps = False
    for line in raw_text.splitlines():
        if line.startswith("capabilities:"):
            in_caps = True
            continue
        if in_caps and line.lstrip().startswith("- "):
            indent = line[: len(line) - len(line.lstrip())]
            break

    block = yaml.safe_dump(
        new_entries,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=100,
    )
    indented = "\n".join(f"{indent}{line}" if line else "" for line in block.splitlines())
    updated = (
        raw_text.rstrip()
        + f"\n\n{indent}# Stage 3 candidate proposals (pending human activation)\n"
        + indented
        + "\n"
    )
    # Self-check YAML validity before writing.
    yaml.safe_load(updated)
    tmp = capabilities_path.with_suffix(capabilities_path.suffix + ".tmp")
    tmp.write_text(updated, encoding="utf-8")
    tmp.replace(capabilities_path)
    return [e["id"] for e in new_entries]


def propose_capabilities(
    week_id: str,
    *,
    model: str | None = None,
    reasoning_effort: str | None = None,
    apply_candidates: bool = False,
    use_cache: bool = True,
    provider: LLMProvider | None = None,
    cache: DiskCache | None = None,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    changes_dir: Path = change_store.CHANGES_DIR,
) -> ProposalResult:
    """Run Stage 3 capability proposal for ``week_id`` with strict schema & ID guards."""
    load_dotenv()
    resolved_model = model or os.environ.get("CHRONOLOG_MODEL_STRONG") or DEFAULT_STRONG_MODEL
    resolved_effort = (
        reasoning_effort
        if reasoning_effort is not None
        else (os.environ.get("CHRONOLOG_STRONG_REASONING_EFFORT") or DEFAULT_STRONG_EFFORT)
    )
    products = catalog.load_catalog(catalog_path)
    products_by_id = {p.id: p for p in products}
    cap_data = read_yaml(capabilities_path) or {}
    group_ids = {g["id"] for g in cap_data.get("groups", [])}
    existing_ids = {c["id"] for c in cap_data.get("capabilities", [])}
    active_ids = {c["id"] for c in cap_data.get("capabilities", []) if c.get("status") == "active"}

    date_range, unmapped = gather_unmapped_changes(week_id, products, changes_dir=changes_dir)
    if not unmapped:
        return ProposalResult(
            week=week_id,
            range=date_range,
            unmapped_count=0,
            model=resolved_model,
            reasoning_effort=resolved_effort,
        )

    valid_change_ids = {c["id"] for c in unmapped}
    sys_prompt = build_stage3_system_prompt(cap_data)
    user_prompt = build_stage3_user_prompt(week_id, date_range, unmapped, products_by_id)
    cache_model = f"{resolved_model}@{resolved_effort}" if resolved_effort else resolved_model
    input_hash = content_hash(sys_prompt, user_prompt)
    disk_cache = cache if cache is not None else DiskCache(DEFAULT_CACHE_DIR)

    t0 = time.monotonic()
    data: dict[str, Any] | None = None
    usage = TokenUsage()
    was_cached = False
    if use_cache:
        cached = disk_cache.get(cache_model, STAGE3_PROMPT_VERSION, input_hash)
        if cached is not None and isinstance(cached.get("data"), dict):
            data = cached["data"]
            usage = TokenUsage.from_dict(cached.get("usage"))
            was_cached = True

    if data is None:
        llm_provider = provider or OpenAIProvider()
        last_exc: Exception | None = None
        for _attempt in range(2):
            try:
                resp = llm_provider.complete_json(
                    model=resolved_model,
                    system=sys_prompt,
                    user=user_prompt,
                    schema_name="chronolog_stage3_proposals",
                    schema=STAGE3_SCHEMA,
                    max_output_tokens=4096,
                    reasoning_effort=resolved_effort,
                )
                data = resp.data
                usage = resp.usage
                disk_cache.set(
                    cache_model,
                    STAGE3_PROMPT_VERSION,
                    input_hash,
                    {
                        "model": resolved_model,
                        "reasoning_effort": resolved_effort,
                        "resolved_model": resp.resolved_model,
                        "prompt_version": STAGE3_PROMPT_VERSION,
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
            return ProposalResult(
                week=week_id,
                range=date_range,
                unmapped_count=len(unmapped),
                model=resolved_model,
                reasoning_effort=resolved_effort,
                elapsed_sec=round(time.monotonic() - t0, 2),
                error=str(last_exc),
            )

    # Hard guards on proposed candidate capabilities.
    accepted_candidates: list[dict[str, Any]] = []
    dropped: list[dict[str, str]] = []
    seen_new: set[str] = set()
    for raw in data.get("candidate_capabilities") or []:
        cid = str(raw.get("id") or "").strip().lower()
        if not cid or not catalog.ID_RE.fullmatch(cid):
            dropped.append({"id": cid, "reason": "invalid kebab-case id"})
            continue
        if cid in existing_ids or cid in seen_new:
            dropped.append({"id": cid, "reason": "duplicate or already exists"})
            continue
        group = str(raw.get("group") or "").strip()
        if group not in group_ids:
            dropped.append({"id": cid, "reason": f"unknown group {group!r}"})
            continue
        forms = list(dict.fromkeys(f for f in (raw.get("forms") or []) if f in catalog.FORMS))
        if not forms:
            dropped.append({"id": cid, "reason": "no valid forms"})
            continue
        evidence = list(
            dict.fromkeys(eid for eid in (raw.get("evidence_change_ids") or []) if eid in valid_change_ids)
        )
        if not evidence:
            dropped.append({"id": cid, "reason": "no valid evidence_change_ids in this week"})
            continue
        name = str(raw.get("name") or "").strip()
        name_zh = str(raw.get("name_zh") or "").strip()
        definition = str(raw.get("definition") or "").strip()
        include = str(raw.get("include") or "").strip()
        exclude = str(raw.get("exclude") or "").strip()
        if not all((name, name_zh, definition, include, exclude)):
            dropped.append({"id": cid, "reason": "missing required text fields"})
            continue
        aliases = []
        seen_alias: set[str] = set()
        for a in raw.get("aliases") or []:
            s = str(a).strip()
            if s and s.casefold() not in seen_alias:
                seen_alias.add(s.casefold())
                aliases.append(s)

        seen_new.add(cid)
        accepted_candidates.append(
            {
                "id": cid,
                "name": name,
                "name_zh": name_zh,
                "group": group,
                "tier": raw.get("tier") if raw.get("tier") in ("core", "extended") else "extended",
                "status": "candidate",
                "forms": forms,
                "aliases": aliases,
                "definition": definition,
                "include": include,
                "exclude": exclude,
                "evidence_change_ids": evidence,
                "rationale": str(raw.get("rationale") or "").strip(),
            }
        )

    accepted_aliases: list[dict[str, Any]] = []
    for raw in data.get("alias_suggestions") or []:
        cid = str(raw.get("capability_id") or "").strip()
        alias = str(raw.get("suggested_alias") or "").strip()
        evidence = list(
            dict.fromkeys(eid for eid in (raw.get("evidence_change_ids") or []) if eid in valid_change_ids)
        )
        if cid not in active_ids or not alias or not evidence:
            continue
        accepted_aliases.append(
            {
                "capability_id": cid,
                "suggested_alias": alias,
                "evidence_change_ids": evidence,
                "rationale": str(raw.get("rationale") or "").strip(),
            }
        )

    applied_ids: list[str] = []
    if apply_candidates and accepted_candidates:
        applied_ids = _apply_candidates_to_yaml(accepted_candidates, capabilities_path)

    return ProposalResult(
        week=week_id,
        range=date_range,
        unmapped_count=len(unmapped),
        candidates=accepted_candidates,
        alias_suggestions=accepted_aliases,
        dropped=dropped,
        applied_ids=applied_ids,
        model=resolved_model,
        reasoning_effort=resolved_effort,
        usage=usage,
        cost_usd=estimate_cost_usd(resolved_model, usage),
        cached=was_cached,
        elapsed_sec=round(time.monotonic() - t0, 2),
    )


def render_proposals_markdown(result: ProposalResult) -> str:
    """Render Stage 3 proposals as a concise Markdown section for the weekly PR."""
    lines = [
        f"### Stage ③ 新能力候选与别名建议（{result.week}）",
        "",
        f"- 扫描本周未归类 `major/notable` 变化：**{result.unmapped_count}** 条（模型 `{result.model}`，估算成本 `${result.cost_usd:.4f}`）。",
    ]
    if not result.candidates and not result.alias_suggestions:
        lines.append("- 本周无需要新增的跨产品候选能力或别名合并建议。")
        return "\n".join(lines)

    if result.candidates:
        lines.append("")
        lines.append("#### 候选新能力（均需人工审定后方可改为 `active`）")
        lines.append("")
        for c in result.candidates:
            ev = ", ".join(f"`{eid}`" for eid in c["evidence_change_ids"])
            lines.append(
                f"- [ ] **`{c['id']}`**（{c['name']} / {c['name_zh']}，分组 `{c['group']}`，层级 `{c['tier']}`，形态 `{', '.join(c['forms'])}`）"
            )
            lines.append(f"  - 定义：{c['definition']}")
            lines.append(f"  - 理由：{c['rationale']}（证据：{ev}）")
    if result.alias_suggestions:
        lines.append("")
        lines.append("#### 现有能力别名合并建议")
        lines.append("")
        for a in result.alias_suggestions:
            ev = ", ".join(f"`{eid}`" for eid in a["evidence_change_ids"])
            lines.append(
                f"- [ ] `{a['capability_id']}` 建议补充别名 **`{a['suggested_alias']}`** — {a['rationale']}（证据：{ev}）"
            )
    return "\n".join(lines)
