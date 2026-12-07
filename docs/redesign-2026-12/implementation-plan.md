# ChronoLog v2.0 实施计划

> 依据：[decisions.md](file:///Users/wangshuo/SideProjects/chronolog/docs/redesign-2026-12/decisions.md)（16 项决策）、[PRODUCT.md](file:///Users/wangshuo/SideProjects/chronolog/PRODUCT.md)（v2）、视觉样张 [a2-journal-lines.html](file:///Users/wangshuo/SideProjects/chronolog/docs/redesign-2026-12/samples/a2-journal-lines.html)。
> v1 的完整状态冻结在 tag `v1-quartz-final`（commit `261be2e02`）。

## 1. 目标

v2.0 的完成标准：**连续内部产出 3 期周报，每期人工时间不超过 60 分钟**，站点上能看到这 3 期周报、能力矩阵、能力页、产品页、发布页和方法论。满足之后才公开宣传。

## 2. 目标架构

```mermaid
flowchart LR
  S["官方来源 × 22"] --> C["采集层（沿用 v1 适配器）"]
  C --> R["data/releases/*.jsonl<br/>原始发布记录"]
  R --> P["LLM 处理<br/>拆分 · 标题 · 重要性 · 能力"]
  P --> G{"硬约束校验"}
  G -->|通过| CH["data/changes/*.jsonl"]
  G -->|不通过| DLQ["丢弃，写入报告"]
  CH --> F["首次出现候选<br/>data/firsts.yaml"]
  CH --> W["周报草稿<br/>content/weekly/*.md"]
  F --> PR1["每日 PR：人工确认"]
  W --> PR2["周日 PR：人工终审 + 写点评"]
  PR1 --> SITE["Astro 静态站"]
  PR2 --> SITE
  SITE --> PAGES["GitHub Pages"]
  SITE --> RSS["RSS"] --> BD["Buttondown 邮件"]
```

## 3. 仓库结构（重建后）

```
chronolog/
├── PRODUCT.md  DESIGN.md  README.md
├── data/                      # 唯一事实源（结构化，进 git）
│   ├── products.yaml          # 22 个产品：形态、厂商、来源、线路色、覆盖起点、已知缺口
│   ├── capabilities.yaml      # 能力注册表：定义、别名、适用形态、分组、状态
│   ├── releases/<product>.jsonl
│   ├── changes/<product>.jsonl
│   ├── firsts.yaml            # 能力 × 产品的首次出现（已确认 / 候选 / 覆盖前）
│   └── overrides.yaml         # 人工更正，按 change_id 索引
├── content/                   # 只放人写的 Markdown
│   ├── weekly/2026-w50.md
│   ├── capabilities/<id>.md   # 可选综述
│   └── products/<id>.md       # 一句话定位、简介
├── pipeline/                  # Python
│   ├── collect/               # 从 v1 _scripts 迁移并精简的采集适配器
│   ├── process/               # LLM 拆分与归类、硬约束校验
│   ├── firsts/                # 首次出现候选
│   ├── weekly/                # 周报选题与草稿
│   ├── llm/                   # provider 抽象层、prompt 版本、缓存
│   └── eval/                  # 小样本评测集与打分
├── site/                      # Astro
├── tests/
└── .github/workflows/         # daily.yml  weekly.yml  deploy.yml  quality.yml
```

**删除的内容**：`Changes/`、`Releases/`、`Products/`、`Themes/`、`Archive/`、`index.md`、`About.md`、`quartz*`、`_review/`，以及 `_scripts/` 中除采集以外的部分（抽取、写入、分类、校验、编辑），还有旧的评审和验收文档。旧文档保留在 tag 里，不进 v2 主分支。本地的 `_pipeline/`（14 GB）可以直接删除。

## 4. 数据模型

| 实体 | 关键字段 | 说明 |
|---|---|---|
| **Product** | `id` `name` `vendor` `form` `aliases` `color` `source{feed_type,url,…}` `coverage_start` `known_gaps` `related[]` | `form` 只能取以下之一：`cli` `ide` `desktop` `cloud` `orchestrator` `assistant` |
| **Capability** | `id` `name` `aliases[]` `definition` `forms[]` `group` `status: active\|candidate\|retired` | 只有人可以把状态改成 `active` |
| **Release** | `id` `product` `date` `version` `title` `url` `body` `fetched_at` `content_hash` | `date` 只来自源数据 |
| **Change** | `id` `release_id` `product` `date` `title`（中文完整标题）`quote` `quote_span` `level: major\|notable\|routine` `kind: launch\|expansion\|deprecation\|pricing\|policy\|fix` `capabilities[]` `role: first\|evolution\|none` `llm{model,prompt_version,input_hash}` `review{status,by,at}` | `id` 由 `release_id` 和 `quote_span` 哈希得到，保证稳定 |
| **First** | `capability` `product` `status: confirmed\|candidate\|pre_coverage` `change_id` `date` `note` | 矩阵格子的唯一来源 |
| **Weekly** | frontmatter：`week` `range` `headline` `lede` `items[change_id]`；正文：编者点评 | 事实部分引用 `change_id`，渲染时从数据层取引文和链接 |

**矩阵格子的四种状态**都由数据推导，不手写：
- 有 `First.confirmed` → 显示日期；
- 有 `First.pre_coverage` → 显示"覆盖前"；
- 能力适用于该产品的形态，但没有记录 → 显示"—"；
- 能力不适用于该产品的形态 → 空白。

## 5. LLM 流水线

### 5.1 阶段

| 阶段 | 输入 | 输出 | 模型档位 | 运行频率 |
|---|---|---|---|---|
| ① 拆分与归类 | 一条 Release 加能力注册表 | 若干 Change（标题、引文片段、级别、类型、能力、角色） | 便宜快速的模型 | 每日，只处理新增或变化的发布 |
| ② 首次出现候选 | 某产品在某能力下最早的 Change | 写入 `firsts.yaml` 的候选，附一句判定理由 | 强模型 | 每日，仅在出现新的候选时运行 |
| ③ 新能力提议 | 本周未归入任何能力的 `major/notable` 变化 | `capabilities.yaml` 中的候选能力，附别名合并建议 | 强模型 | 每周 |
| ④ 周报草稿 | 上周全部 Change 加首次出现 | 标题、导语、5–10 条排序后的要点、**点评素材要点** | 强模型 | 每周日 |

点评本身由你来写，LLM 只提供素材。

### 5.2 硬约束（代码强制执行，不依赖 prompt）

1. **引文必须是原文的逐字子串**：程序检查 `quote` 是否等于 `release.body[quote_span]`，不相等就丢弃这条 Change。
2. **日期必须等于** `release.date`，LLM 的输出里没有日期字段。
3. **能力 ID 必须存在于** `capabilities.yaml` 且状态为 `active`；其他 ID 一律转为候选能力。
4. 每次输出都必须符合 JSON Schema，不符合就重试一次，仍失败则写入失败报告。
5. 每条记录都带 `llm{model, prompt_version, input_hash}`。缓存的键是 `input_hash` 加 `prompt_version`，重跑不会产生额外费用。
6. 已有人工审核结果的记录，LLM 重跑不能覆盖；人工结果统一走 `overrides.yaml`。

### 5.3 评测（M2 的验收依据）

- 从范围内产品中分层抽取 **50 条发布**作为评测集，覆盖不同产品、不同长度和不同源格式。你和我一起人工标注出标准答案。
- 比较 2–3 个候选模型，看以下指标：能力归类的准确率和召回率、级别是否一致、标题是否完整、单条成本。
- 通过线：**硬约束通过率 100%**（不通过的条目会被丢弃，不会上线），**能力归类准确率 ≥ 90%**，**没有截断的标题**。

### 5.4 成本估算

范围内现有约 2,600 条发布（v1 归档中 17 个产品的数字，另有 5 个新产品待采集），原文约 6 MB。回填一次预计输入几百万 token、输出几百万 token。按便宜模型的价格计算，**大约几美元到几十美元**。M2 的小样本跑完后会给出实测数字。日常增量可以忽略不计。

## 6. 审核流程

| PR | 触发 | 内容 | 你要做的 | 预计时间 |
|---|---|---|---|---|
| `data/YYYY-MM-DD` | 每日（Actions） | 新增的 Change（自动通过）、**首次出现候选**、失败报告 | 只看 PR 描述里列出的候选：确认、驳回或改判 | 每天 0–5 分钟 |
| `weekly/YYYY-wNN` | 每周日 | 周报草稿、**新能力候选** | 调整选题顺序、改写标题和导语、写点评、处理能力候选，然后合并 | 30–45 分钟 |

审核的结论都写回 YAML（`firsts.yaml`、`capabilities.yaml`、`overrides.yaml`）。v2.0 不做专门的审核界面，审核量证明值得时再做。

**一次性的冷启动审核**：回填完成后，需要集中确认一批历史首次出现。按 23 个能力 × 22 个产品计算，去掉不适用的格子后约 250 格，每格都有 LLM 给出的候选证据。预计需要 **2–3 小时**，可以分几次完成。

## 7. 站点

- **技术**：Astro，构建时读取 `data/` 和 `content/`。大部分页面零 JS；矩阵的分组折叠和图表悬停用小的交互岛实现。
- **视觉**：采用 A2 方向。
  - 宋体标题、右侧边注放原文引注、三线表、"图 N"式图注、楷体编者按。
  - 正文黑白克制，群青用于链接和引注；产品线路色只出现在图表、矩阵和要点的产品标记里。
  - 中文正文用系统字体；宋体和楷体按页面实际用到的字做子集化后自托管。
  - v2.0 只做浅色。
  - 站点建成后，用 impeccable 流程把最终的视觉系统写成 DESIGN.md，替换 v1 的版本。
- **页面**：首页（以周报为主）、`/weekly/<id>`、`/capabilities`（矩阵）、`/capabilities/<id>`、`/products/<id>`、`/releases/<id>`（每条变化有锚点）、`/about`（方法论）、`/rss.xml`。
- **v1 链接的重定向**：v1 的产品页和主题页映射到新的产品页和能力页；`Changes/*` 和 `Releases/*` 统一跳转到对应的产品页。用静态 HTML 的 meta refresh 实现，并设置 canonical。
- **邮件**：Buttondown 通过 RSS 触发自动发送，也可以从周报 PR 合并后的工作流里调用它的 API。

## 8. 里程碑与验收

| 里程碑 | 内容 | 验收标准 |
|---|---|---|
| **M0 清理与骨架** | 新建分支 `v2`；按第 3 节调整目录结构；把采集器迁到 `pipeline/collect/`；删除 v1 产物；配好 CI | 采集器的测试全部通过；仓库里没有 v1 的 Markdown 产物；`_scripts/` 已移除 |
| **M1 数据层** | 写好 `products.yaml`（22 个产品，含形态、线路色、来源）；新增 5 个采集源（Qoder CN、CodeBuddy、T3 Code、Cindy、Orca），并核实官方来源；完成全量采集，生成 `releases/*.jsonl` | 22 个产品都有发布记录；每个产品的覆盖起点和已知缺口都写明了；重复运行结果一致（幂等） |
| **M2 LLM 处理与评测** | 实现 provider 抽象层、阶段①、硬约束校验和缓存；建立 50 条的评测集；比较各模型并选型 | 达到 5.3 的通过线；给出回填的实测成本；确定模型型号 |
| **M3 能力库与回填** | 你审定种子能力清单（第 9 节）；跑完全量回填；跑阶段②生成首次出现候选；完成冷启动审核 | 每个"已确认"的格子都有 `change_id` 和原文；矩阵里没有未审核的日期 |
| **M4 站点** | 用 Astro 实现第 7 节的全部页面；配好 v1 重定向；写出 DESIGN.md | 390px 和 1440px 两个宽度下都没有溢出；正文对比度 ≥ 4.5:1；首页不超过 3 屏；构建产物里没有超过 1 MB 的索引文件 |
| **M5 周报内测** | 实现阶段③④、weekly.yml 和 Buttondown 接入；连续内测 3 期，邮件只发给自己 | **3 期都按时发出，每期人工时间 ≤ 60 分钟**（记录在 PR 里） |
| **M6 公开** | Pages 切换到 v2；在方法论页写明范围和局限；对外宣布 | 旧链接的重定向都可用；RSS 和邮件订阅可用 |

M0、M1 可以马上开始。M2 需要你参与评测集的标注，大约 1 小时。M3 需要你审定能力清单，并完成冷启动审核。

## 9. 种子能力清单（已优化，待审定）

基于 v1 归档中 17 个产品的 38,585 条引文统计、22 个产品的真实发布记录复核以及官方文档结构调研，原 23 条草案已重整为 **9 个分组、61 条能力**（30 条核心层 + 31 条扩展层），每条都补充了判定口径（`include` / `exclude`）、各厂商别名与适用形态：

- 机器可读注册表：[data/capabilities.yaml](file:///Users/wangshuo/SideProjects/chronolog/data/capabilities.yaml)（当前全部为 `status: candidate`，待人工审定为 `active`）
- 整理方法、与旧 23 条的差异及完整速览：[docs/redesign-2026-12/capabilities.md](file:///Users/wangshuo/SideProjects/chronolog/docs/redesign-2026-12/capabilities.md)

| 分组 | 核心层（30，默认展示 & 冷启动必审） | 扩展层（31，默认折叠 & 逐步补全） |
|---|---|---|
| 规划与执行 | Plan mode、Autonomy modes、Goal mode | Todo list、Mid-turn steering、Side questions |
| 多 Agent 与委派 | Subagents、Custom agents、Parallel sessions、Background agents、Multi-harness、Worktree isolation | Agent teams、Session handoff |
| 上下文与记忆 | Project instructions、Memory、Checkpoints、Projects | Custom instructions、Context compaction、Resume & fork、Codebase index、Multi-directory |
| 扩展与集成 | MCP、Skills、Hooks、Plugins、Apps & connectors、Headless & SDK | Custom commands、CI integration、IDE integration、Chat integration、Issue tracker |
| 权限与治理 | Permission rules、Sandbox | Managed settings、OpenTelemetry、Usage visibility |
| 模型与推理 | Bring your own model (BYOK) | Auto model selection、Reasoning effort、Fast mode |
| 工具与多模态 | Web search、Browser & computer use、Deep research、Canvas & artifacts | Image input、Voice、Image generation、Design mode |
| 协作与交付 | Code review、Scheduled & triggered tasks、Remote control | PR automation、Remote hosts、Interactive diff review、Share sessions |
| 编辑器内 | Next-edit prediction | Inline edit、Language server tools (LSP) |

审阅重点见 [capabilities.md 第 5 节](file:///Users/wangshuo/SideProjects/chronolog/docs/redesign-2026-12/capabilities.md)。

## 10. 风险与应对

| 风险 | 应对 |
|---|---|
| 能力边界有争议，比如 Background agent 和 Cloud agent 是不是同一种 | 每个能力写清定义和反例；有争议的合并由你决定，并把理由记在 `capabilities.yaml` 里 |
| changelog 写得啰嗦的产品（Claude Code、Codex）占据周报版面 | 选题时按产品限额，每个产品最多 2 条；按级别排序 |
| 新产品的来源不稳定，比如 CodeBuddy 的来源分散在多处 | 在 M1 核实；不稳定的来源在 `known_gaps` 里写明，必要时暂缓纳入 |
| "首次出现"受覆盖起点影响，比如 Claude Code 的 Hooks 早于归档起点 | 用 `pre_coverage` 状态和"覆盖前"标签如实展示，不猜测日期 |
| 周报人工时间超出预算 | M5 每期记录实际用时；如果超时，先优化草稿质量和 PR 的组织方式，而不是放宽预算 |
| LLM 供应商变动或涨价 | 有 provider 抽象层和输入哈希缓存；换模型时用评测集回归验证 |

## 11. 待你确认

1. **第 9 节的种子能力清单**：补充、合并或删除。
2. **分支策略**：在新分支 `v2` 上重建，完成 M4 后再合并到 `main`，可以吗？
3. **开工方式**：先做 M0 和 M1 交付给你看，还是直接推进到 M2 评测、需要你标注时再停下来？
