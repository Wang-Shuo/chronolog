---
card_id: github-copilot-cli-2026-07-07-e1b2ab
date: '2026-07-07'
description: 'GitHub Copilot CLI · 2026-07-07 · Apps and Integrations: 7 changes in
  1.0.69 — Reload installed plugin extensions without restarting a session'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2762
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: f05cc1bdf55998b68d7ecb171affdab5fb164a05274becf4daec12b3c8d9c743
product: github-copilot-cli
product_name: GitHub Copilot CLI
record:
  card_id: github-copilot-cli-2026-07-07-e1b2ab
  comparison: ''
  date: '2026-07-07'
  description: 'GitHub Copilot CLI — 1.0.69: 7 Apps and Integrations changes'
  evidence:
  - quote: Reload installed plugin extensions without restarting a session
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Add a /plugins dashboard to manage installed plugins
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Disconnect a repo-scoped plugin's MCP server when the repo disables it
      or the session leaves the declaring repository
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Add /mcp list to show attached MCP servers and their status, and allow
      /mcp list and /plugin list to run while the agent is working
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Allow opening the /mcp manager while the agent is working to enable or
      disable servers mid-turn; add, edit, delete, and re-auth stay paused until the
      turn finishes
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Warn when multiple plugins define the same MCP server
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  - quote: Skip unnecessary MCP reloads when returning to an already-loaded session
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.69
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: github-copilot-cli
  product_name: GitHub Copilot CLI
  slug: 7-apps-and-integrations-changes-in-v1-0-69
  source_release: github-copilot-cli-2026-07-07-v1-0-69-github-350582031-19558357
  source_type: github_releases
  theme: apps-integrations
  title: 7 Apps and Integrations changes in v1.0.69
  type: change
related_changes:
- '[[Changes/OpenHands/2026-07-06-7-apps-and-integrations-changes-in-1-9-0|7 Apps
  and Integrations changes in 1.9.0]]'
- '[[Changes/Claude/2026-07-07-write-tools-for-the-microsoft-365-connector|Write tools
  for the Microsoft 365 connector]]'
- '[[Changes/Claude Code/2026-07-07-2-apps-and-integrations-changes-in-v2-1-203|2
  Apps and Integrations changes in v2.1.203]]'
source_release: '[[Releases/GitHub Copilot CLI/github-copilot-cli-2026-07-07-v1-0-69-github-350582031-19558357|github-copilot-cli-2026-07-07-v1-0-69-github-350582031-19558357]]'
source_type: github_releases
theme: apps-integrations
title: 7 Apps and Integrations changes in v1.0.69
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Apps and Integrations changes in v1.0.69

**GitHub Copilot CLI** · 2026-07-07 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/github/copilot-cli/releases/tag/v1.0.69) · from [[Releases/GitHub Copilot CLI/github-copilot-cli-2026-07-07-v1-0-69-github-350582031-19558357|1.0.69]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Reload installed plugin extensions without restarting a session

> Add a /plugins dashboard to manage installed plugins

> Disconnect a repo-scoped plugin's MCP server when the repo disables it or the session leaves the declaring repository

> Add /mcp list to show attached MCP servers and their status, and allow /mcp list and /plugin list to run while the agent is working

> Allow opening the /mcp manager while the agent is working to enable or disable servers mid-turn; add, edit, delete, and re-auth stay paused until the turn finishes

> Warn when multiple plugins define the same MCP server

> Skip unnecessary MCP reloads when returning to an already-loaded session

Source: https://github.com/github/copilot-cli/releases/tag/v1.0.69
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/GitHub Copilot CLI/2026-07-07-8-safety-and-privacy-changes-in-v1-0-69|8 Safety and Privacy changes in v1.0.69]] · Safety and Privacy
- [[Changes/GitHub Copilot CLI/2026-07-07-7-developer-workflow-changes-in-v1-0-69|7 Developer Workflow changes in v1.0.69]] · Developer Workflow
- [[Changes/GitHub Copilot CLI/2026-07-07-6-model-support-changes-in-v1-0-69|6 Model Support changes in v1.0.69]] · Model Support
- [[Changes/GitHub Copilot CLI/2026-07-07-warn-when-static-context-uses-most-of-the-prompt-budget-and-block-requests-when|Warn when static context uses most of the prompt budget and block requests…]] · Context Window
- [[Changes/GitHub Copilot CLI/2026-07-07-6-account-and-access-changes-in-v1-0-69|6 Account and Access changes in v1.0.69]] · Account and Access
- [[Changes/GitHub Copilot CLI/2026-07-07-5-reliability-and-performance-changes-in-v1-0-69|5 Reliability and Performance changes in v1.0.69]] · Reliability and Performance
- [[Changes/GitHub Copilot CLI/2026-07-07-3-mobile-and-desktop-changes-in-v1-0-69|3 Mobile and Desktop changes in v1.0.69]] · Mobile and Desktop
- [[Changes/GitHub Copilot CLI/2026-07-07-2-editor-experience-changes-in-v1-0-69|2 Editor Experience changes in v1.0.69]] · Editor Experience
- [[Changes/GitHub Copilot CLI/2026-07-07-keep-session-resume-working-when-token-timing-includes-fractional-milliseconds|Keep session resume working when token timing includes fractional milliseconds]] · Projects and Workspaces
- [[Changes/GitHub Copilot CLI/2026-07-07-improve-chronicle-cost-tips-with-more-precise-evidence-backed-recommendations|Improve /chronicle cost-tips with more precise evidence-backed recommendations]] · Pricing Model
- [[Changes/GitHub Copilot CLI/2026-07-07-double-press-esc-now-interrupts-the-running-main-turn-flushing-queued-messages-o|Double-press Esc now interrupts the running main turn (flushing queued messages)…]] · Agent Mode
- [[Changes/GitHub Copilot CLI/2026-07-07-5-interface-experience-changes-in-v1-0-69|5 Interface Experience changes in v1.0.69]] · Interface Experience
- [[Changes/GitHub Copilot CLI/2026-07-07-24-other-changes-in-v1-0-69|24 other changes in v1.0.69]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-07-07 · Claude Code · [[Changes/Claude Code/2026-07-07-2-apps-and-integrations-changes-in-v2-1-203|2 Apps and Integrations changes in v2.1.203]]
- Later: 2026-07-07 · Lovable · [[Changes/Lovable/2026-07-07-app-connector-github-api|App connector: GitHub API]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20github-copilot-cli-2026-07-07-e1b2ab&body=Card%3A%20Changes%2FGitHub%20Copilot%20CLI%2F2026-07-07-7-apps-and-integrations-changes-in-v1-0-69.md%0ACard%20ID%3A%20github-copilot-cli-2026-07-07-e1b2ab%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fgithub%2Fcopilot-cli%2Freleases%2Ftag%2Fv1.0.69%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->