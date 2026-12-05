---
card_id: dify-2026-04-29-8904c4
date: '2026-04-29'
description: 'Dify · 2026-04-29 · Collaboration: 13 changes in v1.14.0 — Collaboration
  allows workspace members to edit the same workflow together, with synced graph…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-01-11-create-a-team-here-https-web-descript-com-drive-new-teams|Create
    a team here: (source link)]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2665
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: collaboration
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 395aefc03f85651a76b00dec97606c04012c4d507dc25a2555bd549c9070fb0b
product: dify
product_name: Dify
record:
  card_id: dify-2026-04-29-8904c4
  comparison: ''
  date: '2026-04-29'
  description: 'Dify — v1.14.0: 13 Collaboration changes'
  evidence:
  - quote: Collaboration allows workspace members to edit the same workflow together,
      with synced graph updates, online presence, and shared visibility into who is
      working where.
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'On self-hosted deployments, collaboration is turned off by default. Enable
      it by setting:'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: For more details, see [Full Documentation](https://docs.dify.ai/en/use-dify/build/workflow-collaboration)
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: '**Modals** — ApiKey, provider config, and others refactored toward a shared
      **Dialog** pattern with tests.'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): Extract shared ResponseModel by @corevibe555 in https://github.com/langgenius/dify/pull/34633'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): extract shared RAG domain entities into core/rag/entity
      by @corevibe555 in https://github.com/langgenius/dify/pull/34685'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): deduplicate shared auth request payloads into auth_entities.py
      by @corevibe555 in https://github.com/langgenius/dify/pull/34694'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): migrate consumers to shared RAG domain entities from core/rag/entities/
      by @corevibe555 in https://github.com/langgenius/dify/pull/34692'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): deduplicate shared controller request schemas into controller_schemas.py
      by @corevibe555 in https://github.com/langgenius/dify/pull/34700'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'refactor(api): deduplicate DSL shared entities into dsl_entities.py by
      @aliworksx08 in https://github.com/langgenius/dify/pull/34762'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'feat: collaboration by @hjlarry in https://github.com/langgenius/dify/pull/30781'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'test: add P0 workflow run, publish, and share scenarios by @Jingyi-Dify
      in https://github.com/langgenius/dify/pull/35559'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  - quote: 'test: cover shared workflow app run by @lyzno1 in https://github.com/langgenius/dify/pull/35634'
    source_release: https://github.com/langgenius/dify/releases/tag/1.14.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: dify
  product_name: Dify
  slug: 13-collaboration-changes-in-1-14-0
  source_release: dify-2026-04-29-1-14-0-github-314986233-63073e86
  source_type: github_releases
  theme: collaboration
  title: 13 Collaboration changes in 1.14.0
  type: change
related_changes:
- '[[Changes/Raycast/2026-04-27-make-raycast-your-own-with-gorgeous-themes-opt-for-a-pre-made-one-or-design-your-4ad8a8|Make
  Raycast your own with gorgeous themes]]'
- '[[Changes/Raycast/2026-04-27-quicklinks-shared-quicklink-hotkeys-and-aliases-should-no-longer-be-reset-when-t|Quicklinks:
  Shared Quicklink hotkeys and aliases should no longer be reset…]]'
- '[[Changes/Raycast/2026-04-27-quicklinks-shared-quicklink-hotkeys-and-aliases-should-no-longer-be-reset-when-t-d2e616|Quicklinks:
  Shared Quicklink hotkeys and aliases should no longer be reset…]]'
source_release: '[[Releases/Dify/dify-2026-04-29-1-14-0-github-314986233-63073e86|dify-2026-04-29-1-14-0-github-314986233-63073e86]]'
source_type: github_releases
theme: collaboration
title: 13 Collaboration changes in 1.14.0
type: change
---

<!-- chronolog:begin region="header" -->
# 13 Collaboration changes in 1.14.0

**Dify** · 2026-04-29 · [[Themes/collaboration|Collaboration]] · Digest · [Official source](https://github.com/langgenius/dify/releases/tag/1.14.0) · from [[Releases/Dify/dify-2026-04-29-1-14-0-github-314986233-63073e86|v1.14.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Collaboration allows workspace members to edit the same workflow together, with synced graph updates, online presence, and shared visibility into who is working where.

> On self-hosted deployments, collaboration is turned off by default. Enable it by setting:

> For more details, see [Full Documentation](https://docs.dify.ai/en/use-dify/build/workflow-collaboration)

> **Modals** — ApiKey, provider config, and others refactored toward a shared **Dialog** pattern with tests.

> refactor(api): Extract shared ResponseModel by @corevibe555 in https://github.com/langgenius/dify/pull/34633

> refactor(api): extract shared RAG domain entities into core/rag/entity by @corevibe555 in https://github.com/langgenius/dify/pull/34685

> refactor(api): deduplicate shared auth request payloads into auth_entities.py by @corevibe555 in https://github.com/langgenius/dify/pull/34694

> refactor(api): migrate consumers to shared RAG domain entities from core/rag/entities/ by @corevibe555 in https://github.com/langgenius/dify/pull/34692

> refactor(api): deduplicate shared controller request schemas into controller_schemas.py by @corevibe555 in https://github.com/langgenius/dify/pull/34700

> refactor(api): deduplicate DSL shared entities into dsl_entities.py by @aliworksx08 in https://github.com/langgenius/dify/pull/34762

> feat: collaboration by @hjlarry in https://github.com/langgenius/dify/pull/30781

> test: add P0 workflow run, publish, and share scenarios by @Jingyi-Dify in https://github.com/langgenius/dify/pull/35559

> test: cover shared workflow app run by @lyzno1 in https://github.com/langgenius/dify/pull/35634

Source: https://github.com/langgenius/dify/releases/tag/1.14.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Dify/2026-04-29-13-files-and-data-changes-in-1-14-0|13 Files and Data changes in 1.14.0]] · Files and Data
- [[Changes/Dify/2026-04-29-2-developer-workflow-changes-in-1-14-0|2 Developer Workflow changes in 1.14.0]] · Developer Workflow
- [[Changes/Dify/2026-04-29-10-interface-experience-changes-in-1-14-0|10 Interface Experience changes in 1.14.0]] · Interface Experience
- [[Changes/Dify/2026-04-29-2-accessibility-and-localization-changes-in-1-14-0|2 Accessibility and Localization changes in 1.14.0]] · Accessibility and Localization
- [[Changes/Dify/2026-04-29-6-editor-experience-changes-in-1-14-0|6 Editor Experience changes in 1.14.0]] · Editor Experience
- [[Changes/Dify/2026-04-29-7-pricing-model-changes-in-1-14-0|7 Pricing Model changes in 1.14.0]] · Pricing Model
- [[Changes/Dify/2026-04-29-48-apps-and-integrations-changes-in-1-14-0|48 Apps and Integrations changes in 1.14.0]] · Apps and Integrations
- [[Changes/Dify/2026-04-29-7-safety-and-privacy-changes-in-1-14-0|7 Safety and Privacy changes in 1.14.0]] · Safety and Privacy
- [[Changes/Dify/2026-04-29-8-account-and-access-changes-in-1-14-0|8 Account and Access changes in 1.14.0]] · Account and Access
- [[Changes/Dify/2026-04-29-2-agent-mode-changes-in-1-14-0|2 Agent Mode changes in 1.14.0]] · Agent Mode
- [[Changes/Dify/2026-04-29-3-automation-and-scheduling-changes-in-1-14-0|3 Automation and Scheduling changes in 1.14.0]] · Automation and Scheduling
- [[Changes/Dify/2026-04-29-2-enterprise-and-administration-changes-in-1-14-0|2 Enterprise and Administration changes in 1.14.0]] · Enterprise and Administration
- [[Changes/Dify/2026-04-29-3-context-window-changes-in-1-14-0|3 Context Window changes in 1.14.0]] · Context Window
- [[Changes/Dify/2026-04-29-3-reliability-and-performance-changes-in-1-14-0|3 Reliability and Performance changes in 1.14.0]] · Reliability and Performance
- [[Changes/Dify/2026-04-29-27-model-support-changes-in-1-14-0|27 other changes in 1.14.0]] · Other changes
- [[Changes/Dify/2026-04-29-520-other-changes-in-1-14-0|520 other changes in 1.14.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Collaboration

- Earlier: 2026-04-27 · Raycast · [[Changes/Raycast/2026-04-27-quicklinks-shared-quicklink-hotkeys-and-aliases-should-no-longer-be-reset-when-t-d2e616|Quicklinks: Shared Quicklink hotkeys and aliases should no longer be reset…]]
- Later: 2026-04-30 · Codex CLI · [[Changes/Codex CLI/2026-04-30-20149-reduce-the-surface-of-collaboration-modes-pakrym-oai|♯20149 Reduce the surface of collaboration modes @pakrym-oai]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-01-11 · Descript · [[Changes/Descript/2019-01-11-create-a-team-here-https-web-descript-com-drive-new-teams|Create a team here: (source link)]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20dify-2026-04-29-8904c4&body=Card%3A%20Changes%2FDify%2F2026-04-29-13-collaboration-changes-in-1-14-0.md%0ACard%20ID%3A%20dify-2026-04-29-8904c4%0ASource%3A%20https%3A%2F%2Fgithub.com%2Flanggenius%2Fdify%2Freleases%2Ftag%2F1.14.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->