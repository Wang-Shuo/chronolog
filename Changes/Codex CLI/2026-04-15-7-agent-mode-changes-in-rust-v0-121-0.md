---
card_id: codex-cli-2026-04-15-c7138a
date: '2026-04-15'
description: 'Codex CLI · 2026-04-15 · Agent Mode: 7 changes in 0.121.0 — #17385 Add
  use_agent_identity feature flag @adrian-openai'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1014
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 2a3414a28832c3eb03a7d6bbbae37004a2dcde371acc4ded86d446909783da8f
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-04-15-c7138a
  comparison: ''
  date: '2026-04-15'
  description: 'Codex CLI — 0.121.0: 7 Agent Mode changes'
  evidence:
  - quote: '#17385 Add use_agent_identity feature flag @adrian-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17483 Update issue labeler agent labels @etraut-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17506 Expose instruction sources (AGENTS.md) via app server @etraut-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17247 Make forked agent spawns keep parent model config @friel-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17855 support plugins in external agent config migration @alexsong-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17884 Fix clippy warnings in external agent config migration @canvrno-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  - quote: '#17386 Register agent identities behind use_agent_identity @adrian-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.121.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 7-agent-mode-changes-in-rust-v0-121-0
  source_release: codex-cli-2026-04-15-rust-v0-121-0-github-309557036-bb698f03
  source_type: github_releases
  theme: agent-mode
  title: 7 Agent Mode changes in rust-v0.121.0
  type: change
related_changes:
- '[[Changes/Notion/2026-04-14-new-custom-agent-upgrades-efficiency-transparency-context|New
  Custom Agent upgrades: efficiency, transparency, context]]'
- '[[Changes/Notion/2026-04-14-teams-and-custom-agents-working-together|Teams and
  Custom Agents, working together]]'
- '[[Changes/Notion/2026-04-14-ai-autofill-in-databases-powered-by-custom-agents|AI
  Autofill in databases, powered by Custom Agents]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-04-15-rust-v0-121-0-github-309557036-bb698f03|codex-cli-2026-04-15-rust-v0-121-0-github-309557036-bb698f03]]'
source_type: github_releases
theme: agent-mode
title: 7 Agent Mode changes in rust-v0.121.0
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Agent Mode changes in rust-v0.121.0

**Codex CLI** · 2026-04-15 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.121.0) · from [[Releases/Codex CLI/codex-cli-2026-04-15-rust-v0-121-0-github-309557036-bb698f03|0.121.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> #17385 Add use_agent_identity feature flag @adrian-openai

> #17483 Update issue labeler agent labels @etraut-openai

> #17506 Expose instruction sources (AGENTS.md) via app server @etraut-openai

> #17247 Make forked agent spawns keep parent model config @friel-openai

> #17855 support plugins in external agent config migration @alexsong-oai

> #17884 Fix clippy warnings in external agent config migration @canvrno-oai

> #17386 Register agent identities behind use_agent_identity @adrian-openai

Source: https://github.com/openai/codex/releases/tag/rust-v0.121.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-04-15-3-model-support-changes-in-rust-v0-121-0|3 Model Support changes in rust-v0.121.0]] · Model Support
- [[Changes/Codex CLI/2026-04-15-17684-adjust-default-tool-search-result-caps-malone-oai|♯17684 Adjust default tool search result caps @malone-oai]] · Search and Browsing
- [[Changes/Codex CLI/2026-04-15-9-memory-and-personalization-changes-in-rust-v0-121-0|9 Memory and Personalization changes in rust-v0.121.0]] · Memory and Personalization
- [[Changes/Codex CLI/2026-04-15-9-apps-and-integrations-changes-in-rust-v0-121-0|9 Apps and Integrations changes in rust-v0.121.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-04-15-4-context-window-changes-in-rust-v0-121-0|4 Context Window changes in rust-v0.121.0]] · Context Window
- [[Changes/Codex CLI/2026-04-15-4-developer-workflow-changes-in-rust-v0-121-0|4 Developer Workflow changes in rust-v0.121.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-04-15-17640-fix-stability-exec-server-jif-oai|♯17640 fix: stability exec server @jif-oai]] · Reliability and Performance
- [[Changes/Codex CLI/2026-04-15-added-realtime-and-app-server-apis-for-output-modality-transcript-completion-eve|Added realtime and app-server APIs for output modality, transcript completion…]] · Editor Experience
- [[Changes/Codex CLI/2026-04-15-17414-fix-thread-list-cwd-filtering-for-windows-verbatim-paths-etraut-openai|♯17414 Fix thread/list cwd filtering for Windows verbatim paths @etraut-openai]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-04-15-10-safety-and-privacy-changes-in-rust-v0-121-0|10 Safety and Privacy changes in rust-v0.121.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-04-15-17717-codex-refactor-marketplace-add-into-shared-core-flow-xli-oai|♯17717 codex Refactor marketplace add into shared core flow @xli-oai]] · Collaboration
- [[Changes/Codex CLI/2026-04-15-99-other-changes-in-rust-v0-121-0|99 other changes in rust-v0.121.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-04-14 · Notion · [[Changes/Notion/2026-04-14-ai-autofill-in-databases-powered-by-custom-agents|AI Autofill in databases, powered by Custom Agents]]
- Later: 2026-04-15 · Notion · [[Changes/Notion/2026-04-15-notion-agent-now-shows-your-calendar-to-help-you-find-available-time-with-teamma|Schedule meetings with Notion Agent]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-04-15-c7138a&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-04-15-7-agent-mode-changes-in-rust-v0-121-0.md%0ACard%20ID%3A%20codex-cli-2026-04-15-c7138a%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.121.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->