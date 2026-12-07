# ChronoLog 能力清单（v2 审定版）

> 机器可读注册表：[data/capabilities.yaml](../../data/capabilities.yaml)。
> 已于 **2026-12-07** 基于 22 个产品全部 3,919 条真实发布记录完成审阅修订，共 **9 组 60 条能力**（30 条核心 + 30 条扩展），全部启用为 `status: active`。

## 1. 为什么重写旧的 23 条草案

计划初稿里的 23 条主要靠经验列举，对照 22 个产品的真实更新历史和官方文档后，暴露出四类问题：

1. **漏掉了 2025–2026 年高频演进的能力**：例如自主级别（`Autonomy modes`）、目标模式（`Goal mode`）、Agent 团队（`Agent teams`）、上下文压缩（`/compact`）、运行中插话（`Mid-turn steering`）、旁路提问（`/btw`）、推理强度调节（`/effort`）、快速模式（`/fast`）、自带模型（`BYOK`）。
2. **对“通用助手”和“IDE / 编辑器”覆盖太薄**：通用助手少了 `Projects`、`Canvas & artifacts`、`Apps & connectors`、`Web search`；IDE 少了 `Next-edit prediction`（Tab / NES）、`LSP`。
3. **对新增的“编排层”和国内产品考虑不足**：`T3 Code`、`Cindy`、`Orca`、`Qoder CN`、`CodeBuddy Code` 的核心差异（如 `Worktree isolation`、`Interactive diff review`、`Remote hosts`、`Session handoff`、`Codebase index / RepoWiki`）缺少承载。
4. **缺少分层与判定边界**：不分层会导致默认矩阵过长、冷启动审核超预算；没有 `include` / `exclude` 反例，LLM 归类容易混淆同形词（如 RAM memory vs 跨会话 Memory、Cursor Auto 选模型 vs Auto 审批档位、git hooks vs Agent Hooks）。

## 2. 2026-12-07 实证审阅与修订记录

对照 22 个产品的 3,919 条真实发布记录，逐条检查了“≥3 产品覆盖”“形态越界”“边界重叠”与“中英文日志别名”，做出以下修订并定稿：

1. **删去不达标的 1 条**：删除 `inline-edit`（在 `ide` 形态中仅 Cursor 与 Qoder CN 有明确证据，Windsurf 与 Cline 均未命中，不满足 ≥3 产品规则；编辑器分组保留 `next-edit` 与 `lsp`）。
2. **核心层 / 扩展层重排（保持 30 核心 + 30 扩展）**：
   - **提拔进核心层（+4）**：`agent-teams`（2026 年多 Agent 协作主线）、`context-compaction`（13 个产品高频迭代）、`reasoning-effort`（18 个产品覆盖）、`voice`（17 个产品覆盖，已全面扩散到编程工具）。
   - **降入扩展层（-4）**：`web-search`（已成通用基础设施）、`parallel-sessions`（与 `worktree-isolation`/`multi-harness`/`agent-teams` 相邻）、`custom-agents`（与 `subagents` 易混，保留在扩展层并明确区分）、`projects`（仅 4 个助手适用，助手在核心层仍有 12 项可比能力）。
3. **修正 10 处形态标注（`forms`）**：
   - `hooks` 补入 `cloud`（Devin、OpenHands 均已支持 Agent Hooks）→ 全形态；
   - `plugins` 补入 `cloud`、`assistant`（Devin、OpenHands、Claude 应用的统一 Plugins 页与插件）→ 全形态；
   - `headless-sdk` 补入 `ide`、`desktop`（Cursor Agent SDK、Cline CLI、Qoder Agent SDK）；
   - `scheduled-tasks` 补入 `ide`（Cursor Automations / 定时任务）→ 全形态；
   - `remote-control` 补入 `ide`（Cursor 移动端/网页远控）；
   - `byok` 补入 `cloud`（OpenHands 支持自带 API key / 本地模型）；
   - `design-mode` 补入 `cloud`（Devin 2026-11-11 发布 Design Mode）；
   - `parallel-sessions` 补入 `cli`（Claude Code `claude agents` Agent view、OpenCode Desktop）；
   - `code-review` 补入 `orchestrator`（Cindy 内置 PR 评审 Agent）；
   - `todo-list` 补入 `orchestrator`（Orca / T3 Code 内置任务列表）；
   - `custom-instructions` 补入 `orchestrator`；`web-search` 移除 `orchestrator`。
4. **收紧 4 组高风险混淆边界并补齐中文别名**：
   - `mcp` vs `apps-connectors`：移除 `mcp.aliases` 中的泛称 `Connectors`，协议级 MCP 服务器归 `mcp`，一键 OAuth 的 SaaS 应用目录归 `apps-connectors`，Slack/Linear 反向触发 Agent 分别归 `chat-integration` / `issue-tracker`。
   - `autonomy-modes` vs `auto-model`：明确 Cursor 的 Auto mode（Cursor Router 自动选模型）归 `auto-model`，不归 `autonomy-modes`。
   - `skills` vs `custom-commands`：明确 `SKILL.md` 按需加载技能包归 `skills`，纯提示词模板命令归 `custom-commands`。
   - 清理重复别名（`background-agents` 中重复的 `Cloud Agents`，并在 `pipeline/validate.py` 加入重复别名校验），为 Qoder CN、CodeBuddy Code、Cindy 补齐中文别名（`子代理`、`排队消息`、`上下文压缩`、`用户级规则`、`离线交接`、`代码安全扫描`、`生图`、`成本统计` 等）。
5. **状态启用**：60 条全部由 `candidate` 转为 `active`。

## 3. 入选规则与分层设计

每条能力同时满足 5 条规则：
1. **可判定**：能凭官方公告判断“有 / 没有”，不靠主观印象。
2. **跨产品**：范围内至少 3 个产品已有或明显会跟进；单一产品独有的实验功能进周报，不进矩阵。
3. **稳定**：有清晰的“首次出现”事件，不是一次 UI 微调或参数变化。
4. **粒度适中**：不是“Agent”这种大词，也不是某条子命令的细节。
5. **与模型无关**：新模型上线是事件，不是能力；“推理强度调节”“自动选模型”才是能力。

分层：
- **核心层（`tier: core`，30 条）**：默认展示在能力矩阵中，在 M3 冷启动时必须全部完成人工确认。
- **扩展层（`tier: extended`，30 条）**：矩阵中默认折叠，供 LLM 归类与周报引用使用，冷启动后按需逐步补全首次出现日期。

## 4. 审定清单速览（9 组 · 60 条）

### 规划与执行（6）
- **核心（3）**：`plan-mode` 计划模式 · `autonomy-modes` 自主级别 · `goal-mode` 目标模式
- **扩展（3）**：`todo-list` 任务清单 · `mid-turn-steering` 运行中插话 · `side-questions` 旁路提问

### 多 Agent 与委派（8）
- **核心（5）**：`subagents` 子 Agent · `agent-teams` Agent 团队 · `background-agents` 后台 / 云端 Agent · `worktree-isolation` Worktree 隔离 · `multi-harness` 多厂商 Agent 接入
- **扩展（3）**：`custom-agents` 自定义 Agent · `parallel-sessions` 并行会话管理 · `session-handoff` 会话接力

### 上下文与记忆（9）
- **核心（4）**：`project-instructions` 项目指令文件 · `memory` 跨会话记忆 · `context-compaction` 上下文压缩 · `checkpoints` 检查点与回滚
- **扩展（5）**：`custom-instructions` 个人自定义指令 · `session-resume` 会话恢复与分叉 · `codebase-index` 代码库索引 · `multi-directory` 多目录工作区 · `projects` 项目空间

### 扩展与集成（11）
- **核心（6）**：`mcp` MCP 接入 · `skills` Skills · `hooks` Hooks · `plugins` 插件与市场 · `apps-connectors` 应用与连接器 · `headless-sdk` 无头模式与 SDK
- **扩展（5）**：`custom-commands` 自定义命令 · `ci-integration` CI 集成 · `ide-integration` 编辑器联动 · `chat-integration` 即时通讯入口 · `issue-tracker` 任务系统集成

### 权限与治理（5）
- **核心（2）**：`permission-rules` 权限规则 · `sandbox` 沙箱执行
- **扩展（3）**：`managed-settings` 组织级管控 · `telemetry` 可观测性导出 · `usage-visibility` 用量可见

### 模型与推理（4）
- **核心（2）**：`byok` 自带模型 · `reasoning-effort` 推理强度调节
- **扩展（2）**：`auto-model` 自动选模型 · `fast-mode` 快速模式

### 工具与多模态（8）
- **核心（4）**：`browser-use` 浏览器与电脑操作 · `voice` 语音 · `deep-research` 深度研究 · `canvas-artifacts` 画布与工件
- **扩展（4）**：`web-search` 网页搜索 · `image-input` 图片输入 · `image-generation` 图像生成 · `design-mode` 可视化编辑

### 协作与交付（7）
- **核心（3）**：`code-review` 代码审查 · `scheduled-tasks` 定时与触发任务 · `remote-control` 远程与移动端遥控
- **扩展（4）**：`pr-automation` PR 自动化 · `remote-hosts` 远端主机执行 · `diff-review-ui` 交互式 Diff 批注 · `share-sessions` 会话分享

### 编辑器内（2）
- **核心（1）**：`next-edit` 下一处编辑预测
- **扩展（1）**：`lsp` 语言服务器工具
