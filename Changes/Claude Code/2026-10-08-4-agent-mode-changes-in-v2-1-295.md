---
card_id: claude-code-2026-10-08-bbafbd
date: '2026-10-08'
description: 'Claude Code · 2026-10-08 · Agent Mode: 4 changes in v2.1.295 — Changed
  subagents to preload at most 32 skills from the `skills` field, each once; a subagent…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1190
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 12eb3c5f67dc2c9c34a114aba9727af764bb13fabe728f4bbe10a631facf6ed8
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-10-08-bbafbd
  comparison: ''
  date: '2026-10-08'
  description: 'Claude Code — v2.1.295: 4 Agent Mode changes'
  evidence:
  - quote: Changed subagents to preload at most 32 skills from the `skills` field,
      each once; a subagent with the Skill tool can still invoke the rest
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.295
  - quote: 'Changed `claude agents` stopped with its background service (macOS, or
      Linux without the service installed): running sessions now stop in about a minute
      unless it is run again, and a notice says so'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.295
  - quote: 'Self-hosted runner: Changed the runner to stop passing `CCR_AUTO_MODE_ALLOW`,
      `CCR_AUTO_MODE_ENVIRONMENT` and `CCR_AUTO_MODE_SOFT_DENY` into a session''s
      environment'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.295
  - quote: '[Cloud sessions] Improved the setup script box in the cloud environment
      form: it starts taller, grows with your script, and can be resized by dragging'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.295
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 4-agent-mode-changes-in-v2-1-295
  source_release: claude-code-2026-10-08-v2-1-295-github-407134589-d5c87510
  source_type: github_releases
  theme: agent-mode
  title: 4 Agent Mode changes in v2.1.295
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-10-07-9-agent-mode-changes-in-rust-v0-161-0|9 Agent Mode
  changes in rust-v0.161.0]]'
- '[[Changes/GitHub Copilot CLI/2026-10-07-clicking-a-truncated-compact-shell-command-expands-it|Clicking
  a truncated compact shell command expands it]]'
- '[[Changes/Google Antigravity/2026-10-07-2-agent-mode-changes-in-hub-v2-21-1-advanced-search|2
  Agent Mode changes in HUB v2.21.1 — Advanced Search…]]'
source_release: '[[Releases/Claude Code/claude-code-2026-10-08-v2-1-295-github-407134589-d5c87510|claude-code-2026-10-08-v2-1-295-github-407134589-d5c87510]]'
source_type: github_releases
theme: agent-mode
title: 4 Agent Mode changes in v2.1.295
type: change
---

<!-- chronolog:begin region="header" -->
# 4 Agent Mode changes in v2.1.295

**Claude Code** · 2026-10-08 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.295) · from [[Releases/Claude Code/claude-code-2026-10-08-v2-1-295-github-407134589-d5c87510|v2.1.295]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Changed subagents to preload at most 32 skills from the `skills` field, each once; a subagent with the Skill tool can still invoke the rest

> Changed `claude agents` stopped with its background service (macOS, or Linux without the service installed): running sessions now stop in about a minute unless it is run again, and a notice says so

> Self-hosted runner: Changed the runner to stop passing `CCR_AUTO_MODE_ALLOW`, `CCR_AUTO_MODE_ENVIRONMENT` and `CCR_AUTO_MODE_SOFT_DENY` into a session's environment

> [Cloud sessions] Improved the setup script box in the cloud environment form: it starts taller, grows with your script, and can be resized by dragging

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.295
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-10-08-added-a-line-on-stderr-when-it-is-a-terminal-that-says-what-a-claude-p-run-is-wa|Added a line on stderr, when it is a terminal, that says what a claude -p run…]] · Developer Workflow
- [[Changes/Claude Code/2026-10-08-improved-token-counts-behind-a-claude-apps-gateway-on-amazon-bedrock-which-conte|Improved token counts behind a Claude apps gateway on Amazon Bedrock…]] · Context Window
- [[Changes/Claude Code/2026-10-08-changed-ctrl-c-at-the-idle-prompt-of-an-attached-background-session-to-leave-a-p|Changed Ctrl+C at the idle prompt of an attached background session to leave…]] · Automation and Scheduling
- [[Changes/Claude Code/2026-10-08-14-apps-and-integrations-changes-in-v2-1-295|14 Apps and Integrations changes in v2.1.295]] · Apps and Integrations
- [[Changes/Claude Code/2026-10-08-added-support-for-forceloginmethod-gateway-and-forcelogingatewayurl-in-your-own|Added support for forceLoginMethod: "gateway" and forceLoginGatewayUrl…]] · Account and Access
- [[Changes/Claude Code/2026-10-08-changed-tab-stops-to-count-from-where-a-text-starts-instead-of-from-the-screen-s|Changed tab stops to count from where a text starts instead of from the screen's left edge]] · Editor Experience
- [[Changes/Claude Code/2026-10-08-changed-the-claude-apps-gateway-to-start-with-a-warning-and-serve-a-desktop-poli|Changed the Claude apps gateway to start with a warning and serve a desktop policy…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-10-08-2-interface-experience-changes-in-v2-1-295|2 Interface Experience changes in v2.1.295]] · Interface Experience
- [[Changes/Claude Code/2026-10-08-3-model-support-changes-in-v2-1-295|3 Model Support changes in v2.1.295]] · Model Support
- [[Changes/Claude Code/2026-10-08-5-safety-and-privacy-changes-in-v2-1-295|5 Safety and Privacy changes in v2.1.295]] · Safety and Privacy
- [[Changes/Claude Code/2026-10-08-claude-tag-changed-claude-s-notice-that-a-channel-shared-across-enterprise-grid|Claude Tag Changed Claude's notice that a channel shared across Enterprise Grid…]] · Enterprise and Administration
- [[Changes/Claude Code/2026-10-08-14-other-changes-in-v2-1-295|14 other changes in v2.1.295]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-10-07 · Google Antigravity · [[Changes/Google Antigravity/2026-10-07-2-agent-mode-changes-in-hub-v2-21-1-advanced-search|2 Agent Mode changes in HUB v2.21.1 — Advanced Search…]]
- Later: 2026-10-08 · Codex CLI · [[Changes/Codex CLI/2026-10-08-14-agent-mode-changes-in-rust-v0-162-0|14 Agent Mode changes in rust-v0.162.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-10-08-bbafbd&body=Card%3A%20Changes%2FClaude%20Code%2F2026-10-08-4-agent-mode-changes-in-v2-1-295.md%0ACard%20ID%3A%20claude-code-2026-10-08-bbafbd%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.295%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->