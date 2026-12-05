---
card_id: dify-2026-03-17-eaa671
date: '2026-03-17'
description: 'Dify · 2026-03-17 · Memory and Personalization: 4 changes in v1.13.1
  — refactor: inject memory interface into LLMNode by @laipz8200 in…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-07-20-we-re-starting-to-roll-out-custom-instructions-giving-you-more-control-over-chat-37833c|Custom
    instructions are rolling out in beta]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 971
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: memory
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 2d8b816f3257e109ae9d523ef0a8cf2aae0ac1ac10844ad8cc923a6c61d61465
product: dify
product_name: Dify
record:
  card_id: dify-2026-03-17-eaa671
  comparison: ''
  date: '2026-03-17'
  description: 'Dify — v1.13.1: 4 Memory and Personalization changes'
  evidence:
  - quote: 'refactor: inject memory interface into LLMNode by @laipz8200 in https://github.com/langgenius/dify/pull/32754'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.1
  - quote: 'refactor: inject workflow node memory via protocol by @laipz8200 in https://github.com/langgenius/dify/pull/32784'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.1
  - quote: 'refactor(workflow): move PromptMessageMemory to model_runtime.memory by
      @laipz8200 in https://github.com/langgenius/dify/pull/32796'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.1
  - quote: 'test: added test for core token buffer memory and model runtime by @mahammadasim
      in https://github.com/langgenius/dify/pull/32512'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.1
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: dify
  product_name: Dify
  slug: 4-memory-and-personalization-changes-in-1-13-1
  source_release: dify-2026-03-17-1-13-1-github-297876307-84187197
  source_type: github_releases
  theme: memory
  title: 4 Memory and Personalization changes in 1.13.1
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-03-16-14493-memories-focus-write-prompts-on-user-preferences-andi-oai|♯14493
  memories: focus write prompts on user preferences @andi-oai]]'
- '[[Changes/GitHub Copilot CLI/2026-03-16-custom-instruction-file-paths-load-correctly-when-using-copilot-custom-instructi|Custom
  instruction file paths load correctly when using COPILOT_CUSTOM_INSTRUCTIONS_DIRS]]'
- '[[Changes/ChatGPT/2026-03-17-we-re-sunsetting-the-preset-nerdy-base-style-to-simplify-options-and-improve-res|Sunsetting
  the “Nerdy” base style]]'
source_release: '[[Releases/Dify/dify-2026-03-17-1-13-1-github-297876307-84187197|dify-2026-03-17-1-13-1-github-297876307-84187197]]'
source_type: github_releases
theme: memory
title: 4 Memory and Personalization changes in 1.13.1
type: change
---

<!-- chronolog:begin region="header" -->
# 4 Memory and Personalization changes in 1.13.1

**Dify** · 2026-03-17 · [[Themes/memory|Memory and Personalization]] · Digest · [Official source](https://github.com/langgenius/dify/releases/tag/1.13.1) · from [[Releases/Dify/dify-2026-03-17-1-13-1-github-297876307-84187197|v1.13.1]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> refactor: inject memory interface into LLMNode by @laipz8200 in https://github.com/langgenius/dify/pull/32754

> refactor: inject workflow node memory via protocol by @laipz8200 in https://github.com/langgenius/dify/pull/32784

> refactor(workflow): move PromptMessageMemory to model_runtime.memory by @laipz8200 in https://github.com/langgenius/dify/pull/32796

> test: added test for core token buffer memory and model runtime by @mahammadasim in https://github.com/langgenius/dify/pull/32512

Source: https://github.com/langgenius/dify/releases/tag/1.13.1
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Dify/2026-03-17-test-add-comprehensive-unit-and-integration-tests-for-billing-components-by-codi|test: add comprehensive unit and integration tests for billing components]] · Pricing Model
- [[Changes/Dify/2026-03-17-refactor-web-split-share-text-generation-and-add-high-coverage-tests-by-codingon|refactor(web): split share text-generation and add high-coverage tests]] · Collaboration
- [[Changes/Dify/2026-03-17-16-files-and-data-changes-in-1-13-1|16 Files and Data changes in 1.13.1]] · Files and Data
- [[Changes/Dify/2026-03-17-3-safety-and-privacy-changes-in-1-13-1|3 Safety and Privacy changes in 1.13.1]] · Safety and Privacy
- [[Changes/Dify/2026-03-17-5-agent-mode-changes-in-1-13-1|5 Agent Mode changes in 1.13.1]] · Agent Mode
- [[Changes/Dify/2026-03-17-2-reliability-and-performance-changes-in-1-13-1|2 Reliability and Performance changes in 1.13.1]] · Reliability and Performance
- [[Changes/Dify/2026-03-17-ci-add-weekly-schedule-for-pip-and-uv-ecosystems-by-asukaminato0721-in-https-git|ci: Add weekly schedule for pip and uv ecosystems]] · Automation and Scheduling
- [[Changes/Dify/2026-03-17-9-context-window-changes-in-1-13-1|9 Context Window changes in 1.13.1]] · Context Window
- [[Changes/Dify/2026-03-17-18-model-support-changes-in-1-13-1|18 Model Support changes in 1.13.1]] · Model Support
- [[Changes/Dify/2026-03-17-27-apps-and-integrations-changes-in-1-13-1|27 Apps and Integrations changes in 1.13.1]] · Apps and Integrations
- [[Changes/Dify/2026-03-17-7-interface-experience-changes-in-1-13-1|7 Interface Experience changes in 1.13.1]] · Interface Experience
- [[Changes/Dify/2026-03-17-8-editor-experience-changes-in-1-13-1|8 Editor Experience changes in 1.13.1]] · Editor Experience
- [[Changes/Dify/2026-03-17-test-add-integration-tests-for-app-card-operations-list-browsing-and-create-app|test: add integration tests for app card operations, list browsing, and create app flows]] · Search and Browsing
- [[Changes/Dify/2026-03-17-8-developer-workflow-changes-in-1-13-1|8 Developer Workflow changes in 1.13.1]] · Developer Workflow
- [[Changes/Dify/2026-03-17-2-enterprise-and-administration-changes-in-1-13-1|2 Enterprise and Administration changes in 1.13.1]] · Enterprise and Administration
- [[Changes/Dify/2026-03-17-295-other-changes-in-1-13-1|295 other changes in 1.13.1]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Memory and Personalization

- Earlier: 2026-03-17 · ChatGPT · [[Changes/ChatGPT/2026-03-17-we-re-sunsetting-the-preset-nerdy-base-style-to-simplify-options-and-improve-res|Sunsetting the “Nerdy” base style]]
- Later: 2026-03-17 · Gemini CLI · [[Changes/Gemini CLI/2026-03-17-docs-document-tool-exclusion-from-memory-via-deny-policy-by-abhijit-2592-in-http|docs: document tool exclusion from memory via deny policy]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-20 · ChatGPT · [[Changes/ChatGPT/2023-07-20-we-re-starting-to-roll-out-custom-instructions-giving-you-more-control-over-chat-37833c|Custom instructions are rolling out in beta]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20dify-2026-03-17-eaa671&body=Card%3A%20Changes%2FDify%2F2026-03-17-4-memory-and-personalization-changes-in-1-13-1.md%0ACard%20ID%3A%20dify-2026-03-17-eaa671%0ASource%3A%20https%3A%2F%2Fgithub.com%2Flanggenius%2Fdify%2Freleases%2Ftag%2F1.13.1%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->