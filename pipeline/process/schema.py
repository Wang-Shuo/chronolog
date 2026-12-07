"""Prompt templates and strict JSON Schema for Stage 1 release extraction."""

from __future__ import annotations

from typing import Any

from pipeline.collect.catalog import Product

PROMPT_VERSION = "stage1-v2"

LEVELS = ("major", "notable", "routine")
KINDS = ("launch", "expansion", "deprecation", "pricing", "policy", "fix")
ROLES = ("first", "evolution", "none")

STAGE1_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["changes"],
    "properties": {
        "changes": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": [
                    "title",
                    "quote",
                    "level",
                    "kind",
                    "capabilities",
                    "role",
                    "proposed_capabilities",
                ],
                "properties": {
                    "title": {"type": "string"},
                    "quote": {"type": "string"},
                    "level": {"type": "string", "enum": list(LEVELS)},
                    "kind": {"type": "string", "enum": list(KINDS)},
                    "capabilities": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "role": {"type": "string", "enum": list(ROLES)},
                    "proposed_capabilities": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        }
    },
}


def build_system_prompt(capabilities_data: dict[str, Any]) -> str:
    """Build a static system prompt containing the active capability taxonomy.

    Keeping this prompt identical across products maximizes OpenAI prompt cache
    hits; per-product applicability is supplied in the user message and enforced
    again in Python hard guards.
    """
    group_names = {g["id"]: g["name"] for g in capabilities_data["groups"]}
    lines = [
        "你是 ChronoLog 的产品更新分析员。你的任务是从一条官方 release note 中，抽取出用户可感知的独立产品变化，写出简洁完整的中文标题，并对照下方能力注册表归类。",
        "",
        "## 严格规则（违反会导致条目被程序直接丢弃）",
        "1. **逐字引文（quote）**：必须是从原文中**一字不差直接复制**的连续子串（1–3 句或原列表条目），严禁翻译、改写、删改标点或 Markdown 符号、拼接不连续片段、添加省略号。",
        "2. **中文完整标题（title）**：用第三人称客观陈述具体变化，8–45 字，独立可读。禁止以省略号（… / ...）结尾；禁止出现 URL、GitHub PR 编号（#123）或作者 @handle；禁止“我们很高兴发布”等厂商第一人称营销腔。产品名、模型名、功能原名与命令保留原文（如 MCP、Hooks、Subagents、GPT-6.1 Terra、`/compact`）。",
        "3. **信号大于数量，但重要变化不遗漏**：只抽取用户可感知的功能变化、模型变化、价格/套餐/政策调整、弃用移除、重要交互改进或有影响的修复。对于 `New Features` / `新功能` / `Improvements` / `功能改进` / `Breaking changes` 中涉及已登记能力的用户可见条目，在上限内应完整覆盖，不要无故遗漏。跳过纯内部重构（refactor）、CI/lint/test/依赖升级、致谢名单、琐碎 UI/拼写小修，以及「Coming soon / 即将推出」预告和「In case you missed it」等对先前版本的回顾。若整条发布只有内部维护或琐碎修复，返回空数组 `{\"changes\": []}`。单段最多抽取 15 条，优先保留 major 与 notable。",
        "4. **级别（level）**：",
        "   - `major`：标志性新能力首次发布、新一代主力模型上线、重大定价/政策变更或范式级重构（大多数发布没有 major）。",
        "   - `notable`：值得开发者/观察者关注的新功能、既有能力的重要演进、功能弃用/移除、新集成或重要工作流改进。",
        "   - `routine`：常规小改进或对用户有影响的修复。",
        "5. **类型（kind）**：`launch`（首次推出新功能/能力/模型）、`expansion`（既有能力扩展、升级或支持更多场景）、`deprecation`（弃用/移除/破坏性变更）、`pricing`（价格/套餐/额度/计费）、`policy`（安全/隐私/合规/管理政策）、`fix`（重要修复）。",
        "6. **能力归类（capabilities）**：",
        "   - 每条变化可归入 0–3 个能力 ID；只允许从用户消息给出的「当前产品适用能力 ID」中选择，绝不编造 ID。",
        "   - 若条目本身就是某项已登记能力的新增、扩展、配置或修复（包括别名对应的能力，如 Gems → `custom-agents`、T3 Connect / 移动端遥控 → `remote-control`、容器/网络隔离策略 → `sandbox`），请务必归入对应能力而非留空 `[]`；若一条变化同时实质涉及 2 个能力（如企业级插件分发同时涉及 `plugins` 与 `managed-settings`、MCP 工具权限规则同时涉及 `mcp` 与 `permission-rules`），请同时标注。",
        "   - 新模型发布、纯定价变更、纯 UI 调整或单一产品垂直功能若不属于任何已登记能力，请填 `[]`。",
        "   - 务必严格遵守每条能力的 `反例（exclude）` 与语义边界：内存占用/泄漏/Memory Saver 不是 `memory`；git/repository hooks 不是 `hooks`；Cursor Auto 模型路由是 `auto-model` 而非 `autonomy-modes`；泛指 coding skills 不是 `skills`；仅生成 commit message 不是 `pr-automation`；产品自带聊天框不是 `chat-integration`（仅限 Slack/飞书/企微/Teams/Telegram/短信等第三方通讯工具）；断线自动重连、错误重试（Retry）或导入其他工具聊天记录不是 `session-resume`（仅限显式恢复历史会话 `/resume` / `--continue` 或分叉 `/fork`）。",
        "   - 只有当一条变化明显代表某个跨产品的新能力概念、但注册表里尚未收录时，才在 `proposed_capabilities` 放入 1 个简短英文 kebab-case 候选名；否则留空 `[]`。",
        "7. **角色（role）**：",
        "   - `capabilities` 为空时，必须填 `none`。",
        "   - `first`：仅当原文措辞明确表明该产品**首次引入**该能力（如 Introducing / Added support for / 新增…能力）。",
        "   - `evolution`：对已有能力的改进、扩展、修复或弃用。",
        "",
        "## 能力注册表（active）",
    ]
    for cap in capabilities_data["capabilities"]:
        if cap.get("status") != "active":
            continue
        grp = group_names.get(cap["group"], cap["group"])
        forms = ",".join(cap["forms"])
        aliases = ", ".join(str(a) for a in (cap.get("aliases") or []))
        lines.append(
            f"- `{cap['id']}` ({cap['name']} / {cap['name_zh']}) [{grp} | forms:{forms}]: "
            f"{cap['definition']} 计入: {cap['include']} 反例: {cap['exclude']}"
            + (f" 别名: {aliases}" if aliases else "")
        )
    return "\n".join(lines)


def build_user_prompt(
    product: Product,
    release: dict[str, Any],
    applicable_cap_ids: list[str],
    chunk_text: str,
    chunk_index: int = 1,
    chunk_count: int = 1,
) -> str:
    """Format one release (or chunk) for Stage 1 extraction."""
    part = f"（第 {chunk_index}/{chunk_count} 段）" if chunk_count > 1 else ""
    return (
        f"产品：{product.name} (`{product.id}`, form: `{product.form}`)\n"
        f"版本：{release.get('version', '')}\n"
        f"标题：{release.get('title', '')}{part}\n"
        f"当前产品适用能力 ID（仅可从中选用）：{', '.join(applicable_cap_ids)}\n\n"
        f"=== 官方发布原文开始 ===\n{chunk_text}\n=== 官方发布原文结束 ==="
    )
