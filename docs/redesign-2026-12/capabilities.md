# ChronoLog 种子能力清单（v2 优化版）

> 机器可读注册表：[data/capabilities.yaml](../../data/capabilities.yaml)。
> 当前全部条目的 `status` 均为 `candidate`；按照决策 5，只有人工审定后才改为 `active`。

## 1. 为什么重写旧的 23 条草案

计划初稿里的 23 条主要靠经验列举，对照 22 个产品的真实更新历史和官方文档后，暴露出四类问题：

1. **漏掉了 2026 年高频演进的能力**：例如自主级别（`Autonomy modes`：Auto / YOLO / Accept edits，10 个产品）、目标模式（`Goal mode`：`/goal`、`/loop`、Long-running agents，6 个产品）、上下文压缩（`/compact`，10 个产品）、运行中插话（`Mid-turn steering`）、旁路提问（`/btw`）、推理强度调节（`/effort`，14 个产品）、快速模式（`/fast`，10 个产品）、自带模型（`BYOK`，17 个产品）。
2. **对“通用助手”和“IDE / 编辑器”覆盖太薄**：通用助手少了 `Projects`、`Canvas & artifacts`、`Apps & connectors`、`Web search`；IDE 少了 `Next-edit prediction`（Tab / NES）、`Inline edit`、`LSP`。
3. **对新增的“编排层”和国内产品考虑不足**：`T3 Code`、`Cindy`、`Orca`、`Qoder CN`、`CodeBuddy Code` 的核心差异（如 `Interactive diff review`、`Remote hosts`、`Session handoff`、`Codebase index / RepoWiki`）没有位置放。
4. **缺少分层与判定边界**：如果把所有能力一股脑塞进默认矩阵，表格会太长、冷启动审核成本过高；没有 `include` / `exclude` 反例，LLM 归类又容易把“内存占用”归成 `Memory`、把“git hooks”归成 `Hooks`。

## 2. 方法与入选规则

本版清单综合了两类一手材料：
- **归档语料统计**：对 v1 归档中 17 个范围内产品的 38,585 条引文做 n-gram、斜杠命令与概念覆盖统计，并用新增 5 个产品的真实发布记录（共 3,873 条发布）复核。
- **官方文档结构调研**：梳理了 Claude Code、Codex、Cursor、Gemini CLI、Copilot、ChatGPT、Claude 以及 T3 Code、Cindy、Orca、CodeBuddy、Qoder CN 的官方文档目录与功能命名。

每条能力须同时满足 5 条规则：
1. **可判定**：能凭官方公告判断“有 / 没有”，不靠主观印象。
2. **跨产品**：范围内至少 3 个产品已有或明显会跟进；单一产品独有的实验功能进周报，不进矩阵。
3. **稳定**：有清晰的“首次出现”事件，不是一次 UI 微调或参数变化。
4. **粒度适中**：不是“Agent”这种大词，也不是某条子命令的细节。
5. **与模型无关**：新模型上线是事件，不是能力；“推理强度调节”“自动选模型”才是能力。

## 3. 分层设计

共 **61 条能力**，分为 **9 个分组**、**2 个层级**：

- **核心层（`tier: core`，30 条）**：默认展示在能力矩阵中，在 M3 冷启动时必须全部完成人工确认。覆盖 22 个产品的适用形态后共约 447 格，其中存在候选证据、需要人工逐格确认的预计在 150–250 格之间，控制在 2–3 小时内可完成。
- **扩展层（`tier: extended`，31 条）**：矩阵中默认折叠，供 LLM 归类与周报引用使用，冷启动后按需逐步补全首次出现日期。

## 4. 完整清单速览

### 规划与执行（6）
- **核心**：`plan-mode` 计划模式 · `autonomy-modes` 自主级别 · `goal-mode` 目标模式
- **扩展**：`todo-list` 任务清单 · `mid-turn-steering` 运行中插话 · `side-questions` 旁路提问

### 多 Agent 与委派（8）
- **核心**：`subagents` 子 Agent · `custom-agents` 自定义 Agent · `parallel-sessions` 并行会话管理 · `background-agents` 后台 / 云端 Agent · `multi-harness` 多厂商 Agent 接入 · `worktree-isolation` Worktree 隔离
- **扩展**：`agent-teams` Agent 团队 · `session-handoff` 会话接力

### 上下文与记忆（9）
- **核心**：`project-instructions` 项目指令文件 · `memory` 跨会话记忆 · `checkpoints` 检查点与回滚 · `projects` 项目空间
- **扩展**：`custom-instructions` 个人自定义指令 · `context-compaction` 上下文压缩 · `session-resume` 会话恢复与分叉 · `codebase-index` 代码库索引 · `multi-directory` 多目录工作区

### 扩展与集成（11）
- **核心**：`mcp` MCP 接入 · `skills` Skills · `hooks` Hooks · `plugins` 插件与市场 · `apps-connectors` 应用与连接器 · `headless-sdk` 无头模式与 SDK
- **扩展**：`custom-commands` 自定义命令 · `ci-integration` CI 集成 · `ide-integration` 编辑器联动 · `chat-integration` 即时通讯入口 · `issue-tracker` 任务系统集成

### 权限与治理（5）
- **核心**：`permission-rules` 权限规则 · `sandbox` 沙箱执行
- **扩展**：`managed-settings` 组织级管控 · `telemetry` 可观测性导出 · `usage-visibility` 用量可见

### 模型与推理（4）
- **核心**：`byok` 自带模型
- **扩展**：`auto-model` 自动选模型 · `reasoning-effort` 推理强度调节 · `fast-mode` 快速模式

### 工具与多模态（8）
- **核心**：`web-search` 网页搜索 · `browser-use` 浏览器与电脑操作 · `deep-research` 深度研究 · `canvas-artifacts` 画布与工件
- **扩展**：`image-input` 图片输入 · `voice` 语音 · `image-generation` 图像生成 · `design-mode` 可视化编辑

### 协作与交付（7）
- **核心**：`code-review` 代码审查 · `scheduled-tasks` 定时与触发任务 · `remote-control` 远程与移动端遥控
- **扩展**：`pr-automation` PR 自动化 · `remote-hosts` 远端主机执行 · `diff-review-ui` 交互式 Diff 批注 · `share-sessions` 会话分享

### 编辑器内（3）
- **核心**：`next-edit` 下一处编辑预测
- **扩展**：`inline-edit` 行内编辑 · `lsp` 语言服务器工具

## 5. 待审定项

审阅 `data/capabilities.yaml` 时重点确认三件事：
1. **核心与扩展的划界**：例如 `voice`、`context-compaction`、`reasoning-effort`、`agent-teams` 目前放在扩展层，是否需要提为核心层；或者核心层里是否有想降到扩展层的。
2. **合并或拆分**：例如 `apps-connectors`（面向助手和云端的应用连接器）与 `mcp` 是否保持分开；`custom-agents` 与 `plugins` 均保留在核心层是否合适。
3. **适用形态**：每一条的 `forms` 决定矩阵里哪些产品留空、哪些显示“—”。
