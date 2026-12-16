# ChronoLog · AI 产品更新雷达

ChronoLog 集中追踪 22 款 AI 工具的官方公告。按产品、日期和变化类型筛选更新，关注常用产品，收藏版本，搜索历史引文，或用 60 项能力对比不同工具。每周精选保留独立的编辑视角和 RSS 订阅。

- [产品定位与收录规则](PRODUCT.md)
- [界面设计与交互约定](DESIGN.md)
- [产品与来源目录](data/products.yaml)
- [能力定义](data/capabilities.yaml)

## 本地体验

使用 Node.js 22 维护版。进入默认开发地址 `http://localhost:4321/chronolog/`，也可以通过环境变量 `CHRONOLOG_BASE_PATH` 配置部署子路径。

```bash
npm --prefix site ci
npm --prefix site run dev
```

`⌘ K`、`Ctrl K` 或 `/` 打开搜索。动态页支持 `?product=codex-cli&kind=expansion`，能力页支持 `/capabilities?products=claude-code,cursor&diff=1`。关注和收藏仅保存在当前浏览器。

## 数据管道与原版建设记录

- 重构决策日志：[docs/redesign-2026-12/decisions.md](docs/redesign-2026-12/decisions.md)
- v2.0 实施计划：[docs/redesign-2026-12/implementation-plan.md](docs/redesign-2026-12/implementation-plan.md)
- 优化版种子能力清单：[docs/redesign-2026-12/capabilities.md](docs/redesign-2026-12/capabilities.md)（注册表：[data/capabilities.yaml](data/capabilities.yaml)）
- M2 模型评测与成本报告：[docs/redesign-2026-12/m2-eval-report.md](docs/redesign-2026-12/m2-eval-report.md)
- M3 全量回填与冷启动审校报告：[docs/redesign-2026-12/m3-backfill-report.md](docs/redesign-2026-12/m3-backfill-report.md)（全量台账：[firsts-audit.md](docs/redesign-2026-12/firsts-audit.md)）

> v1（Quartz / Obsidian、45 个产品、按主题组织）完整冻结在 git tag `v1-quartz-final`。

## v2 初次构建记录

- **M0 清理与骨架**：完成。v1 产物与旧管道已移除，采集器迁至 `pipeline/collect/`，测试与 CI 已切换至 v2。
- **M1 数据层**：完成。22 个产品的目录与覆盖说明见 [data/products.yaml](data/products.yaml)，原始发布记录存于 `data/releases/*.jsonl`（3,919 条），60 条能力全部审定为 `active`。
- **M2 处理层与评测**：完成。实现 OpenAI 封装、磁盘缓存、Stage 1 抽取与硬约束守卫，在 50 条分层金标准上评测 5 组模型配置并定型为 `gpt-6-luna@medium`（能力精确率 98.9%、召回率 97.7%、语义陷阱 16/16、硬约束 100%）。详见 [m2-eval-report.md](docs/redesign-2026-12/m2-eval-report.md)。
- **M3 全量回填与首次出现审核**：完成。3,919 条发布全量回填产出 **24,500 条变化**（`data/changes/*.jsonl`，0 报错，实测花费 $3.91），Stage 2（`gpt-6.2-sol@low`，实测 $3.05）结合冷启动审校定稿 **759 格** 首次出现矩阵（`data/firsts.yaml`：443 `confirmed` + 316 `pre_coverage`，0 未审候选）。详见 [m3-backfill-report.md](docs/redesign-2026-12/m3-backfill-report.md)。
- **M4 站点** 已完成，原周报优先首页与 A2 样式已由上方的动态流设计取代。原始[期刊样张](docs/redesign-2026-12/samples/a2-journal-lines.html)供历史参考。
- **M5 周报流水线与内测就绪**：工程设施已完成（`pipeline/weekly/` Stage ③ 新能力提议、Stage ④ 周报草稿与单产品限额硬约束、Buttondown 安全门控邮件渲染与发送器、`daily.yml` / `weekly.yml` / `deploy.yml` 工作流、`content/weekly/*.md` 校验）；接下来进入**连续 3 期仅发给自己的周报内测**（记录每期人工用时 ≤ 60 分钟）。
- **M6 公开**：待 3 期内测达标后推进（GitHub Pages 切换、放开公开邮件发送、对外发布）。

## 数据校验、构建与预览

需要 Python 3.11+（数据管道）与 Node.js 22+（静态站点）。安装依赖并运行测试、数据校验与站点构建：

```bash
# Python 数据层测试与校验
python -m pip install -e '.[dev]'
python -m pytest -q
python -m pipeline.validate

# Astro 静态站点开发、构建与本地预览
npm --prefix site run check
npm --prefix site run build
npm --prefix site run test:dist
npm --prefix site run preview
```

## 采集命令

```bash
# 增量采集全部 22 个产品（默认每源最近 30 条）
python -m pipeline.collect

# 指定产品全量采集
python -m pipeline.collect --products cursor,orca --full

# 仅拉取并报告，不写盘
python -m pipeline.collect --products claude --dry-run

# ChatGPT 遇到 403 时使用浏览器保存的官方页面快照
python -m pipeline.collect --products chatgpt --snapshot chatgpt=/abs/path/chatgpt.html
```

为避免 GitHub API 匿名限流（每小时 60 次），采集 GitHub Releases 来源时建议设置只读令牌：

```bash
export CHRONOLOG_GITHUB_READ_TOKEN=...
```

## LLM 处理与评测命令

复制 `.env.example` 为 `.env` 并填入 `OPENAI_API_KEY` 后即可运行：

```bash
# 对指定产品最近 N 条发布试跑 Stage 1 抽取（不写盘）
python -m pipeline.process --products claude-code,cursor --limit 3 --dry-run

# 运行 50 条分层金标准评测并打印误差诊断
python -m pipeline.eval.benchmark --models gpt-6-luna@medium gpt-6-luna@low --workers 8 --show-errors

# 运行 Stage 2 首次出现候选裁定并生成审校清单
python -m pipeline.firsts --model gpt-6.2-sol --reasoning-effort low --audit-md docs/redesign-2026-12/firsts-audit.md

# 运行 Stage 3（新能力提议）+ Stage 4（周报草稿与 PR 审阅包）
python -m pipeline.weekly run --week 2026-w50 --pr-body _runs/weekly-2026-w50-pr.md

# 本地预览 Buttondown 邮件排版（不发网络请求）
python -m pipeline.weekly buttondown --week 2026-w49 --dry-run --md-out _runs/email-2026-w49.md

# M5 内测：仅发送草稿预览邮件给自己（需设置 BUTTONDOWN_API_KEY 与 BUTTONDOWN_TEST_EMAIL）
python -m pipeline.weekly buttondown --week 2026-w49 --mode test
```

## 目录结构

```
data/
  products.yaml         22 个产品的元数据、形态、线路色、覆盖说明与来源配置
  capabilities.yaml     能力注册表（60 条已审定能力：30 核心 + 30 扩展）
  releases/*.jsonl      各产品的原始发布记录（按 date, id 排序，幂等合并）
  changes/*.jsonl       LLM 拆分后的 24,500 条变化记录（硬约束守卫通过）
  eval/                 M2 50 条分层评测样本与人工审定金标准（sample_50.yaml / gold_50.yaml）
  firsts.yaml           759 格已审定的能力 × 产品首次出现记录（443 confirmed + 316 pre_coverage）
  overrides.yaml        人工更正（LLM 重跑不覆盖）
content/
  weekly/               人写的周报 Markdown（含创刊样刊 2026-w49.md）
  capabilities/         可选的能力综述
  products/             可选的产品简介
site/
  src/pages/            Astro 页面、动态与搜索索引、RSS、v1 重定向
  src/components/       动态流、关注与收藏、日历、搜索、能力时间线
  src/lib/              构建期数据加载、归档整理、检索、浏览器本地偏好
  src/styles/           全局样式与首页响应式布局
  public/               站点标识、封面与本地产品图标
  tests/                构建产物、更新分片与原文锚点校验
DESIGN.md               布局、交互与资源说明
pipeline/
  collect/              官方来源采集器、目录校验、JSONL 存储与 CLI
  llm/                  OpenAI Provider、结构化输出、磁盘缓存与价格估算
  process/              Stage 1 提示词与 Schema、硬约束守卫、分块抽取与合并存储
  firsts/               Stage 2 首次出现证据汇集、强模型裁定与审校台账
  weekly/               Stage 3 新能力提议、Stage 4 周报草稿、Buttondown 邮件发送器
  eval/                 分层抽样脚本与多模型基准评测框架
  migrate/              v1 原始归档导入脚本
  validate.py           数据层结构与一致性校验（含 changes 逐字引文与能力守卫）
tests/                  单元测试与仓库数据校验测试
```
