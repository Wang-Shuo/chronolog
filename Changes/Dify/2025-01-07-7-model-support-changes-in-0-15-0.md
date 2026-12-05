---
card_id: dify-2025-01-07-cb80e2
date: '2025-01-07'
description: 'Dify · 2025-01-07 · Model Support: 7 changes in v0.15.0 — We allow users
  to improve retrieval efficiency by child chunks independently without changing parent…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 729
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 5b7b787801281c3e3ad8c80700c38da9e204938fc6e86dcc860da6674f0ba118
product: dify
product_name: Dify
record:
  card_id: dify-2025-01-07-cb80e2
  comparison: ''
  date: '2025-01-07'
  description: 'Dify — v0.15.0: 7 Model Support changes'
  evidence:
  - quote: We allow users to improve retrieval efficiency by child chunks independently
      without changing parent chunks as LLM content.
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: '[Fix] modify sagemaker llm by @warren830 in https://github.com/langgenius/dify/pull/12274'
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: 'feat: Add response format support for openai compat models by @bakjos
      in https://github.com/langgenius/dify/pull/12240'
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: 'feat:Add support for stop parameter in hunyuan model #12313 by @xander-art
      in https://github.com/langgenius/dify/pull/12315'
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: '[Fix] revert sagemaker llm to support model hub by @warren830 in https://github.com/langgenius/dify/pull/12378'
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: 'mark deprecated models in siliconflow #12399 by @senseb in https://github.com/langgenius/dify/pull/12405'
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  - quote: Support TTS and Speech2Text for Model Provider GPUStack by @alexcodelf
      in https://github.com/langgenius/dify/pull/12381
    source_release: https://github.com/langgenius/dify/releases/tag/0.15.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: dify
  product_name: Dify
  slug: 7-model-support-changes-in-0-15-0
  source_release: dify-2025-01-07-0-15-0-github-193455309-4fc86c99
  source_type: github_releases
  theme: model-support
  title: 7 Model Support changes in 0.15.0
  type: change
related_changes:
- '[[Changes/DeepSeek API/2024-12-26-deepseek-chat|deepseek-chat]]'
- "[[Changes/Open WebUI/2024-12-31-ollama-parameters-respected-resolved-an-issue-where-input-parameters-for-ollama|\U0001F6E0️
  Ollama Parameters Respected]]"
- '[[Changes/LM Studio/2025-01-06-candidate-fix-for-huggingface-model-search-download-never-reachable-from-within|Candidate
  fix for huggingface model search, download never reachable from within…]]'
source_release: '[[Releases/Dify/dify-2025-01-07-0-15-0-github-193455309-4fc86c99|dify-2025-01-07-0-15-0-github-193455309-4fc86c99]]'
source_type: github_releases
theme: model-support
title: 7 Model Support changes in 0.15.0
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Model Support changes in 0.15.0

**Dify** · 2025-01-07 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/langgenius/dify/releases/tag/0.15.0) · from [[Releases/Dify/dify-2025-01-07-0-15-0-github-193455309-4fc86c99|v0.15.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> We allow users to improve retrieval efficiency by child chunks independently without changing parent chunks as LLM content.

> [Fix] modify sagemaker llm by @warren830 in https://github.com/langgenius/dify/pull/12274

> feat: Add response format support for openai compat models by @bakjos in https://github.com/langgenius/dify/pull/12240

> feat:Add support for stop parameter in hunyuan model #12313 by @xander-art in https://github.com/langgenius/dify/pull/12315

> [Fix] revert sagemaker llm to support model hub by @warren830 in https://github.com/langgenius/dify/pull/12378

> mark deprecated models in siliconflow #12399 by @senseb in https://github.com/langgenius/dify/pull/12405

> Support TTS and Speech2Text for Model Provider GPUStack by @alexcodelf in https://github.com/langgenius/dify/pull/12381

Source: https://github.com/langgenius/dify/releases/tag/0.15.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Dify/2025-01-07-2-editor-experience-changes-in-0-15-0|2 Editor Experience changes in 0.15.0]] · Editor Experience
- [[Changes/Dify/2025-01-07-3-files-and-data-changes-in-0-15-0|3 Files and Data changes in 0.15.0]] · Files and Data
- [[Changes/Dify/2025-01-07-stop-the-service-command-please-execute-in-the-docker-directory|Stop the service，Command, please execute in the docker directory]] · Developer Workflow
- [[Changes/Dify/2025-01-07-database-and-memory-optimizations-that-not-only-improve-performance-but-they-ll|Database and memory optimizations that not only improve performance but they'll…]] · Memory and Personalization
- [[Changes/Dify/2025-01-07-3-accessibility-and-localization-changes-in-0-15-0|3 Accessibility and Localization changes in 0.15.0]] · Accessibility and Localization
- [[Changes/Dify/2025-01-07-added-cheaper-and-long-context-models-for-qwen2-5-72b-instruct-and-a-variety-of|Added cheaper and long context models for Qwen2.5-72B-Instruct, and a variety…]] · Context Window
- [[Changes/Dify/2025-01-07-feat-add-filter-to-show-only-apps-created-by-the-user-by-miya-in-https-github-co|feat: Add filter to show only apps created by the user]] · Apps and Integrations
- [[Changes/Dify/2025-01-07-2-safety-and-privacy-changes-in-0-15-0|2 Safety and Privacy changes in 0.15.0]] · Safety and Privacy
- [[Changes/Dify/2025-01-07-66-other-changes-in-0-15-0|66 other changes in 0.15.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2025-01-06 · LM Studio · [[Changes/LM Studio/2025-01-06-candidate-fix-for-huggingface-model-search-download-never-reachable-from-within|Candidate fix for huggingface model search, download never reachable from within…]]
- Later: 2025-01-08 · Ollama · [[Changes/Ollama/2025-01-08-5-model-support-changes-in-v0-5-5|5 Model Support changes in v0.5.5]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20dify-2025-01-07-cb80e2&body=Card%3A%20Changes%2FDify%2F2025-01-07-7-model-support-changes-in-0-15-0.md%0ACard%20ID%3A%20dify-2025-01-07-cb80e2%0ASource%3A%20https%3A%2F%2Fgithub.com%2Flanggenius%2Fdify%2Freleases%2Ftag%2F0.15.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->