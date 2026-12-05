---
card_id: codex-cli-2026-03-10-6425d7
date: '2026-03-10'
description: 'Codex CLI · 2026-03-10 · Apps and Integrations: 11 changes in 0.113.0
  — Expanded plugin workflows with curated marketplace discovery, richer `plugin/list`…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2643
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 9b404074122d2db65641b80b667f2e1b345b93d754f011458c3ffc632810917f
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-03-10-6425d7
  comparison: ''
  date: '2026-03-10'
  description: 'Codex CLI — 0.113.0: 11 Apps and Integrations changes'
  evidence:
  - quote: 'Expanded plugin workflows with curated marketplace discovery, richer `plugin/list`
      metadata, install-time auth checks, and a `plugin/uninstall` endpoint. (#13712,
      #13540, #13685, #14111)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13540 support plugin/list. @xl-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13685 check app auth in plugin/install @sayan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13621 [elicitations] Switch to use MCP style elicitation payload for
      mcp tool approvals. @mzeng-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13711 feat: structured plugin parsing @sayan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13712 feat: Add curated plugin marketplace + Metadata Cleanup. @xl-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13921 chore: use @plugin instead of $plugin for plaintext mentions @sayan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#13807 [elicitations] Support always allow option for mcp tool calls.
      @mzeng-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#14050 fix(plugin): Also load curated plugins for TUI. @xl-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#14101 Stabilize shell approval MCP test @aibrahim-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  - quote: '#14111 chore: plugin/uninstall endpoint @sayan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.113.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 11-apps-and-integrations-changes-in-rust-v0-113-0
  source_release: codex-cli-2026-03-10-rust-v0-113-0-github-294999501-e594ccb6
  source_type: github_releases
  theme: apps-integrations
  title: 11 Apps and Integrations changes in rust-v0.113.0
  type: change
related_changes:
- '[[Changes/Raycast/2026-03-09-3-apps-and-integrations-changes-in-raycast-windows-0-48|3
  Apps and Integrations changes in Raycast windows 0.48]]'
- '[[Changes/Windsurf/2026-03-09-mcp|MCP]]'
- '[[Changes/Claude Code/2026-03-10-3-apps-and-integrations-changes-in-v2-1-72|3 Apps
  and Integrations changes in v2.1.72]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-03-10-rust-v0-113-0-github-294999501-e594ccb6|codex-cli-2026-03-10-rust-v0-113-0-github-294999501-e594ccb6]]'
source_type: github_releases
theme: apps-integrations
title: 11 Apps and Integrations changes in rust-v0.113.0
type: change
---

<!-- chronolog:begin region="header" -->
# 11 Apps and Integrations changes in rust-v0.113.0

**Codex CLI** · 2026-03-10 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.113.0) · from [[Releases/Codex CLI/codex-cli-2026-03-10-rust-v0-113-0-github-294999501-e594ccb6|0.113.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Expanded plugin workflows with curated marketplace discovery, richer `plugin/list` metadata, install-time auth checks, and a `plugin/uninstall` endpoint. (#13712, #13540, #13685, #14111)

> #13540 support plugin/list. @xl-openai

> #13685 check app auth in plugin/install @sayan-oai

> #13621 [elicitations] Switch to use MCP style elicitation payload for mcp tool approvals. @mzeng-openai

> #13711 feat: structured plugin parsing @sayan-oai

> #13712 feat: Add curated plugin marketplace + Metadata Cleanup. @xl-openai

> #13921 chore: use @plugin instead of $plugin for plaintext mentions @sayan-oai

> #13807 [elicitations] Support always allow option for mcp tool calls. @mzeng-openai

> #14050 fix(plugin): Also load curated plugins for TUI. @xl-openai

> #14101 Stabilize shell approval MCP test @aibrahim-oai

> #14111 chore: plugin/uninstall endpoint @sayan-oai

Source: https://github.com/openai/codex/releases/tag/rust-v0.113.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-03-10-10-safety-and-privacy-changes-in-rust-v0-113-0|10 Safety and Privacy changes in rust-v0.113.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-03-10-2-automation-and-scheduling-changes-in-rust-v0-113-0|2 Automation and Scheduling changes in rust-v0.113.0]] · Automation and Scheduling
- [[Changes/Codex CLI/2026-03-10-13734-feat-prune-old-memories-in-db-jif-oai|♯13734 feat: prune old memories in DB @jif-oai]] · Memory and Personalization
- [[Changes/Codex CLI/2026-03-10-4-interface-experience-changes-in-rust-v0-113-0|4 Interface Experience changes in rust-v0.113.0]] · Interface Experience
- [[Changes/Codex CLI/2026-03-10-8-developer-workflow-changes-in-rust-v0-113-0|8 Developer Workflow changes in rust-v0.113.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-03-10-14117-feat-otel-centralize-otel-metric-names-and-shared-tag-builders-owenlin0|♯14117 feat(otel): Centralize OTEL metric names and shared tag builders @owenlin0]] · Collaboration
- [[Changes/Codex CLI/2026-03-10-image-generation-now-saves-output-files-into-the-current-working-directory-13607|Image generation now saves output files into the current working directory]] · Image Generation
- [[Changes/Codex CLI/2026-03-10-14123-pass-on-save-info-to-model-ui-tweaks-won-openai|♯14123 pass on save info to model + ui tweaks @won-openai]] · Model Support
- [[Changes/Codex CLI/2026-03-10-2-search-and-browsing-changes-in-rust-v0-113-0|2 Search and Browsing changes in rust-v0.113.0]] · Search and Browsing
- [[Changes/Codex CLI/2026-03-10-2-account-and-access-changes-in-rust-v0-113-0|2 Account and Access changes in rust-v0.113.0]] · Account and Access
- [[Changes/Codex CLI/2026-03-10-4-context-window-changes-in-rust-v0-113-0|4 Context Window changes in rust-v0.113.0]] · Context Window
- [[Changes/Codex CLI/2026-03-10-70-other-changes-in-rust-v0-113-0|70 other changes in rust-v0.113.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-03-10 · Claude Code · [[Changes/Claude Code/2026-03-10-3-apps-and-integrations-changes-in-v2-1-72|3 Apps and Integrations changes in v2.1.72]]
- Later: 2026-03-10 · Microsoft 365 Copilot · [[Changes/Microsoft 365 Copilot/2026-03-10-connect-copilot-with-shortcut-to-manage-agile-development-workflows-web-microsof|Connect Copilot with Shortcut to manage agile development workflows…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-03-10-6425d7&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-03-10-11-apps-and-integrations-changes-in-rust-v0-113-0.md%0ACard%20ID%3A%20codex-cli-2026-03-10-6425d7%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.113.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->