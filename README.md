# ChronoLog (v2)

ChronoLog 追踪 AI 编程工具、Agent 编排层与通用 AI 助手的官方更新日志，沉淀为每周一期的中文周报与“能力 × 产品”矩阵。

- 产品定位与原则：[PRODUCT.md](PRODUCT.md)
- 重构决策日志：[docs/redesign-2026-12/decisions.md](docs/redesign-2026-12/decisions.md)
- v2.0 实施计划：[docs/redesign-2026-12/implementation-plan.md](docs/redesign-2026-12/implementation-plan.md)
- 优化版种子能力清单：[docs/redesign-2026-12/capabilities.md](docs/redesign-2026-12/capabilities.md)（注册表：[data/capabilities.yaml](data/capabilities.yaml)）
- 视觉样张：[docs/redesign-2026-12/samples/a2-journal-lines.html](docs/redesign-2026-12/samples/a2-journal-lines.html)

> v1（Quartz / Obsidian、45 个产品、按主题组织）完整冻结在 git tag `v1-quartz-final`。

## 当前进度

- **M0 清理与骨架**：完成。v1 产物与旧管道已移除，采集器迁至 `pipeline/collect/`，测试与 CI 已切换至 v2。
- **M1 数据层**：完成。22 个产品的目录与覆盖说明见 [data/products.yaml](data/products.yaml)，原始发布记录存于 `data/releases/*.jsonl`。
- **M2–M6**：待确认能力清单后继续推进（LLM 处理与评测 → 回填与首次出现审核 → Astro 站点 → 周报内测 → 公开）。

## 本地开发

需要 Python 3.11+。安装依赖并运行测试与数据校验：

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m pipeline.validate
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

## 目录结构

```
data/
  products.yaml         22 个产品的元数据、形态、线路色、覆盖说明与来源配置
  capabilities.yaml     能力注册表（61 条候选能力，待人工审定为 active）
  releases/*.jsonl      各产品的原始发布记录（按 date, id 排序，幂等合并）
  changes/              LLM 拆分后的变化记录（M2 起填充）
  firsts.yaml           能力 × 产品首次出现记录（M3 起填充）
  overrides.yaml        人工更正（LLM 重跑不覆盖）
content/
  weekly/               人写的周报 Markdown（M5）
  capabilities/         可选的能力综述
  products/             可选的产品简介
pipeline/
  collect/              官方来源采集器、目录校验、JSONL 存储与 CLI
  migrate/              v1 原始归档导入脚本
  validate.py           数据层结构与一致性校验
tests/                  单元测试与仓库数据校验测试
```
