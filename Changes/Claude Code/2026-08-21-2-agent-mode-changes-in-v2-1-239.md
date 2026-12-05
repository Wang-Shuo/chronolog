---
card_id: claude-code-2026-08-21-3c529e
date: '2026-08-21'
description: 'Claude Code · 2026-08-21 · Agent Mode: 2 changes in v2.1.239 — `ListAgents`
  now tells a session its own name (the one peers use to message it), and…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1142
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: e9c6300fd9b12b12ed2c6cfcfd121135f9020cc713416482ccd831e4f89fc63d
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-08-21-3c529e
  comparison: ''
  date: '2026-08-21'
  description: 'Claude Code — v2.1.239: 2 Agent Mode changes'
  evidence:
  - quote: '`ListAgents` now tells a session its own name (the one peers use to message
      it), and `SendMessage` to your own name says so instead of "no agent named …"'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
  - quote: '`ListAgents` and `/list-agents` now list your live teammates (previously
      only subagents and other sessions appeared, so a reachable teammate looked absent)'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-agent-mode-changes-in-v2-1-239
  source_release: claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918
  source_type: github_releases
  theme: agent-mode
  title: 2 Agent Mode changes in v2.1.239
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-08-20-12-agent-mode-changes-in-rust-v0-149-0|12 Agent
  Mode changes in rust-v0.149.0]]'
- '[[Changes/Google Antigravity/2026-08-20-3-agent-mode-changes-in-hub-v2-9-1-remote-control-faster|3
  Agent Mode changes in HUB v2.9.1 — Remote Control, faster…]]'
- '[[Changes/Kimi Code/2026-08-20-2-agent-mode-changes-in-kimi-code-0-38-0|2 Agent
  Mode changes in Kimi Code 0.38.0]]'
source_release: '[[Releases/Claude Code/claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918|claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918]]'
source_type: github_releases
theme: agent-mode
title: 2 Agent Mode changes in v2.1.239
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Agent Mode changes in v2.1.239

**Claude Code** · 2026-08-21 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.239) · from [[Releases/Claude Code/claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918|v2.1.239]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> `ListAgents` now tells a session its own name (the one peers use to message it), and `SendMessage` to your own name says so instead of "no agent named …"

> `ListAgents` and `/list-agents` now list your live teammates (previously only subagents and other sessions appeared, so a reachable teammate looked absent)

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-08-21-3-interface-experience-changes-in-v2-1-239|3 Interface Experience changes in v2.1.239]] · Interface Experience
- [[Changes/Claude Code/2026-08-21-2-developer-workflow-changes-in-v2-1-239|2 Developer Workflow changes in v2.1.239]] · Developer Workflow
- [[Changes/Claude Code/2026-08-21-persistent-retry-mode-claude-code-retry-watchdog-now-fails-immediately-on-organi|Persistent retry mode (CLAUDE_CODE_RETRY_WATCHDOG) now fails immediately…]] · Pricing Model
- [[Changes/Claude Code/2026-08-21-2-apps-and-integrations-changes-in-v2-1-239|2 Apps and Integrations changes in v2.1.239]] · Apps and Integrations
- [[Changes/Claude Code/2026-08-21-claude-in-chrome-clear-now-closes-the-session-s-chrome-tab-group-and-empty-group|Claude in Chrome]] · Editor Experience
- [[Changes/Claude Code/2026-08-21-improved-the-reminder-shown-after-compaction-so-a-skill-s-original-arguments-are|Improved the reminder shown after compaction so a skill's original arguments are not…]] · Context Window
- [[Changes/Claude Code/2026-08-21-remote-sessions-images-uploaded-from-mobile-now-include-their-saved-file-path-so|Remote sessions: images uploaded from mobile now include their saved file path…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-08-21-fixed-fullscreen-mode-answering-a-permission-prompt-or-pressing-a-button-when-yo|Fixed fullscreen mode answering a permission prompt or pressing a button when you…]] · Safety and Privacy
- [[Changes/Claude Code/2026-08-21-windows-cross-session-messaging-is-now-available-so-claude-code-sessions-across|Windows: cross-session messaging is now available, so Claude Code sessions across…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-08-21-alpine-musl-builds-native-image-paste-clipboard-and-audio-capture-add-ons-now-lo|Alpine/musl builds: native image paste, clipboard, and audio-capture add-ons now…]] · Voice and Audio
- [[Changes/Claude Code/2026-08-21-added-claude-api-upgrade-to-migrate-python-projects-from-anthropic-0-x-to-1-x-an|Added /claude-api upgrade to migrate Python projects from anthropic 0.x to 1.x…]] · Other changes
- [[Changes/Claude Code/2026-08-21-5-other-changes-in-v2-1-239|5 other changes in v2.1.239]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-08-20 · Kimi Code · [[Changes/Kimi Code/2026-08-20-2-agent-mode-changes-in-kimi-code-0-38-0|2 Agent Mode changes in Kimi Code 0.38.0]]
- Later: 2026-08-21 · OpenCode · [[Changes/OpenCode/2026-08-21-surface-failed-subagent-tool-calls-with-a-resumable-task-id|Surface failed subagent tool calls with a resumable task_id]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-08-21-3c529e&body=Card%3A%20Changes%2FClaude%20Code%2F2026-08-21-2-agent-mode-changes-in-v2-1-239.md%0ACard%20ID%3A%20claude-code-2026-08-21-3c529e%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.239%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->