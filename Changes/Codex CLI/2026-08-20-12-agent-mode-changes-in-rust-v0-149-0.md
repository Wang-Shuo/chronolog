---
card_id: codex-cli-2026-08-20-d01d8d
date: '2026-08-20'
description: 'Codex CLI · 2026-08-20 · Agent Mode: 12 changes in 0.149.0 — Added an
  interactive `codex agents` dashboard for searching, starting, opening, renaming,
  and…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1141
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 2538ab4d28a29d1cd4da54a20d01a1a710570d1699af9d0a7c123c60a6c6ec99
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-08-20-d01d8d
  comparison: ''
  date: '2026-08-20'
  description: 'Codex CLI — 0.149.0: 12 Agent Mode changes'
  evidence:
  - quote: 'Added an interactive `codex agents` dashboard for searching, starting,
      opening, renaming, and stopping tasks, with configurable shortcuts. (#39094,
      #39112, #39114, #39142)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39049 Avoid rendering sub-agent activity twice in the TUI @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39094 Add an agents overview dashboard to the TUI @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39112 Make the agents overview an interactive task dashboard @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39114 Add a dedicated `codex agents` dashboard command @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39142 Add configurable shortcuts for the agents dashboard @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39221 Skip redirected external-agent migration destinations @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39281 Move shell snapshot scripts into `codex-shell-command` @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39299 Restrict agent roles to bounded configuration overrides @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39312 Add async delivery metadata to agent messages @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39480 Move shell snapshot tests into shell-command @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  - quote: '#39653 Enforce filesystem permissions when loading AGENTS.md @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.149.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 12-agent-mode-changes-in-rust-v0-149-0
  source_release: codex-cli-2026-08-20-rust-v0-149-0-github-374028976-829da944
  source_type: github_releases
  theme: agent-mode
  title: 12 Agent Mode changes in rust-v0.149.0
  type: change
related_changes:
- '[[Changes/Cursor/2026-08-19-steering-improvements|Steering improvements]]'
- '[[Changes/Cursor/2026-08-19-subagents-on-their-own-machines|Subagents on their
  own machines]]'
- '[[Changes/Cursor/2026-08-19-goal|/goal]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-08-20-rust-v0-149-0-github-374028976-829da944|codex-cli-2026-08-20-rust-v0-149-0-github-374028976-829da944]]'
source_type: github_releases
theme: agent-mode
title: 12 Agent Mode changes in rust-v0.149.0
type: change
---

<!-- chronolog:begin region="header" -->
# 12 Agent Mode changes in rust-v0.149.0

**Codex CLI** · 2026-08-20 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.149.0) · from [[Releases/Codex CLI/codex-cli-2026-08-20-rust-v0-149-0-github-374028976-829da944|0.149.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added an interactive `codex agents` dashboard for searching, starting, opening, renaming, and stopping tasks, with configurable shortcuts. (#39094, #39112, #39114, #39142)

> #39049 Avoid rendering sub-agent activity twice in the TUI @copyberry

> #39094 Add an agents overview dashboard to the TUI @copyberry

> #39112 Make the agents overview an interactive task dashboard @copyberry

> #39114 Add a dedicated `codex agents` dashboard command @copyberry

> #39142 Add configurable shortcuts for the agents dashboard @copyberry

> #39221 Skip redirected external-agent migration destinations @copyberry

> #39281 Move shell snapshot scripts into `codex-shell-command` @copyberry

> #39299 Restrict agent roles to bounded configuration overrides @copyberry

> #39312 Add async delivery metadata to agent messages @copyberry

> #39480 Move shell snapshot tests into shell-command @copyberry

> #39653 Enforce filesystem permissions when loading AGENTS.md @copyberry

Source: https://github.com/openai/codex/releases/tag/rust-v0.149.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-08-20-2-reliability-and-performance-changes-in-rust-v0-149-0|2 Reliability and Performance changes in rust-v0.149.0]] · Reliability and Performance
- [[Changes/Codex CLI/2026-08-20-6-model-support-changes-in-rust-v0-149-0|6 Model Support changes in rust-v0.149.0]] · Model Support
- [[Changes/Codex CLI/2026-08-20-18-developer-workflow-changes-in-rust-v0-149-0|18 Developer Workflow changes in rust-v0.149.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-08-20-2-memory-and-personalization-changes-in-rust-v0-149-0|2 Memory and Personalization changes in rust-v0.149.0]] · Memory and Personalization
- [[Changes/Codex CLI/2026-08-20-39045-add-managed-gates-for-in-app-chat-and-dictation-copyberry|♯39045 Add managed gates for in-app chat and dictation @copyberry]] · Voice and Audio
- [[Changes/Codex CLI/2026-08-20-18-safety-and-privacy-changes-in-rust-v0-149-0|18 Safety and Privacy changes in rust-v0.149.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-08-20-9-context-window-changes-in-rust-v0-149-0|9 Context Window changes in rust-v0.149.0]] · Context Window
- [[Changes/Codex CLI/2026-08-20-2-collaboration-changes-in-rust-v0-149-0|2 Collaboration changes in rust-v0.149.0]] · Collaboration
- [[Changes/Codex CLI/2026-08-20-5-editor-experience-changes-in-rust-v0-149-0|5 Editor Experience changes in rust-v0.149.0]] · Editor Experience
- [[Changes/Codex CLI/2026-08-20-7-mobile-and-desktop-changes-in-rust-v0-149-0|7 Mobile and Desktop changes in rust-v0.149.0]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-08-20-3-interface-experience-changes-in-rust-v0-149-0|3 Interface Experience changes in rust-v0.149.0]] · Interface Experience
- [[Changes/Codex CLI/2026-08-20-33-apps-and-integrations-changes-in-rust-v0-149-0|33 Apps and Integrations changes in rust-v0.149.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-08-20-8-account-and-access-changes-in-rust-v0-149-0|8 Account and Access changes in rust-v0.149.0]] · Account and Access
- [[Changes/Codex CLI/2026-08-20-39072-persist-generated-images-through-turn-executors-copyberry|♯39072 Persist generated images through turn executors @copyberry]] · Image Generation
- [[Changes/Codex CLI/2026-08-20-39283-document-secure-devcontainer-dns-exfiltration-risk-copyberry|♯39283 Document secure devcontainer DNS exfiltration risk @copyberry]] · Files and Data
- [[Changes/Codex CLI/2026-08-20-39006-emit-api-key-turn-cost-telemetry-from-app-server-copyberry|♯39006 Emit API-key turn cost telemetry from app-server @copyberry]] · Pricing Model
- [[Changes/Codex CLI/2026-08-20-125-other-changes-in-rust-v0-149-0|125 other changes in rust-v0.149.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-08-19 · Cursor · [[Changes/Cursor/2026-08-19-goal|/goal]]
- Later: 2026-08-20 · Google Antigravity · [[Changes/Google Antigravity/2026-08-20-3-agent-mode-changes-in-hub-v2-9-1-remote-control-faster|3 Agent Mode changes in HUB v2.9.1 — Remote Control, faster…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-08-20-d01d8d&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-08-20-12-agent-mode-changes-in-rust-v0-149-0.md%0ACard%20ID%3A%20codex-cli-2026-08-20-d01d8d%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.149.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->