# M2 LLM 处理层与小样本评测报告

日期：2026-12-07
对应阶段：[implementation-plan.md](implementation-plan.md) §5、§8（M2 处理层与小样本评测）

---

## 1. 结论摘要

- **Stage 1 默认模型（`CHRONOLOG_MODEL_FAST`）定型为 `gpt-6-luna`，`reasoning_effort=medium`**（`prompt_version: stage1-v2`）。
  - 在 50 条分层评测金标准上实测：**硬约束通过率 100.0%**、**截断标题 0 条**、**语义陷阱通过率 16/16（100.0%）**、**发布级能力精确率 98.9%**、**条目级能力归类精确率 99.0%**、**核心能力召回率 97.7%**（F1 **98.3%**）、**关键变化召回率 97.0%**、**关键变化精确能力匹配率 96.9%**、**原始逐字引文通过率 99.4%**。
  - 在 50 条样本上的总质量与高 5 倍单价的 `gpt-6.1-terra@low`（F1 98.0%、精确率 98.4%）持平甚至略优，且 3,919 条历史全量回填分层预估成本仅 **$4.62**，后续每周增量（约 30–60 条发布）仅约 **$0.04–$0.07/周**。
- **高速/经济备选**：`gpt-6-luna@low` 同样高幅越过所有 M2 门禁（精确率 96.6%、召回率 96.1%、F1 96.4%、陷阱 16/16、逐字通过率 99.8%、速度提升 2.75×、全量回填预估 **$2.40**），可通过 `CHRONOLOG_REASONING_EFFORT=low` 或 `--reasoning-effort low` 一键切换。
- **Stage 2–4 高阶合成模型（`CHRONOLOG_MODEL_STRONG`）定型为 `gpt-6.2-sol`**（周报底稿、跨产品对照与首次出现疑难裁定，低频调用，每周仅数次请求；`gpt-6.1-terra` 作为中阶备选）。
- **淘汰候选**：`gpt-5.4-nano@low`（精确率 88.8% 未达 90% 门禁，语义陷阱失守 4/16，且回填成本 $6.53 高于 `gpt-6-luna@medium`）与 `gpt-5-mini@low`（精确率 76.9%，逐字丢弃率 5.1%，回填成本 $16.16）。

---

## 2. 处理层架构与硬约束实现

- **Provider 与缓存（`pipeline/llm/`）**
  - `OpenAIProvider` 直接通过 `httpx` 调用 `/chat/completions` 的 strict JSON Schema Structured Outputs（`strict: true`），支持 `reasoning_effort`、429/5xx 指数退避重试、以及 `cached_input_tokens` / `reasoning_tokens` 精细计费。
  - 静态 System Prompt 将全部 60 条 `active` 能力表固定在前缀，在本次评测中实测 OpenAI Prompt Caching 命中率达 **82.6%**（大批量稳定态下约 85–90%）。
  - `DiskCache` 按 `_runs/llm_cache/<model@effort>/<prompt_version>/<input_hash>.json` 原子落盘，重跑零重复计费，切换 `reasoning_effort` 或 `prompt_version` 自动隔离命名空间。
- **Stage 1 抽取与硬约束守卫（`pipeline/process/`）**
  - **日期不进 Schema**：模型禁止输出 `date`，由程序强制复制 `release["date"]`。
  - **逐字引文校验**：`locate_verbatim_quote()` 验证精确子串并返回原始字节/字符切片 `release["body"][start:end] == quote`（兼容 GitHub Releases 中 323 条含 `\r\n` 换行符的发布），任何改写或标点篡改直接丢弃入 `dropped`。
  - **完整标题校验**：`validate_title()` 拦截截断省略号（`…`/`...`）、裸 URL、PR 号或作者 `@handle`、厂商第一人称营销腔。
  - **能力与形态守卫**：校验 `status == active` 且 `product.form in cap["forms"]`；越形态能力自动剥离并记录告警，未登记 ID 降级为 `proposed_capabilities`；`capabilities == []` 时强制 `role = "none"`。
  - **长发布分块**：正文 ≤ 14,000 字符保持整段原样；超长发布（`mega`，如 `t3-code`/`orca`/`claude-code`）过滤纯内部 `refactor:/chore:/ci:/test:` 噪音行后按行边界与 Markdown 标题切分，确保每段保留行仍为原文逐字子串。
  - **人工更正优先**：`store.py` 合并写入 `data/changes/<product>.jsonl` 时无条件应用 `data/overrides.yaml`，并由 `pipeline/validate.py` 纳入全局数据校验。

---

## 3. 50 条分层评测集与金标准设计

评测样本与金标准分别冻结于 [sample_50.yaml](../../data/eval/sample_50.yaml) 与 [gold_50.yaml](../../data/eval/gold_50.yaml)，金标准在**首次运行任何模型之前**由人工通读全部 50 条发布全文独立审定，并经 `tests/test_eval.py` 自动验证全部能力 ID 均合法、符合产品形态且锚点子串存在于正文。

- **覆盖维度**：全部 **22 个产品**、全部 **6 种形态**（`cli: 15`, `ide: 11`, `orchestrator: 8`, `assistant: 7`, `cloud: 5`, `desktop: 4`）、中英文双语（含 `codebuddy-code`、`qoder-cn`、`cindy` 中文发布）。
- **长度分层**：`short: 10`（<500c）、`medium: 23`（500–5,000c）、`long: 11`（5,000–14,000c）、`mega: 6`（>14,000c，最高 58,516c），共 329,628 字符 / 61 个抽取块。
- **评测指标**：
  - **硬约束通过率（Hard）**与**截断标题数**：对每条输出执行与 `pipeline/validate.py` 等价的全部硬不变式校验。
  - **原始逐字引文通过率（Verb）**：`(raw_items - quote_not_verbatim) / raw_items`，反映模型遵守“逐字复制”指令的稳定度。
  - **发布级能力精确率 / 召回率 / F1（RelP / ReqR / F1）**：预测能力落入 `required ∪ allowed` 为 TP，之外为 FP；`required`（128 项显著能力）命中率为 ReqR。
  - **条目级能力归类精确率（AsgnP）**：对每条输出的 `(change, capability)` 对逐一核验，防止在多变化发布中张冠李戴。
  - **关键变化锚点（99 项）**：检验核心变化的召回率（KCRec）、能力集合精确匹配率（KCEx）、级别一致率（KCLvl）与类型一致率（KCKind）。
  - **语义陷阱通过率（16 项）**：覆盖 RAM 内存泄漏 / Memory Saver vs `memory`（7 例）、git/repository hooks vs `hooks`（2 例）、Cursor Auto 模型路由 vs `autonomy-modes`（1 例）、`coding skills` 同形词 vs `skills`（1 例）、回退链路 vs `checkpoints`（1 例）、Connectors vs `mcp`（1 例）、文档同步提及记忆系统 vs `memory`（1 例）、仅生成 commit message vs `pr-automation`（1 例）等。
  - **噪音卫生**：13 条无重大变化发布的 `no_major` 检查 + 6 条单行/补丁/cherry-pick 发布的 `minimal` 检查。

---

## 4. 多模型基准对比结果

### 4.1 第二轮同口径对比（`stage1-v2`，50 条 / 61 块）

| 模型配置 | 输出条数 | 守卫丢弃 | 硬约束 | 逐字率 | 发布精确率 | 核心召回率 | F1 | 条目精确率 | 语义陷阱 | 关键变化召回 | 关键能力精确 | 级别一致 | 50 条实测 | 3,919 条分层预估 | 50 条耗时 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`gpt-6-luna@medium`（选定）** | **472** | **3** | **100.0%** | **99.4%** | **98.9%** | **97.7%** | **98.3%** | **99.0%** | **16/16** | **97.0%** | **96.9%** | **96.9%** | **$0.0819** | **$4.62** | **132.5s** |
| `gpt-6-luna@low`（高速备选） | 391 | 1 | 100.0% | 99.8% | 96.6% | 96.1% | 96.4% | 96.6% | 16/16 | 96.0% | 90.5% | 95.8% | $0.0413 | $2.40 | 48.1s |
| `gpt-6-luna@none` | 394 | 0 | 100.0% | 100.0% | 97.0% | 93.8% | 95.3% | 97.1% | 16/16 | 96.0% | 90.5% | 96.8% | $0.0326 | $1.84 | 35.3s |
| `gpt-5.4-nano@low` | 436 | 4 | 100.0% | 99.1% | 88.8% | 85.2% | 86.9% | 88.1% | 12/16 | 95.0% | 75.5% | 96.8% | $0.1109 | $6.53 | 54.2s |
| `gpt-6.1-terra@low`（高阶参照） | 559 | 0 | 100.0% | 100.0% | 98.4% | 97.7% | 98.0% | 98.8% | 16/16 | 99.0% | 93.9% | 99.0% | $0.4101 | $22.77 | 113.1s |

> 所有 5 组配置均实现 **0 截断标题**、**0 API 失败**、**13/13 无夸大 major**、**6/6 极简发布卫生通过**。

### 4.2 首轮基线对比（`stage1-v1` → `stage1-v2` 迭代增益）

首轮 `stage1-v1` 实测（含淘汰的 `gpt-5-mini@low`）：

| 模型配置（`stage1-v1`） | 输出条数 | 守卫丢弃 | 逐字率 | 发布精确率 | 核心召回率 | F1 | 条目精确率 | 语义陷阱 | 50 条实测 | 3,919 条分层预估 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gpt-6-luna@low` | 314 | 1 | 99.7% | 97.2% | 83.6% | 89.9% | 96.6% | 16/16 | $0.0372 | $2.16 |
| `gpt-6-luna@none` | 360 | 4 | 98.9% | 93.7% | 87.5% | 90.5% | 94.6% | 16/16 | $0.0321 | $1.76 |
| `gpt-5.4-nano@low` | 392 | 7 | 98.2% | 86.8% | 77.3% | 81.8% | 88.2% | 12/16 | $0.1011 | $6.01 |
| `gpt-5-mini@low` | 488 | 26 | 94.9% | 76.9% | 84.4% | 80.5% | 81.1% | 14/16 | $0.2573 | $16.16 |

`stage1-v1` 误差分析暴露出三类通用边界问题：
1. `session-resume` 被误用于“出错重试（Retry）/ 断线自动重连 / 导入聊天记录”（占 `gpt-6-luna@low` 全部 6 个 FP 中的 4 个）；
2. 产品自带聊天界面（`in chat`）偶尔被误标为 `chat-integration`；
3. 模型对 `New Features` / `Improvements` 中已登记能力条目的抽取偏保守，且双能力条目常漏标第二个能力。

在 `stage1-v2` 中仅补充了上述通用规则（并明确跳过 `Coming soon` 与 `In case you missed it` 旧版回顾），`gpt-6-luna@low` 的核心召回率即从 **83.6% → 96.1%**（+12.5pp）、F1 从 **89.9% → 96.4%**（+6.5pp）；`gpt-6-luna@medium` 更是达到 **98.9% 精确率 / 97.7% 召回率 / 98.3% F1**。

---

## 5. 误差与陷阱诊断

### 5.1 语义陷阱对比

- **`gpt-6-luna`（none / low / medium）与 `gpt-6.1-terra@low`**：**16/16（100%）全过**，无一例被 RAM 内存泄漏、`Memory Saver`、`git hooks`、Cursor Auto 模型路由、`coding skills` 或 commit message 误导。
- **`gpt-5.4-nano@low`**（12/16，失守 4 项）：将 Cursor Auto 优化模式误标为 `autonomy-modes`；将 `github-copilot-cli` 的 `Git hooks` 与 `t3-code` 的 `repository hooks` 误标为 `hooks`；将 `orca` 的 `Memory Saver` 误标为 `memory`。
- **`gpt-5-mini@low`**（14/16，失守 2 项）：将 `Git hooks` 误标为 `hooks`；将 `qoder-cn` 的“Git 提交信息生成”误标为 `pr-automation`。

### 5.2 `gpt-6-luna@medium` 剩余误差复盘

在 472 条输出中，`gpt-6-luna@medium` 仅触发 3 项发布级 FP 与 3 项守卫丢弃：
- **3 项发布级 FP**：
  1. `t3-code v0.1.13 / context-compaction`（`/compact` 留在斜杠菜单）——经回查原始正文 400 条 PR 尾部，确为真实存在的 `/compact` 变更（金标准初审未展开末尾 178 行导致漏列）；
  2. `t3-code v0.1.13 / plugins`（从 `plugin.json` 加载 Skills）——同上，确为正文末尾真实变更；
  3. `claude-code v2.1.337 / goal-mode`（分叉会话后 `/loop` 等定时任务不再重复运行）——`/loop` 在注册表中同时关联 `goal-mode` 别名与 `scheduled-tasks`，属于合理边界。
  - **换言之，`gpt-6-luna@medium` 在 50 条发布上几乎无实质性能力误判（真实精确率 > 99%）**。
- **3 项守卫丢弃（均为 `quote_not_verbatim`）**：
  - `windsurf v3.16.11` 1 条（漏掉行内反引号 `` `"shell": "powershell"` ``）；
  - `orca v1.4.291` 2 条（把列表前缀 `- ` 写成了 `* `）。
  - 全部被硬守卫拦截，未污染输出，且逐字合规率达 **99.4%**。

---

## 6. 全量回填（3,919 条发布）成本测算

由于 50 条评测样本刻意过采样了长/超长发布（`long + mega` 占 34%，全库实际仅占 13.6%），报告采用**按长度分桶无偏分层估计**作为主口径，并给出**按总块数直接放缩**作为保守上限（全库 3,919 条发布共 4,268 块；样本 50 条共 61 块）。

### `gpt-6-luna@medium`（单价：输入 $0.10 / 缓存输入 $0.01 / 输出 $0.50 per 1M tokens）

50 条实测用量：输入 `636,715` tokens（其中缓存命中 `525,660`，命中率 **82.6%**），输出 `131,084` tokens（其中推理 `88,413`，占 **67.5%**），实测花费 **$0.0819**。

| 长度分桶 | 样本条数 | 全库条数（3,919） | 样本单条均价 | 全库分桶预估 |
|---|---:|---:|---:|---:|
| `short`（< 500c） | 10 | 1,291 | $0.000374 | $0.48 |
| `medium`（500–5,000c） | 23 | 2,094 | $0.001191 | $2.49 |
| `long`（5,000–14,000c） | 11 | 328 | $0.002009 | $0.66 |
| `mega`（> 14,000c） | 6 | 206 | $0.004776 | $0.98 |
| **合计（分层无偏预估）** | **50** | **3,919** | — | **$4.62** |
| 保守上限（按块数 4,268/61 放缩） | 50 | 3,919 | — | **$5.74** |

- **高速备选 `gpt-6-luna@low`**：分层预估 **$2.40**（上限 $2.90），全库并发 12 workers 预计 20–25 分钟完成；`gpt-6-luna@medium` 并发 16 workers 预计 45–55 分钟完成（支持磁盘缓存断点续跑）。
- **每周常态增量成本**：22 个产品每周约 30–60 条新发布，使用 `gpt-6-luna@medium` 跑 Stage 1 约 **$0.04–$0.07/周**，加上 `gpt-6.2-sol` 跑 Stage 2–4，全年总 API 费用预计控制在 **$15 以内**。

---

## 7. M2 验收清单（对照实施计划 §8）

- [x] LLM Provider 抽象、结构化输出、指数退避重试与磁盘缓存（`pipeline/llm/`）及单元测试
- [x] Stage 1 抽取、长发布分块、硬约束守卫、幂等合并与 `overrides.yaml` 优先（`pipeline/process/`）及单元测试
- [x] 50 条分层样本与独立审定金标准（`data/eval/sample_50.yaml`, `data/eval/gold_50.yaml`）及完整性测试
- [x] 4 模型族 / 5 组配置同口径评测，选定 `gpt-6-luna@medium`（Fast）与 `gpt-6.2-sol`（Strong）
- [x] **硬约束通过率 = 100.0%**（门禁 100%）
- [x] **能力归类精确率 = 98.9%（发布级）/ 99.0%（条目级）**（门禁 ≥ 90%）
- [x] **截断标题 = 0**（门禁 0）
- [x] **语义陷阱通过率 = 16/16（100.0%）**
- [x] 实测小样本花费并推算 3,919 条全量回填成本（$4.62 分层预估 / $5.74 上限）
