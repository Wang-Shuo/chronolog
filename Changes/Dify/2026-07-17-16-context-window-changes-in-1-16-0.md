---
card_id: dify-2026-07-17-38cc11
date: '2026-07-17'
description: 'Dify · 2026-07-17 · Context Window: 16 changes in v1.16.0 — The ⌘K →
  /create and /refine AI workflow generator has been enhanced end-to-end: the low-value…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click
    to select a range]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2494
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: context-window
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 48ec8c632fad98fd4b4d3878e87bfdadbdbdcdea1d8be0336cf1dcdf0cd7ba8d
product: dify
product_name: Dify
record:
  card_id: dify-2026-07-17-38cc11
  comparison: ''
  date: '2026-07-17'
  description: 'Dify — v1.16.0: 16 Context Window changes'
  evidence:
  - quote: 'The ⌘K → /create and /refine AI workflow generator has been enhanced end-to-end:
      the low-value "Ideal output" field was removed, static example chips replaced
      with AI-generated suggestions grounded in your workspace context, and node config
      generation is now parallelized for faster results. A configurable timeout (`WORKFLOW_GENERATION_TIMEOUT_MS`,
      default 180s) prevents long-running generations from hanging.'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: Replaced legacy app context providers with Jotai atoms across the frontend
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'chore(dify-ui): update theme tokens by @lyzno1 in https://github.com/langgenius/dify/pull/38189'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): move app context layout styles to shell by @lyzno1 in https://github.com/langgenius/dify/pull/38511'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): clarify app context bootstrap graph by @hyoban in https://github.com/langgenius/dify/pull/38516'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate dataset access context by @hyoban in https://github.com/langgenius/dify/pull/38523'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38530'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate plugins and tools app context consumers by @hyoban
      in https://github.com/langgenius/dify/pull/38533'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate account settings app context consumers by @hyoban
      in https://github.com/langgenius/dify/pull/38544'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate workflow app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38552'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate agent v2 app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38558'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): migrate shell navigation app context consumers by @hyoban
      in https://github.com/langgenius/dify/pull/38560'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): remove remaining app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38565'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): remove app context provider by @hyoban in https://github.com/langgenius/dify/pull/38568'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): sync app context effects with jotai by @hyoban in https://github.com/langgenius/dify/pull/38570'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  - quote: 'refactor(web): split app context state atoms by @hyoban in https://github.com/langgenius/dify/pull/38588'
    source_release: https://github.com/langgenius/dify/releases/tag/1.16.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: dify
  product_name: Dify
  slug: 16-context-window-changes-in-1-16-0
  source_release: dify-2026-07-17-1-16-0-github-355594285-636849e9
  source_type: github_releases
  theme: context-window
  title: 16 Context Window changes in 1.16.0
  type: change
related_changes:
- '[[Changes/Raycast/2026-07-16-file-search-improved-index-compaction-checkpoints-to-reduce-index-size-on-disk|File
  Search: Improved index compaction checkpoints to reduce index size on disk]]'
- '[[Changes/Raycast/2026-07-16-file-search-improved-index-compaction-checkpoints-to-reduce-index-size-on-disk-9d6f1f|File
  Search: Improved index compaction checkpoints to reduce index size on disk]]'
- '[[Changes/Cursor/2026-07-17-cross-channel-workflows|Cross-channel workflows]]'
source_release: '[[Releases/Dify/dify-2026-07-17-1-16-0-github-355594285-636849e9|dify-2026-07-17-1-16-0-github-355594285-636849e9]]'
source_type: github_releases
theme: context-window
title: 16 Context Window changes in 1.16.0
type: change
---

<!-- chronolog:begin region="header" -->
# 16 Context Window changes in 1.16.0

**Dify** · 2026-07-17 · [[Themes/context-window|Context Window]] · Digest · [Official source](https://github.com/langgenius/dify/releases/tag/1.16.0) · from [[Releases/Dify/dify-2026-07-17-1-16-0-github-355594285-636849e9|v1.16.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> The ⌘K → /create and /refine AI workflow generator has been enhanced end-to-end: the low-value "Ideal output" field was removed, static example chips replaced with AI-generated suggestions grounded in your workspace context, and node config generation is now parallelized for faster results. A configurable timeout (`WORKFLOW_GENERATION_TIMEOUT_MS`, default 180s) prevents long-running generations from hanging.

> Replaced legacy app context providers with Jotai atoms across the frontend

> chore(dify-ui): update theme tokens by @lyzno1 in https://github.com/langgenius/dify/pull/38189

> refactor(web): move app context layout styles to shell by @lyzno1 in https://github.com/langgenius/dify/pull/38511

> refactor(web): clarify app context bootstrap graph by @hyoban in https://github.com/langgenius/dify/pull/38516

> refactor(web): migrate dataset access context by @hyoban in https://github.com/langgenius/dify/pull/38523

> refactor(web): migrate app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38530

> refactor(web): migrate plugins and tools app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38533

> refactor(web): migrate account settings app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38544

> refactor(web): migrate workflow app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38552

> refactor(web): migrate agent v2 app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38558

> refactor(web): migrate shell navigation app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38560

> refactor(web): remove remaining app context consumers by @hyoban in https://github.com/langgenius/dify/pull/38565

> refactor(web): remove app context provider by @hyoban in https://github.com/langgenius/dify/pull/38568

> refactor(web): sync app context effects with jotai by @hyoban in https://github.com/langgenius/dify/pull/38570

> refactor(web): split app context state atoms by @hyoban in https://github.com/langgenius/dify/pull/38588

Source: https://github.com/langgenius/dify/releases/tag/1.16.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Dify/2026-07-17-20-safety-and-privacy-changes-in-1-16-0|20 Safety and Privacy changes in 1.16.0]] · Safety and Privacy
- [[Changes/Dify/2026-07-17-agent-app-enters-open-beta-and-is-now-enabled-by-default-for-all-users-it-introd|Agent App enters open beta and is now enabled by default for all users]] · Safety and Privacy
- [[Changes/Dify/2026-07-17-perf-memory-batch-load-message-files-in-tokenbuffermemory-to-remove-n-1-queries|perf(memory): batch-load message files in TokenBufferMemory to remove N+1 queries]] · Memory and Personalization
- [[Changes/Dify/2026-07-17-8-account-and-access-changes-in-1-16-0|8 Account and Access changes in 1.16.0]] · Account and Access
- [[Changes/Dify/2026-07-17-4-editor-experience-changes-in-1-16-0|4 Editor Experience changes in 1.16.0]] · Editor Experience
- [[Changes/Dify/2026-07-17-3-voice-and-audio-changes-in-1-16-0|3 Voice and Audio changes in 1.16.0]] · Voice and Audio
- [[Changes/Dify/2026-07-17-4-collaboration-changes-in-1-16-0|4 Collaboration changes in 1.16.0]] · Collaboration
- [[Changes/Dify/2026-07-17-3-developer-workflow-changes-in-1-16-0|3 Developer Workflow changes in 1.16.0]] · Developer Workflow
- [[Changes/Dify/2026-07-17-24-apps-and-integrations-changes-in-1-16-0|24 Apps and Integrations changes in 1.16.0]] · Apps and Integrations
- [[Changes/Dify/2026-07-17-2-automation-and-scheduling-changes-in-1-16-0|2 Automation and Scheduling changes in 1.16.0]] · Automation and Scheduling
- [[Changes/Dify/2026-07-17-2-interface-experience-changes-in-1-16-0|2 Interface Experience changes in 1.16.0]] · Interface Experience
- [[Changes/Dify/2026-07-17-2-files-and-data-changes-in-1-16-0|2 Files and Data changes in 1.16.0]] · Files and Data
- [[Changes/Dify/2026-07-17-12-model-support-changes-in-1-16-0|12 Model Support changes in 1.16.0]] · Model Support
- [[Changes/Dify/2026-07-17-chore-improve-workflow-generator-accessibility-and-api-contracts-by-crazywoola-i|chore: Improve workflow generator accessibility and API contracts]] · Accessibility and Localization
- [[Changes/Dify/2026-07-17-2-enterprise-and-administration-changes-in-1-16-0|2 Enterprise and Administration changes in 1.16.0]] · Enterprise and Administration
- [[Changes/Dify/2026-07-17-3-reliability-and-performance-changes-in-1-16-0|3 Reliability and Performance changes in 1.16.0]] · Reliability and Performance
- [[Changes/Dify/2026-07-17-64-agent-mode-changes-in-1-16-0|64 Agent Mode changes in 1.16.0]] · Agent Mode
- [[Changes/Dify/2026-07-17-5-pricing-model-changes-in-1-16-0|5 Pricing Model changes in 1.16.0]] · Pricing Model
- [[Changes/Dify/2026-07-17-237-other-changes-in-1-16-0|237 other changes in 1.16.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Context Window

- Earlier: 2026-07-17 · Cursor · [[Changes/Cursor/2026-07-17-cross-channel-workflows|Cross-channel workflows]]
- Later: 2026-07-20 · Claude Code · [[Changes/Claude Code/2026-07-20-context-now-shows-an-explicit-warning-when-the-conversation-exceeds-the-context|/context now shows an explicit warning when the conversation exceeds the context…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click to select a range]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20dify-2026-07-17-38cc11&body=Card%3A%20Changes%2FDify%2F2026-07-17-16-context-window-changes-in-1-16-0.md%0ACard%20ID%3A%20dify-2026-07-17-38cc11%0ASource%3A%20https%3A%2F%2Fgithub.com%2Flanggenius%2Fdify%2Freleases%2Ftag%2F1.16.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->