# M3 全量回填与冷启动审校报告

日期：2026-12-07
对应阶段：[implementation-plan.md](implementation-plan.md) §5、§6、§8（M3 能力库与回填）

---

## 1. 总览与成本

| 阶段 | 模型与参数 | 处理规模 | 产出结果 | 报错 | 实测耗时 | 实测费用 |
|---|---|---|---|---:|---:|---:|
| **Stage 1 全量回填** | `gpt-6-luna@medium`（`stage1-v2`，20 并发） | 22 产品 / 3,919 条发布（4,273 块） | **24,500 条 Change**（18 MB `data/changes/*.jsonl`） | 0 | 40m 05s | **$3.91** |
| **Stage 2 首次出现裁定** | `gpt-6.2-sol@low`（`stage2-v1`，16 并发） | 799 个有效能力 × 产品格（核心 434 + 扩展 365） | 446 `first` + 314 `pre_coverage` + 39 `reject` | 0 | 2m 07s | **$3.05** |
| **冷启动审校定稿** | 全量 144 项核心中低置信度 + 280 项核心高置信度 + 115 项扩展中置信度 + 52 项高置信度异常 + 39 项驳回逐项核验 | 799 格 | **759 格定稿**（`443 confirmed` + `316 pre_coverage`，0 未审候选） | 0 | — | — |
| **M3 合计** | — | — | 全部通过 `pipeline.validate` 交叉校验 | **0** | **42m 12s** | **$6.96** |

> Stage 1 实测费用 **$3.91** 低于 M2 分层预估（$4.62），得益于大批量稳定态下 OpenAI Prompt Caching 命中率达到 **89.3%**（`37,449,447 / 41,923,591` input tokens 命中缓存）。

---

## 2. Stage 1 全量回填明细（22 产品 / 3,919 发布）

- **原始逐字与标题合规率**：`24,500 / 24,590` = **99.63%**（仅 90 条非逐字或不合格标题被硬守卫拦截，0 条流入数据层）。
- **结构分布**：
  - 级别：`major: 70`（0.3%，克制无通胀）、`notable: 14,983`（61.2%）、`routine: 9,447`（38.6%）。
  - 类型：`expansion: 11,421`、`fix: 9,508`、`launch: 2,303`、`policy: 720`、`deprecation: 345`、`pricing: 203`。
  - 能力覆盖：`16,279 / 24,500`（66.4%）归入 60 条已审定 `active` 能力（`role: first = 1,078`，`evolution = 15,201`，`none = 8,221`）。

| 产品 | 形态 | 发布数 | 产出变化数 | 守卫丢弃 | 报错 | 实测花费 |
|---|---|---:|---:|---:|---:|---:|
| `claude-code` | `cli` | 276 | 3,208 | 17 | 0 | $0.3942 |
| `codex-cli` | `cli` | 189 | 1,601 | 8 | 0 | $0.2498 |
| `cursor` | `ide` | 260 | 934 | 3 | 0 | $0.1640 |
| `gemini-cli` | `cli` | 166 | 1,036 | 3 | 0 | $0.1709 |
| `github-copilot-cli` | `cli` | 208 | 1,927 | 5 | 0 | $0.2304 |
| `windsurf` | `ide` | 132 | 557 | 4 | 0 | $0.0822 |
| `devin` | `cloud` | 150 | 1,187 | 6 | 0 | $0.1804 |
| `cline` | `ide` | 299 | 1,086 | 2 | 0 | $0.1724 |
| `opencode` | `cli` | 212 | 1,285 | 6 | 0 | $0.1877 |
| `openhands` | `cloud` | 150 | 773 | 1 | 0 | $0.1256 |
| `kimi-code` | `cli` | 103 | 639 | 2 | 0 | $0.0895 |
| `qoder` | `desktop` | 38 | 256 | 0 | 0 | $0.0342 |
| `qoder-cn` | `ide` | 116 | 346 | 0 | 0 | $0.0515 |
| `codebuddy-code` | `cli` | 380 | 2,403 | 4 | 0 | $0.3656 |
| `google-antigravity` | `desktop` | 90 | 574 | 0 | 0 | $0.0733 |
| `t3-code` | `orchestrator` | 56 | 1,224 | 3 | 0 | $0.2229 |
| `cindy` | `orchestrator` | 83 | 756 | 2 | 0 | $0.1556 |
| `orca` | `orchestrator` | 369 | 3,282 | 20 | 0 | $0.6212 |
| `chatgpt` | `assistant` | 327 | 619 | 2 | 0 | $0.1503 |
| `claude` | `assistant` | 194 | 389 | 2 | 0 | $0.1052 |
| `gemini` | `assistant` | 98 | 197 | 0 | 0 | $0.0500 |
| `microsoft-365-copilot` | `assistant` | 23 | 221 | 0 | 0 | $0.0326 |
| **合计** | **6 形态** | **3,919** | **24,500** | **90** | **0** | **$3.9095** |

---

## 3. Stage 2 裁定与冷启动审校结果

### 3.1 矩阵定稿分布（[data/firsts.yaml](../../data/firsts.yaml)）

| 能力层 | `confirmed`（展示日期） | `pre_coverage`（展示“覆盖前 / 未见首发”） | `candidate`（待审） | 小计 |
|---|---:|---:|---:|---:|
| **核心层（30 项，矩阵默认展开）** | 240 | 184 | 0 | **424** |
| **扩展层（30 项，默认折叠）** | 203 | 132 | 0 | **335** |
| **合计（60 项 × 22 产品）** | **443** | **316** | **0** | **759** |

完整 759 格带官方原文链接与裁定依据的台账见 [firsts-audit.md](firsts-audit.md)。

### 3.2 审校中识别出的重要归档缺口

1. **`codebuddy-code`（npm CHANGELOG 312 天断层）**：`2024-12-24` → `2025-11-01` 之间无版本记录，因此 `plugins`、`skills`、`checkpoints`、`sandbox` 在 2026 年初的首条提及已属修复/改进，如实记为 `pre_coverage` 而不编造上线日。
2. **`chatgpt`（Help Center 103 天断层）**：`2024-08-08` → `2024-11-19` 间无条目，恰好覆盖 Canvas 博客首发期（2024-10），Deep Research 亦仅在博客首发而 Help Center 首次出现于 2025-05-08，均如实记为 `pre_coverage` 并在 `note` 中写明最早归档证据日期。
3. **Stage 2 自动驳回 39 项边缘误归类**：例如 `gemini-cli / share-sessions`（仅导出本地文件而非分享链接）、`windsurf / multi-harness`（仅自家 Devin + Cascade 而非跨厂商）、`cursor / lsp`（编辑器语言服务器而非 Agent 调用 LSP 工具）、`codebuddy-code / diff-review-ui`（仅查看 diff 未支持行内批注反馈）等，有效防止噪声进入能力矩阵。

### 3.3 人工冷启动审校修订（6 项）

| 能力 × 产品 | Stage 2 原判 | 审校修订 | 依据 |
|---|---|---|---|
| `worktree-isolation × claude-code` | `pre_coverage` (2026-02-20) | **`confirmed` (2026-02-20)** | 核查 `v2.1.44–v2.1.49` 原文无 Agent worktree 隔离，`v2.1.50`（`claude-code-2026-02-20-9a87d3ec`）确系首次推出 `isolation: worktree` 与钩子事件。 |
| `subagents × t3-code` | `confirmed` (2026-08-07) | **`confirmed` (2026-10-15)** | 2026-08-07 仅为底层子 Agent 可观测性；`v0.1.0`（`t3-code-2026-10-15-6debb1e8`）首次推出跨 Provider 派生的 `delegate_task`。 |
| `voice × google-antigravity` | `confirmed` (2025-12-17) | **`pre_coverage` (2026-07-31)** | `2025-12-17` 原文仅写 “Native audio support”，未明确语音输入；`2026-07-31` 已在提升既有语音录制上限，2026-11-03 推出实时语音模式。 |
| `sandbox × opencode` | `confirmed` (2026-01-04) | **`pre_coverage` (2026-12-03)** | `2026-01-04` 实为 git worktree 多目录支持；`2026-12-03` 收紧工作区沙箱隔离证实存在隔离沙箱，但归档未见首次上线记录。 |
| `usage-visibility × devin` | `confirmed` (2024-11-01) | **`pre_coverage` (2024-11-01)** | `2024-11-01` 修复 ACU 休眠提醒时已引用既有的 `Settings > Usage` 页面，归档未记录用量面板首次上线。 |
| `web-search × devin` | `confirmed` (2026-05-17) | **剔除（`reject`）** | 原文仅为 MCP 市场新增第三方 Tavily 集成，不属于产品内置网页搜索。 |

---

## 4. 潜在新能力观察（供 M5 阶段③参考）

全量 24,500 条变化中高频浮现的未收录 `proposed_capabilities`：
- `a2a-integration` / `a2a-agent-interoperability`（24 次）——跨 Agent 协议 A2A 互操作
- `conversation-search` / `session-search`（9 次）——历史会话全文检索
- `video-generation` / `video-input`（9 次）——视频输入与生成
- `parental-controls`（6 次）、`mcp-server`（产品自身作为 MCP Server，3 次）、`web-fetch`（3 次）

---

## 5. M3 验收清单（对照实施计划 §8）

- [x] 种子能力清单已审定启用（60 条 `active` 能力：30 核心 + 30 扩展）
- [x] 全量 3,919 条发布 Stage 1 回填完成，产出 24,500 条变化，**0 报错**
- [x] Stage 2 首次出现候选生成完成，冷启动审校定稿 **759 格**
- [x] 每个 `confirmed`（443 项）与 `pre_coverage`（316 项）格子均绑定有效 `change_id`、逐字原文与官方链接
- [x] 矩阵中 **0 个未审核的 `candidate` 日期**
- [x] `pipeline.validate` 交叉校验与 119 项单元测试全部通过
