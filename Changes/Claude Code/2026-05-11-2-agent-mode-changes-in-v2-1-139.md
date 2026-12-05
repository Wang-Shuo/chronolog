---
card_id: claude-code-2026-05-11-f49f9d
date: '2026-05-11'
description: 'Claude Code · 2026-05-11 · Agent Mode: 2 changes in v2.1.139 — Added
  agent view (Research Preview): a single list of every Claude Code session — running…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1040
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 86ddce0224bbe77a451fe513968aa233b8d01e5cdcc821ddaba0758728c38c22
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-05-11-f49f9d
  comparison: ''
  date: '2026-05-11'
  description: 'Claude Code — v2.1.139: 2 Agent Mode changes'
  evidence:
  - quote: 'Added agent view (Research Preview): a single list of every Claude Code
      session — running, blocked on you, or done. Run `claude agents` to get started.
      See https://code.claude.com/docs/en/agent-view'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.139
  - quote: API requests from subagents now carry `x-claude-code-agent-id` / `x-claude-code-parent-agent-id`
      headers, and `claude_code.llm_request` OTEL spans include `agent_id` / `parent_agent_id`
      attributes
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.139
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-agent-mode-changes-in-v2-1-139
  source_release: claude-code-2026-05-11-v2-1-139-github-320692766-5e65de7d
  source_type: github_releases
  theme: agent-mode
  title: 2 Agent Mode changes in v2.1.139
  type: change
related_changes:
- '[[Changes/Replit/2026-05-08-agent-accepts-svg-uploads|Agent accepts SVG uploads]]'
- '[[Changes/OpenCode/2026-05-09-core-added-the-scout-agent-for-repo-research-docs-lookup-and-dependency-source-i|Core
  Added the Scout agent for repo research, docs lookup, and dependency-source…]]'
- '[[Changes/OpenCode/2026-05-10-core-fixed-a-plan-mode-security-bypass-where-subagents-could-ignore-parent-agent|Core
  Fixed a Plan Mode security bypass where subagents could ignore parent-agent…]]'
source_release: '[[Releases/Claude Code/claude-code-2026-05-11-v2-1-139-github-320692766-5e65de7d|claude-code-2026-05-11-v2-1-139-github-320692766-5e65de7d]]'
source_type: github_releases
theme: agent-mode
title: 2 Agent Mode changes in v2.1.139
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Agent Mode changes in v2.1.139

**Claude Code** · 2026-05-11 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.139) · from [[Releases/Claude Code/claude-code-2026-05-11-v2-1-139-github-320692766-5e65de7d|v2.1.139]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added agent view (Research Preview): a single list of every Claude Code session — running, blocked on you, or done. Run `claude agents` to get started. See https://code.claude.com/docs/en/agent-view

> API requests from subagents now carry `x-claude-code-agent-id` / `x-claude-code-parent-agent-id` headers, and `claude_code.llm_request` OTEL spans include `agent_id` / `parent_agent_id` attributes

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.139
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-05-11-fixed-skill-name-permission-rules-the-wildcard-form-now-works-as-a-prefix-match|Fixed Skill(name ) permission rules]] · Safety and Privacy
- [[Changes/Claude Code/2026-05-11-added-hook-args-string-field-exec-form-that-spawns-the-command-directly-without|Added hook args: string field (exec form) that spawns the command directly…]] · Developer Workflow
- [[Changes/Claude Code/2026-05-11-context-all-per-skill-token-estimates-now-account-for-the-model-s-tokenizer-and|/context all per-skill token estimates now account for the model's tokenizer…]] · Context Window
- [[Changes/Claude Code/2026-05-11-added-goal-command-set-a-completion-condition-and-claude-keeps-working-across-tu|Added /goal command]] · Apps and Integrations
- [[Changes/Claude Code/2026-05-11-8-apps-and-integrations-changes-in-v2-1-139|8 Apps and Integrations changes in v2.1.139]] · Apps and Integrations
- [[Changes/Claude Code/2026-05-11-compaction-prompt-now-asks-the-model-to-preserve-sensitive-user-instructions|Compaction prompt now asks the model to preserve sensitive user instructions]] · Model Support
- [[Changes/Claude Code/2026-05-11-vscode-press-cmd-ctrl-shift-t-to-reopen-the-most-recently-closed-session-tab-con|VSCode Press Cmd/Ctrl+Shift+T to reopen the most recently closed session tab…]] · Editor Experience
- [[Changes/Claude Code/2026-05-11-added-scroll-speed-command-to-tune-mouse-wheel-scroll-speed-with-a-live-preview|Added /scroll-speed command to tune mouse wheel scroll speed with a live preview]] · Reliability and Performance
- [[Changes/Claude Code/2026-05-11-added-transcript-view-navigation-for-keyboard-shortcuts-to-jump-between-user-pro|Added transcript view navigation]] · Interface Experience
- [[Changes/Claude Code/2026-05-11-added-hook-continueonblock-config-option-for-posttooluse-set-to-true-to-feed-the|Added hook continueOnBlock config option for PostToolUse]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-05-10 · OpenCode · [[Changes/OpenCode/2026-05-10-core-fixed-a-plan-mode-security-bypass-where-subagents-could-ignore-parent-agent|Core Fixed a Plan Mode security bypass where subagents could ignore parent-agent…]]
- Later: 2026-05-11 · Cursor · [[Changes/Cursor/2026-05-11-mention-cursor-in-any-teams-channel-to-delegate-a-task-to-a-cloud-agent-or-pull-d30c31|Mention @Cursor in any Teams channel to delegate a task to a cloud agent or pull…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-05-11-f49f9d&body=Card%3A%20Changes%2FClaude%20Code%2F2026-05-11-2-agent-mode-changes-in-v2-1-139.md%0ACard%20ID%3A%20claude-code-2026-05-11-f49f9d%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.139%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->