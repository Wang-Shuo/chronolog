---
card_id: dify-2026-03-27-8c9cfa
date: '2026-03-27'
description: 'Dify · 2026-03-27 · Model Support: 7 changes in v1.13.3 — **Workflow
  Configuration**: Added variable-reference support for model parameters in LLM, Question…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1173
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: edc5cb929ca133541d1b2b8d59342cbad7b0873f37e13ee99aa3ce3b459d7b58
product: dify
product_name: Dify
record:
  card_id: dify-2026-03-27-8c9cfa
  comparison: ''
  date: '2026-03-27'
  description: 'Dify — v1.13.3: 7 Model Support changes'
  evidence:
  - quote: '**Workflow Configuration**: Added variable-reference support for model
      parameters in LLM, Question Classifier, and Variable Extractor nodes by @scdeng
      in #33082.'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'refactor: use EnumText in provider models by @tmimmanuel in https://github.com/langgenius/dify/pull/33634'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'refactor(api): type default_retrieval_model with DefaultRetrievalModelDict
      in core/rag by @bittoby in https://github.com/langgenius/dify/pull/33676'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'chore(deps): bump litellm from 1.82.2 to 1.82.6 in /api in the llm group
      by @dependabot[bot] in https://github.com/langgenius/dify/pull/33870'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'chore(deps): bump the llm group across 1 directory with 2 updates by @dependabot[bot]
      in https://github.com/langgenius/dify/pull/33916'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'feat: configurable model parameters with variable reference support in
      LLM, Question Classifier and Variable Extractor nodes by @scdeng in https://github.com/langgenius/dify/pull/33082'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  - quote: 'chore: Add initial configuration for Gemini by @asukaminato0721 in https://github.com/langgenius/dify/pull/34012'
    source_release: https://github.com/langgenius/dify/releases/tag/1.13.3
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: dify
  product_name: Dify
  slug: 7-model-support-changes-in-1-13-3
  source_release: dify-2026-03-27-1-13-3-github-302258183-3ff73e84
  source_type: github_releases
  theme: model-support
  title: 7 Model Support changes in 1.13.3
  type: change
related_changes:
- '[[Changes/Suno/2026-03-26-custom-models-upload-at-least-6-tracks-from-your-catalog-to-train-a-personalized|Custom
  Models Upload at least 6 tracks from your catalog to train a personalized…]]'
- '[[Changes/Suno/2026-03-26-today-we-launched-v5-5-our-best-and-most-personal-model-yet-it-powers-three-new|Today
  we launched v5.5, our best and most personal model yet]]'
- '[[Changes/Superwhisper/2026-03-26-parakeet-english-only-model-with-real-time-support-added|Parakeet
  English only model with real-time support added]]'
source_release: '[[Releases/Dify/dify-2026-03-27-1-13-3-github-302258183-3ff73e84|dify-2026-03-27-1-13-3-github-302258183-3ff73e84]]'
source_type: github_releases
theme: model-support
title: 7 Model Support changes in 1.13.3
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Model Support changes in 1.13.3

**Dify** · 2026-03-27 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/langgenius/dify/releases/tag/1.13.3) · from [[Releases/Dify/dify-2026-03-27-1-13-3-github-302258183-3ff73e84|v1.13.3]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> **Workflow Configuration**: Added variable-reference support for model parameters in LLM, Question Classifier, and Variable Extractor nodes by @scdeng in #33082.

> refactor: use EnumText in provider models by @tmimmanuel in https://github.com/langgenius/dify/pull/33634

> refactor(api): type default_retrieval_model with DefaultRetrievalModelDict in core/rag by @bittoby in https://github.com/langgenius/dify/pull/33676

> chore(deps): bump litellm from 1.82.2 to 1.82.6 in /api in the llm group by @dependabot[bot] in https://github.com/langgenius/dify/pull/33870

> chore(deps): bump the llm group across 1 directory with 2 updates by @dependabot[bot] in https://github.com/langgenius/dify/pull/33916

> feat: configurable model parameters with variable reference support in LLM, Question Classifier and Variable Extractor nodes by @scdeng in https://github.com/langgenius/dify/pull/33082

> chore: Add initial configuration for Gemini by @asukaminato0721 in https://github.com/langgenius/dify/pull/34012

Source: https://github.com/langgenius/dify/releases/tag/1.13.3
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Dify/2026-03-27-refactor-workspace-optimize-workspaces-plan-resolution-for-saas-and-enterprise-w|refactor(workspace): optimize /workspaces plan resolution for SaaS and enterprise…]] · Enterprise and Administration
- [[Changes/Dify/2026-03-27-3-pricing-model-changes-in-1-13-3|3 Pricing Model changes in 1.13.3]] · Pricing Model
- [[Changes/Dify/2026-03-27-6-apps-and-integrations-changes-in-1-13-3|6 Apps and Integrations changes in 1.13.3]] · Apps and Integrations
- [[Changes/Dify/2026-03-27-3-interface-experience-changes-in-1-13-3|3 Interface Experience changes in 1.13.3]] · Interface Experience
- [[Changes/Dify/2026-03-27-test-workflow-reorganize-specs-into-tests-and-align-with-shared-test-infrastruct|test(workflow): reorganize specs into tests and align with shared test infrastructure]] · Collaboration
- [[Changes/Dify/2026-03-27-feat-workflow-add-selection-context-menu-helpers-and-integrate-with-context-menu|feat(workflow): add selection context menu helpers and integrate with context menu…]] · Context Window
- [[Changes/Dify/2026-03-27-2-editor-experience-changes-in-1-13-3|2 Editor Experience changes in 1.13.3]] · Editor Experience
- [[Changes/Dify/2026-03-27-4-files-and-data-changes-in-1-13-3|4 Files and Data changes in 1.13.3]] · Files and Data
- [[Changes/Dify/2026-03-27-4-agent-mode-changes-in-1-13-3|4 Agent Mode changes in 1.13.3]] · Agent Mode
- [[Changes/Dify/2026-03-27-6-safety-and-privacy-changes-in-1-13-3|6 Safety and Privacy changes in 1.13.3]] · Safety and Privacy
- [[Changes/Dify/2026-03-27-2-account-and-access-changes-in-1-13-3|2 Account and Access changes in 1.13.3]] · Account and Access
- [[Changes/Dify/2026-03-27-2-reliability-and-performance-changes-in-1-13-3|2 Reliability and Performance changes in 1.13.3]] · Reliability and Performance
- [[Changes/Dify/2026-03-27-152-other-changes-in-1-13-3|152 other changes in 1.13.3]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-03-26 · Superwhisper · [[Changes/Superwhisper/2026-03-26-parakeet-english-only-model-with-real-time-support-added|Parakeet English only model with real-time support added]]
- Later: 2026-03-27 · Ollama · [[Changes/Ollama/2026-03-27-ollama-s-app-will-now-no-longer-incorrectly-show-model-is-out-of-date|Ollama's app will now no longer incorrectly show "model is out of date"]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20dify-2026-03-27-8c9cfa&body=Card%3A%20Changes%2FDify%2F2026-03-27-7-model-support-changes-in-1-13-3.md%0ACard%20ID%3A%20dify-2026-03-27-8c9cfa%0ASource%3A%20https%3A%2F%2Fgithub.com%2Flanggenius%2Fdify%2Freleases%2Ftag%2F1.13.3%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->