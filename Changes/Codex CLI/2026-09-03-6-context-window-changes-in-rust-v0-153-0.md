---
card_id: codex-cli-2026-09-03-938d1b
date: '2026-09-03'
description: 'Codex CLI · 2026-09-03 · Context Window: 6 changes in 0.153.0 — Adds
  the disabled-by-default `features.context_management.experimental_mode` configuration…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click
    to select a range]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2542
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: context-window
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 1488ca7c06827d6de12d440a4fb6b954c82aea4c2666529d7ca95fbd0cecf583
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-09-03-938d1b
  comparison: ''
  date: '2026-09-03'
  description: 'Codex CLI — 0.153.0: 6 Context Window changes'
  evidence:
  - quote: Adds the disabled-by-default `features.context_management.experimental_mode`
      configuration. When enabled for eligible ChatGPT Plus, Pro, or Pro Lite sessions
      using the Codex backend, it activates token-budget context, history notes, and
      the `new_context` tool. API-key sessions, custom providers, and temporary structured
      threads remain excluded. ([#42385](https://github.com/openai/codex/pull/42385))
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  - quote: '[#41879](https://github.com/openai/codex/pull/41879) Preserve Guardian
      review evidence across compaction'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  - quote: '[#41901](https://github.com/openai/codex/pull/41901) Load bounded context
      after empty wake turns'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  - quote: '[#42076](https://github.com/openai/codex/pull/42076) Unify Guardian context
      section collection'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  - quote: '[#42085](https://github.com/openai/codex/pull/42085) Centralize Guardian
      context composition'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  - quote: '[#42385](https://github.com/openai/codex/pull/42385) Add experimental
      context management activation'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.153.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 6-context-window-changes-in-rust-v0-153-0
  source_release: codex-cli-2026-09-03-rust-v0-153-0-github-381669913-72d3437f
  source_type: github_releases
  theme: context-window
  title: 6 Context Window changes in rust-v0.153.0
  type: change
related_changes:
- '[[Changes/Google Antigravity/2026-09-02-you-can-now-highlight-portions-of-antigravity-responses-to-quote-as-context-for|Highlight
  portions of Antigravity responses to quote as context for follow-up prompts]]'
- '[[Changes/Ollama/2026-09-02-report-cached-prompt-tokens|Report cached prompt tokens]]'
- '[[Changes/Claude Code/2026-09-03-3-context-window-changes-in-v2-1-260|3 Context
  Window changes in v2.1.260]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-09-03-rust-v0-153-0-github-381669913-72d3437f|codex-cli-2026-09-03-rust-v0-153-0-github-381669913-72d3437f]]'
source_type: github_releases
theme: context-window
title: 6 Context Window changes in rust-v0.153.0
type: change
---

<!-- chronolog:begin region="header" -->
# 6 Context Window changes in rust-v0.153.0

**Codex CLI** · 2026-09-03 · [[Themes/context-window|Context Window]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.153.0) · from [[Releases/Codex CLI/codex-cli-2026-09-03-rust-v0-153-0-github-381669913-72d3437f|0.153.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Adds the disabled-by-default `features.context_management.experimental_mode` configuration. When enabled for eligible ChatGPT Plus, Pro, or Pro Lite sessions using the Codex backend, it activates token-budget context, history notes, and the `new_context` tool. API-key sessions, custom providers, and temporary structured threads remain excluded. ([#42385](https://github.com/openai/codex/pull/42385))

> [#41879](https://github.com/openai/codex/pull/41879) Preserve Guardian review evidence across compaction

> [#41901](https://github.com/openai/codex/pull/41901) Load bounded context after empty wake turns

> [#42076](https://github.com/openai/codex/pull/42076) Unify Guardian context section collection

> [#42085](https://github.com/openai/codex/pull/42085) Centralize Guardian context composition

> [#42385](https://github.com/openai/codex/pull/42385) Add experimental context management activation

Source: https://github.com/openai/codex/releases/tag/rust-v0.153.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-09-03-42140-https-github-com-openai-codex-pull-42140-add-redo-support-to-vim-composer|♯42140((source link) Add redo support to Vim…]] · Projects and Workspaces
- [[Changes/Codex CLI/2026-09-03-3-interface-experience-changes-in-rust-v0-153-0|3 Interface Experience changes in rust-v0.153.0]] · Interface Experience
- [[Changes/Codex CLI/2026-09-03-2-model-support-changes-in-rust-v0-153-0|2 Model Support changes in rust-v0.153.0]] · Model Support
- [[Changes/Codex CLI/2026-09-03-5-voice-and-audio-changes-in-rust-v0-153-0|5 Voice and Audio changes in rust-v0.153.0]] · Voice and Audio
- [[Changes/Codex CLI/2026-09-03-42128-https-github-com-openai-codex-pull-42128-prepare-mcp-connections-for-coord|♯42128((source link) Prepare MCP connections…]] · Account and Access
- [[Changes/Codex CLI/2026-09-03-5-developer-workflow-changes-in-rust-v0-153-0|5 Developer Workflow changes in rust-v0.153.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-09-03-6-safety-and-privacy-changes-in-rust-v0-153-0|6 Safety and Privacy changes in rust-v0.153.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-09-03-41944-https-github-com-openai-codex-pull-41944-emit-turn-cost-telemetry-for-chat|♯41944((source link) Emit turn cost telemetry…]] · Pricing Model
- [[Changes/Codex CLI/2026-09-03-6-collaboration-changes-in-rust-v0-153-0|6 Collaboration changes in rust-v0.153.0]] · Collaboration
- [[Changes/Codex CLI/2026-09-03-4-agent-mode-changes-in-rust-v0-153-0|4 Agent Mode changes in rust-v0.153.0]] · Agent Mode
- [[Changes/Codex CLI/2026-09-03-42068-https-github-com-openai-codex-pull-42068-detect-standalone-installs-from-t|♯42068((source link) Detect standalone installs…]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-09-03-18-apps-and-integrations-changes-in-rust-v0-153-0|18 Apps and Integrations changes in rust-v0.153.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-09-03-50-other-changes-in-rust-v0-153-0|50 other changes in rust-v0.153.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Context Window

- Earlier: 2026-09-03 · Claude Code · [[Changes/Claude Code/2026-09-03-3-context-window-changes-in-v2-1-260|3 Context Window changes in v2.1.260]]
- Later: 2026-09-03 · OpenClaw · [[Changes/OpenClaw/2026-09-03-11-context-window-changes-in-v2026-9-1|11 Context Window changes in v2026.9.1]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click to select a range]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-09-03-938d1b&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-09-03-6-context-window-changes-in-rust-v0-153-0.md%0ACard%20ID%3A%20codex-cli-2026-09-03-938d1b%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.153.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->