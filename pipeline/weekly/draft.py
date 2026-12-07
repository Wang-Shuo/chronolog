"""Stage 4: generate a weekly edition draft and PR review packet with hard constraints."""

from __future__ import annotations

import os
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from typing import Any

import yaml

from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.collect.common import content_hash, read_yaml, utc_timestamp
from pipeline.firsts import store as firsts_store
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
from pipeline.weekly import WEEKLY_DIR, next_issue_number, parse_iso_week
from pipeline.weekly.propose import ProposalResult, render_proposals_markdown

STAGE4_PROMPT_VERSION = "stage4-v1"
MAX_ITEMS_PER_PRODUCT = 2
MIN_WEEKLY_ITEMS = 5
MAX_WEEKLY_ITEMS = 10
DEFAULT_EDITORIAL_AUTHOR = "王硕"

STAGE4_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "headline",
        "lede",
        "featured_capability",
        "editorial_title_suggestion",
        "items",
        "commentary_prompts",
    ],
    "properties": {
        "headline": {"type": "string"},
        "lede": {"type": "string"},
        "featured_capability": {"type": "string"},
        "editorial_title_suggestion": {"type": "string"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["change_id", "note"],
                "properties": {
                    "change_id": {"type": "string"},
                    "note": {"type": "string"},
                },
            },
        },
        "commentary_prompts": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
}


@dataclass
class DraftResult:
    week: str
    issue_number: int
    published: str
    range: tuple[str, str]
    total_week_changes: int
    shortlist_count: int
    headline: str = ""
    lede: str = ""
    featured_capability: str = ""
    editorial_title_suggestion: str = ""
    items: list[dict[str, str]] = field(default_factory=list)
    commentary_prompts: list[str] = field(default_factory=list)
    guard_adjustments: list[str] = field(default_factory=list)
    output_path: str | None = None
    wrote_file: bool = False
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
            "issue_number": self.issue_number,
            "published": self.published,
            "range": list(self.range),
            "total_week_changes": self.total_week_changes,
            "shortlist_count": self.shortlist_count,
            "headline": self.headline,
            "lede": self.lede,
            "featured_capability": self.featured_capability,
            "editorial_title_suggestion": self.editorial_title_suggestion,
            "items": self.items,
            "commentary_prompts": self.commentary_prompts,
            "guard_adjustments": self.guard_adjustments,
            "output_path": self.output_path,
            "wrote_file": self.wrote_file,
            "model": self.model,
            "reasoning_effort": self.reasoning_effort,
            "usage": self.usage.to_dict(),
            "cost_usd": round(self.cost_usd, 6),
            "cached": self.cached,
            "elapsed_sec": self.elapsed_sec,
            "error": self.error,
        }


def _candidate_rank_key(ch: dict[str, Any], week_first_ids: set[str]) -> tuple[Any, ...]:
    level_rank = {"major": 0, "notable": 1, "routine": 2}
    kind_rank = {"launch": 0, "expansion": 1, "policy": 2, "pricing": 3, "deprecation": 4, "fix": 5}
    is_audited_first = 0 if ch["id"] in week_first_ids else 1
    is_role_first = 0 if ch.get("role") == "first" else 1
    has_cap = 0 if ch.get("capabilities") else 1
    # Sort descending by date within same priority bucket by inverting ISO date digits
    inv_date = "".join(chr(ord("9") - (ord(c) - ord("0"))) if c.isdigit() else c for c in ch["date"])
    return (
        level_rank.get(ch.get("level", "routine"), 9),
        is_audited_first,
        is_role_first,
        kind_rank.get(ch.get("kind", "fix"), 9),
        has_cap,
        inv_date,
        ch["id"],
    )


def gather_week_candidates(
    week_id: str,
    products: list[catalog.Product],
    *,
    changes_dir: Path = change_store.CHANGES_DIR,
    releases_dir: Path = release_store.RELEASES_DIR,
    firsts_path: Path = firsts_store.FIRSTS_PATH,
    max_per_product_shortlist: int = 4,
    shortlist_limit: int = 45,
) -> tuple[
    tuple[str, str],
    dict[str, dict[str, Any]],
    dict[str, dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
]:
    """Collect all changes in ``week_id`` and build a balanced ranked shortlist.

    Returns ``(date_range, week_changes_by_id, releases_by_id, shortlist, week_firsts)``.
    """
    monday, sunday = parse_iso_week(week_id)
    start_iso, end_iso = monday.isoformat(), sunday.isoformat()

    firsts_rows = firsts_store.read_firsts(firsts_path) if firsts_path.exists() else []
    week_firsts = [
        r
        for r in firsts_rows
        if r.get("status") in ("confirmed", "candidate")
        and r.get("date")
        and start_iso <= str(r["date"]) <= end_iso
    ]
    week_first_ids = {str(r["change_id"]) for r in week_firsts if r.get("change_id")}

    week_changes: list[dict[str, Any]] = []
    releases_by_id: dict[str, dict[str, Any]] = {}
    for prod in products:
        prod_changes = [
            ch
            for ch in change_store.read_changes(prod.id, changes_dir)
            if start_iso <= ch["date"] <= end_iso
        ]
        if not prod_changes:
            continue
        needed_rids = {ch["release_id"] for ch in prod_changes}
        for rel in release_store.read_releases(prod.id, releases_dir):
            if rel["id"] in needed_rids:
                releases_by_id[rel["id"]] = rel
        week_changes.extend(prod_changes)

    week_changes_by_id = {ch["id"]: ch for ch in week_changes}
    ranked = sorted(week_changes, key=lambda ch: _candidate_rank_key(ch, week_first_ids))

    # Build a balanced shortlist: at most N items per product so verbose changelogs don't dominate.
    shortlist: list[dict[str, Any]] = []
    per_product_counts: dict[str, int] = defaultdict(int)
    for ch in ranked:
        if len(shortlist) >= shortlist_limit:
            break
        pid = ch["product"]
        if per_product_counts[pid] >= max_per_product_shortlist:
            continue
        per_product_counts[pid] += 1
        shortlist.append(ch)
    return (start_iso, end_iso), week_changes_by_id, releases_by_id, shortlist, week_firsts


def build_stage4_system_prompt(cap_data: dict[str, Any]) -> str:
    active_caps = [
        f"- `{c['id']}` ({c['name']} / {c['name_zh']}, {c['tier']})"
        for c in cap_data.get("capabilities", [])
        if c.get("status") == "active"
    ]
    return "\n".join(
        [
            "你是 ChronoLog 周报的助理编辑。你的职责是根据本周全部追踪产品的结构化变化候选清单，起草一期克制、客观、基于官方公告事实的中文周报草稿，并为人类主编提供编者按素材要点。",
            "",
            "## 铁律（必须严格遵守）",
            "1. **事实与观点严格分离**：`headline`、`lede` 和每条 `items[].note` 必须 100% 陈述官方公告事实，禁止营销修辞（如“重磅”“颠覆”“全面超越”）、禁止推测产品间因果关系（不要说“跟进某竞品”或“被迫应对”）。",
            "2. **严格选题数量与产品限额**：从下方候选清单中挑选 **5 至 10 条**（理想 6–8 条）最有代表性的变化，按重要性排序；**同一产品最多选 2 条**。",
            "3. **严禁编造 ID**：`items[].change_id` 必须逐字符复制下方候选中的 `change_id`；`featured_capability` 必须从下方已启用（active）能力 ID 中挑选本周最具扩散观察价值的一项。",
            "4. **`note` 写法**：每条 `note` 用 1 句凝练客观的中文（20–55 字）补充说明这条变化在产品形态或工作流中的含义，不重复标题原话，不含主观评价。",
            "5. **编者按由人类撰写**：你不要代写编者按正文，只在 `commentary_prompts` 中提供 **3–5 条素材要点**（指出本周跨产品共性趋势、形态分化线索或值得展开的问题），以及一个备选 `editorial_title_suggestion`。",
            "6. **标题与导语**：`headline` 一句话概括本周 2–3 条主线（20–36 字）；`lede` 1 段 80–160 字事实导语，按入选要点逐一简述本周主要产品变化。",
            "",
            "## 可选 `featured_capability`（仅限以下 active 能力 ID）",
            *active_caps,
        ]
    )


def build_stage4_user_prompt(
    week_id: str,
    date_range: tuple[str, str],
    shortlist: list[dict[str, Any]],
    week_firsts: list[dict[str, Any]],
    products_by_id: dict[str, catalog.Product],
    releases_by_id: dict[str, dict[str, Any]],
) -> str:
    week_first_ids = {str(r["change_id"]) for r in week_firsts if r.get("change_id")}
    lines = [
        f"周次：{week_id}（{date_range[0]} 至 {date_range[1]}）",
        f"本周候选变化清单（已按重要性和产品均衡预筛，共 {len(shortlist)} 条）：",
        "",
    ]
    if week_firsts:
        lines.append("本周首次出现记录（`firsts.yaml`）：")
        for r in week_firsts[:15]:
            lines.append(
                f"- {r['product']} 首次公告 `{r['capability']}`（{r['date']}，change_id: `{r.get('change_id', '')}`，状态 `{r['status']}`）"
            )
        lines.append("")

    for idx, ch in enumerate(shortlist, 1):
        prod = products_by_id.get(ch["product"])
        pname = f"{prod.name} [{prod.form}]" if prod else ch["product"]
        rel = releases_by_id.get(ch["release_id"], {})
        ver = rel.get("version") or ""
        caps = ", ".join(ch.get("capabilities") or []) or "无映射能力"
        first_tag = " | ★本周首次出现" if ch["id"] in week_first_ids else ""
        quote = " ".join((ch.get("quote") or "").split())
        if len(quote) > 220:
            quote = quote[:220] + "…"
        lines.append(
            f"[{idx}] change_id: {ch['id']} | product: {pname} | date: {ch['date']} | version: {ver} | level: {ch['level']} | kind: {ch['kind']} | role: {ch['role']} | caps: {caps}{first_tag}"
        )
        lines.append(f"    title: {ch['title']}")
        lines.append(f"    quote: {quote}")
    return "\n".join(lines)


def enforce_draft_guards(
    raw_items: list[dict[str, Any]],
    week_changes_by_id: dict[str, dict[str, Any]],
    shortlist: list[dict[str, Any]],
    raw_featured_cap: str,
    active_cap_ids: set[str],
) -> tuple[list[dict[str, str]], str, list[str]]:
    """Enforce existence, deduplication, max-2-per-product, 5–10 count, and active capability guards."""
    adjustments: list[str] = []
    accepted: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    per_product: dict[str, int] = defaultdict(int)

    for entry in raw_items:
        cid = str(entry.get("change_id") or "").strip()
        note = " ".join(str(entry.get("note") or "").split()).strip()
        if not cid or cid not in week_changes_by_id:
            adjustments.append(f"dropped unknown change_id {cid!r}")
            continue
        if cid in seen_ids:
            adjustments.append(f"dropped duplicate change_id {cid!r}")
            continue
        pid = week_changes_by_id[cid]["product"]
        if per_product[pid] >= MAX_ITEMS_PER_PRODUCT:
            adjustments.append(f"dropped {cid!r}: exceeded max {MAX_ITEMS_PER_PRODUCT} items for {pid}")
            continue
        if len(accepted) >= MAX_WEEKLY_ITEMS:
            adjustments.append(f"trimmed {cid!r}: exceeded max {MAX_WEEKLY_ITEMS} items")
            continue
        seen_ids.add(cid)
        per_product[pid] += 1
        accepted.append({"change_id": cid, "note": note})

    # Deterministically backfill to MIN_WEEKLY_ITEMS if the week had enough distinct candidates.
    if len(accepted) < MIN_WEEKLY_ITEMS:
        for ch in shortlist:
            if len(accepted) >= MIN_WEEKLY_ITEMS:
                break
            cid = ch["id"]
            pid = ch["product"]
            if cid in seen_ids or per_product[pid] >= MAX_ITEMS_PER_PRODUCT:
                continue
            seen_ids.add(cid)
            per_product[pid] += 1
            accepted.append({"change_id": cid, "note": ""})
            adjustments.append(f"backfilled {cid!r} from ranked shortlist")

    featured_cap = str(raw_featured_cap or "").strip()
    if featured_cap not in active_cap_ids:
        cap_counts: Counter[str] = Counter()
        for item in accepted:
            for cap_id in week_changes_by_id[item["change_id"]].get("capabilities") or []:
                if cap_id in active_cap_ids:
                    cap_counts[cap_id] += 1
        fallback = cap_counts.most_common(1)[0][0] if cap_counts else sorted(active_cap_ids)[0]
        adjustments.append(f"replaced invalid featured_capability {featured_cap!r} with {fallback!r}")
        featured_cap = fallback

    return accepted, featured_cap, adjustments


def render_weekly_markdown(result: DraftResult, *, author: str = DEFAULT_EDITORIAL_AUTHOR) -> str:
    """Render ``content/weekly/<week>.md`` matching the Astro site loader schema."""
    fm: dict[str, Any] = {
        "week": result.week,
        "issue_number": result.issue_number,
        "published": result.published,
        "range": [result.range[0], result.range[1]],
        "headline": result.headline,
        "lede": result.lede,
        "featured_capability": result.featured_capability,
        "editorial_title": result.editorial_title_suggestion or "（待填写编者按标题）",
        "editorial_author": author,
        "items": result.items,
    }
    frontmatter = yaml.safe_dump(
        fm,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=120,
    ).strip()

    prompt_bullets = "\n".join(f"- {p}" for p in result.commentary_prompts) or "- （结合本周要点写出你的个人观察）"
    body = "\n".join(
        [
            "<!--",
            "待人工撰写编者按（合并 PR 前请替换为你的 1–2 段署名点评，并删除此注释块）。",
            "Stage 4 提供的素材要点：",
            prompt_bullets,
            "-->",
            "",
            "（编者按待人工补写：请结合本周要点写下 1–2 段个人观察。）",
            "",
        ]
    )
    return f"---\n{frontmatter}\n---\n\n{body}"


def render_weekly_pr_body(
    draft: DraftResult,
    *,
    week_changes_by_id: dict[str, dict[str, Any]],
    releases_by_id: dict[str, dict[str, Any]],
    products_by_id: dict[str, catalog.Product],
    proposals: ProposalResult | None = None,
) -> str:
    """Render a structured weekly PR body with M5 time-budget tracker and editorial checklist."""
    lines = [
        f"## ChronoLog 第 {draft.issue_number} 期周报草稿（`{draft.week}`：{draft.range[0]} — {draft.range[1]}）",
        "",
        f"- 本周归档变化：**{draft.total_week_changes}** 条 → 预筛候选 **{draft.shortlist_count}** 条 → 精选 **{len(draft.items)}** 条（每产品至多 2 条）",
        f"- 拟定标题：**{draft.headline}**",
        f"- 扩散图焦点能力：`{draft.featured_capability}`",
        f"- 草稿文件：`content/weekly/{draft.week}.md`（模型 `{draft.model}`，估算成本 `${draft.cost_usd:.4f}`）",
        "",
        "### M5 人工用时记录（目标 ≤ 60 分钟）",
        "",
        "| 环节 | 实际用时（分钟） | 备注 |",
        "| --- | --- | --- |",
        "| 1. 审阅选题与顺序 | | |",
        "| 2. 改写标题、导语与单条备注 | | |",
        "| 3. 撰写署名编者按 | | |",
        "| 4. 处理新能力候选 / 别名建议 | | |",
        "| **总计** | **≤ 60** | |",
        "",
        "### 本期入选要点",
        "",
        "| # | 产品 | 日期 | 标题 | 官方来源 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for idx, item in enumerate(draft.items, 1):
        ch = week_changes_by_id.get(item["change_id"], {})
        prod = products_by_id.get(ch.get("product", ""))
        pname = prod.name if prod else ch.get("product", "")
        rel = releases_by_id.get(ch.get("release_id", ""), {})
        url = rel.get("url", "")
        ver = rel.get("version") or "官方公告"
        title = str(ch.get("title") or item["change_id"]).replace("|", "\\|")
        src = f"[{ver}]({url})" if url else ver
        lines.append(f"| {idx} | {pname} | {ch.get('date', '')} | {title} | {src} |")

    lines.extend(["", "### Stage ④ 编者按素材要点（供人工撰写参考）", ""])
    if draft.editorial_title_suggestion:
        lines.append(f"- 备选小标题：{draft.editorial_title_suggestion}")
    for prompt in draft.commentary_prompts:
        lines.append(f"- {prompt}")

    if draft.guard_adjustments:
        lines.extend(["", "### 硬约束自动校正记录", ""])
        for adj in draft.guard_adjustments:
            lines.append(f"- {adj}")

    if proposals is not None:
        lines.extend(["", render_proposals_markdown(proposals)])

    lines.extend(
        [
            "",
            "### 合并前检查清单",
            "",
            "- [ ] 已复核入选要点顺序与单产品限额（≤ 2 条）",
            "- [ ] 已改写 `headline` / `lede` 并删除草稿中的 `TODO` 占位符，写完署名编者按",
            "- [ ] 已填写上方 M5 人工用时记录表",
            "- [ ] `python -m pipeline.validate` 与 `npm --prefix site run build` 全部通过",
            "",
        ]
    )
    return "\n".join(lines)


def generate_weekly_draft(
    week_id: str,
    *,
    model: str | None = None,
    reasoning_effort: str | None = None,
    author: str = DEFAULT_EDITORIAL_AUTHOR,
    dry_run: bool = False,
    force: bool = False,
    use_cache: bool = True,
    provider: LLMProvider | None = None,
    cache: DiskCache | None = None,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
    changes_dir: Path = change_store.CHANGES_DIR,
    firsts_path: Path = firsts_store.FIRSTS_PATH,
    weekly_dir: Path = WEEKLY_DIR,
) -> tuple[DraftResult, dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, catalog.Product]]:
    """Run Stage 4 weekly draft generation with strict code-enforced guardrails."""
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
    active_cap_ids = {c["id"] for c in cap_data.get("capabilities", []) if c.get("status") == "active"}

    monday, sunday = parse_iso_week(week_id)
    published_iso = (sunday + timedelta(days=1)).isoformat()
    issue_num = next_issue_number(weekly_dir, week_id=week_id)

    date_range, week_changes_by_id, releases_by_id, shortlist, week_firsts = gather_week_candidates(
        week_id,
        products,
        changes_dir=changes_dir,
        releases_dir=releases_dir,
        firsts_path=firsts_path,
    )
    if not shortlist:
        return (
            DraftResult(
                week=week_id,
                issue_number=issue_num,
                published=published_iso,
                range=date_range,
                total_week_changes=0,
                shortlist_count=0,
                model=resolved_model,
                reasoning_effort=resolved_effort,
                error=f"No changes found for {week_id} ({date_range[0]}..{date_range[1]})",
            ),
            week_changes_by_id,
            releases_by_id,
            products_by_id,
        )

    sys_prompt = build_stage4_system_prompt(cap_data)
    user_prompt = build_stage4_user_prompt(
        week_id, date_range, shortlist, week_firsts, products_by_id, releases_by_id
    )
    cache_model = f"{resolved_model}@{resolved_effort}" if resolved_effort else resolved_model
    input_hash = content_hash(sys_prompt, user_prompt)
    disk_cache = cache if cache is not None else DiskCache(DEFAULT_CACHE_DIR)

    t0 = time.monotonic()
    data: dict[str, Any] | None = None
    usage = TokenUsage()
    was_cached = False
    if use_cache:
        cached = disk_cache.get(cache_model, STAGE4_PROMPT_VERSION, input_hash)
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
                    schema_name="chronolog_stage4_weekly_draft",
                    schema=STAGE4_SCHEMA,
                    max_output_tokens=4096,
                    reasoning_effort=resolved_effort,
                )
                data = resp.data
                usage = resp.usage
                disk_cache.set(
                    cache_model,
                    STAGE4_PROMPT_VERSION,
                    input_hash,
                    {
                        "model": resolved_model,
                        "reasoning_effort": resolved_effort,
                        "resolved_model": resp.resolved_model,
                        "prompt_version": STAGE4_PROMPT_VERSION,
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
            return (
                DraftResult(
                    week=week_id,
                    issue_number=issue_num,
                    published=published_iso,
                    range=date_range,
                    total_week_changes=len(week_changes_by_id),
                    shortlist_count=len(shortlist),
                    model=resolved_model,
                    reasoning_effort=resolved_effort,
                    elapsed_sec=round(time.monotonic() - t0, 2),
                    error=str(last_exc),
                ),
                week_changes_by_id,
                releases_by_id,
                products_by_id,
            )

    items, featured_cap, adjustments = enforce_draft_guards(
        data.get("items") or [],
        week_changes_by_id,
        shortlist,
        str(data.get("featured_capability") or ""),
        active_cap_ids,
    )
    prompts = [
        " ".join(str(p).split()).strip()
        for p in (data.get("commentary_prompts") or [])
        if str(p).strip()
    ]

    result = DraftResult(
        week=week_id,
        issue_number=issue_num,
        published=published_iso,
        range=date_range,
        total_week_changes=len(week_changes_by_id),
        shortlist_count=len(shortlist),
        headline=" ".join(str(data.get("headline") or "").split()).strip(),
        lede=" ".join(str(data.get("lede") or "").split()).strip(),
        featured_capability=featured_cap,
        editorial_title_suggestion=" ".join(str(data.get("editorial_title_suggestion") or "").split()).strip(),
        items=items,
        commentary_prompts=prompts,
        guard_adjustments=adjustments,
        model=resolved_model,
        reasoning_effort=resolved_effort,
        usage=usage,
        cost_usd=estimate_cost_usd(resolved_model, usage),
        cached=was_cached,
        elapsed_sec=round(time.monotonic() - t0, 2),
    )

    out_path = weekly_dir / f"{week_id}.md"
    result.output_path = str(out_path)
    if not dry_run:
        if out_path.exists() and not force:
            result.guard_adjustments.append(
                f"skipped writing {out_path.name}: file already exists (pass --force to overwrite)"
            )
        else:
            weekly_dir.mkdir(parents=True, exist_ok=True)
            md_text = render_weekly_markdown(result, author=author)
            tmp = out_path.with_suffix(".md.tmp")
            tmp.write_text(md_text, encoding="utf-8")
            tmp.replace(out_path)
            result.wrote_file = True

    return result, week_changes_by_id, releases_by_id, products_by_id
