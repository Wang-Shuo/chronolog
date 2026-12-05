---
card_id: claude-code-2026-04-23-c87fd9
date: '2026-04-23'
description: 'Claude Code · 2026-04-23 · Apps and Integrations: 5 changes in v2.1.118
  — Create and switch between named custom themes from `/theme`, or hand-edit JSON
  files…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2687
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: f97083b70768b78ef010e85d024d80761ceac94be70b7c9cb5c0a89ca1f71a7d
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-04-23-c87fd9
  comparison: ''
  date: '2026-04-23'
  description: 'Claude Code — v2.1.118: 5 Apps and Integrations changes'
  evidence:
  - quote: Create and switch between named custom themes from `/theme`, or hand-edit
      JSON files in `~/.claude/themes/`; plugins can also ship themes via a `themes/`
      directory
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
  - quote: 'Hooks can now invoke MCP tools directly via `type: "mcp_tool"`'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
  - quote: Added `claude plugin tag` to create release git tags for plugins with version
      validation
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
  - quote: '`/color` now syncs the session accent color to claude.ai/code when Remote
      Control is connected'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
  - quote: When auto-update skips a plugin due to another plugin's version constraint,
      the skip now appears in `/doctor` and the `/plugin` Errors tab
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 5-apps-and-integrations-changes-in-v2-1-118
  source_release: claude-code-2026-04-23-v2-1-118-github-312487295-b3c6b04c
  source_type: github_releases
  theme: apps-integrations
  title: 5 Apps and Integrations changes in v2.1.118
  type: change
related_changes:
- '[[Changes/Devin/2026-04-22-repository-permissions-decoupled-from-git-integrations|Repository
  Permissions Decoupled from Git Integrations]]'
- '[[Changes/Devin/2026-04-22-mcp-oauth-token-expiry-warnings|MCP OAuth Token Expiry
  Warnings]]'
- '[[Changes/Claude Code/2026-04-23-3-apps-and-integrations-changes-in-v2-1-119|3
  Apps and Integrations changes in v2.1.119]]'
source_release: '[[Releases/Claude Code/claude-code-2026-04-23-v2-1-118-github-312487295-b3c6b04c|claude-code-2026-04-23-v2-1-118-github-312487295-b3c6b04c]]'
source_type: github_releases
theme: apps-integrations
title: 5 Apps and Integrations changes in v2.1.118
type: change
---

<!-- chronolog:begin region="header" -->
# 5 Apps and Integrations changes in v2.1.118

**Claude Code** · 2026-04-23 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.118) · from [[Releases/Claude Code/claude-code-2026-04-23-v2-1-118-github-312487295-b3c6b04c|v2.1.118]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Create and switch between named custom themes from `/theme`, or hand-edit JSON files in `~/.claude/themes/`; plugins can also ship themes via a `themes/` directory

> Hooks can now invoke MCP tools directly via `type: "mcp_tool"`

> Added `claude plugin tag` to create release git tags for plugins with version validation

> `/color` now syncs the session accent color to claude.ai/code when Remote Control is connected

> When auto-update skips a plugin due to another plugin's version constraint, the skip now appears in `/doctor` and the `/plugin` Errors tab

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.118
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-04-23-2-agent-mode-changes-in-v2-1-118|2 Agent Mode changes in v2.1.118]] · Agent Mode
- [[Changes/Claude Code/2026-04-23-wsl-on-windows-can-now-inherit-windows-side-managed-settings-via-the-wslinherits|WSL on Windows can now inherit Windows-side managed settings…]] · Developer Workflow
- [[Changes/Claude Code/2026-04-23-added-disable-updates-env-var-to-completely-block-all-update-paths-including-man|Added DISABLE_UPDATES env var to completely block all update paths including…]] · Enterprise and Administration
- [[Changes/Claude Code/2026-04-23-fixed-mcp-step-up-authorization-silently-refreshing-instead-of-prompting-for-re|Fixed MCP step-up authorization silently refreshing instead of prompting…]] · Safety and Privacy
- [[Changes/Claude Code/2026-04-23-merged-cost-and-stats-into-usage-both-remain-as-typing-shortcuts-that-open-the-r|Merged /cost and /stats into /usage]] · Editor Experience
- [[Changes/Claude Code/2026-04-23-2-interface-experience-changes-in-v2-1-118|2 Interface Experience changes in v2.1.118]] · Interface Experience
- [[Changes/Claude Code/2026-04-23-continue-resume-now-find-sessions-that-added-the-current-directory-via-add-dir|--continue/--resume now find sessions that added the current directory via /add-dir]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-04-23 · Claude Code · [[Changes/Claude Code/2026-04-23-3-apps-and-integrations-changes-in-v2-1-119|3 Apps and Integrations changes in v2.1.119]]
- Later: 2026-04-23 · Codex CLI · [[Changes/Codex CLI/2026-04-23-12-apps-and-integrations-changes-in-rust-v0-124-0|12 Apps and Integrations changes in rust-v0.124.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-04-23-c87fd9&body=Card%3A%20Changes%2FClaude%20Code%2F2026-04-23-5-apps-and-integrations-changes-in-v2-1-118.md%0ACard%20ID%3A%20claude-code-2026-04-23-c87fd9%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.118%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->