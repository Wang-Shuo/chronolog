---
card_id: lm-studio-2024-10-22-24f1af
date: '2024-10-22'
description: 'LM Studio · 2024-10-22 · Model Support: 8 changes in LM Studio 0.3.5
  — Support for 3-bit and 6-bit quantization for MLX models'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 652
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 10f4ed1a9e5ac24ad342eb692325f1671b8b7167e688ca0c23239b207bb8a2b7
product: lm-studio
product_name: LM Studio
record:
  card_id: lm-studio-2024-10-22-24f1af
  comparison: ''
  date: '2024-10-22'
  description: 'LM Studio — LM Studio 0.3.5: 8 Model Support changes'
  evidence:
  - quote: Support for 3-bit and 6-bit quantization for MLX models
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Smoother model loader bar resizing on server page
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Passing an empty or null tool_calls array in assistant messages in the
      API request is treated as the model making no cool calls
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Use any LLM that supports Tool Use and Function Calling through the OpenAI-like
      API
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Qwen, Mistral, and Llama 3.1/3.2 models work well for tool use
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Candidate fix for huggingface model search, download never reachable from
      within the app ("fetch failed")
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Improvement to Model Search
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  - quote: Just-In-Time model loading for OpenAI endpoints
    source_release: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: lm-studio
  product_name: LM Studio
  slug: 8-model-support-changes-in-lm-studio-0-3-5
  source_release: lm-studio-2024-10-22-0-3-5-cd2c3784
  source_type: lmstudio_changelog
  theme: model-support
  title: 8 Model Support changes in LM Studio 0.3.5
  type: change
related_changes:
- '[[Changes/Dify/2024-10-21-9-model-support-changes-in-0-10-0|9 Model Support changes
  in 0.10.0]]'
- '[[Changes/Ollama/2024-10-21-2-model-support-changes-in-v0-4-0|2 Model Support changes
  in v0.4.0]]'
- '[[Changes/Aider/2024-10-22-5-model-support-changes-in-v0-60-0|5 Model Support changes
  in v0.60.0]]'
source_release: '[[Releases/LM Studio/lm-studio-2024-10-22-0-3-5-cd2c3784|lm-studio-2024-10-22-0-3-5-cd2c3784]]'
source_type: lmstudio_changelog
theme: model-support
title: 8 Model Support changes in LM Studio 0.3.5
type: change
---

<!-- chronolog:begin region="header" -->
# 8 Model Support changes in LM Studio 0.3.5

**LM Studio** · 2024-10-22 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5) · from [[Releases/LM Studio/lm-studio-2024-10-22-0-3-5-cd2c3784|LM Studio 0.3.5]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Support for 3-bit and 6-bit quantization for MLX models

> Smoother model loader bar resizing on server page

> Passing an empty or null tool_calls array in assistant messages in the API request is treated as the model making no cool calls

> Use any LLM that supports Tool Use and Function Calling through the OpenAI-like API

> Qwen, Mistral, and Llama 3.1/3.2 models work well for tool use

> Candidate fix for huggingface model search, download never reachable from within the app ("fetch failed")

> Improvement to Model Search

> Just-In-Time model loading for OpenAI endpoints

Source: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.3.5
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/LM Studio/2024-10-22-2-reliability-and-performance-changes-in-lm-studio-0-3-5|2 Reliability and Performance changes in LM Studio 0.3.5]] · Reliability and Performance
- [[Changes/LM Studio/2024-10-22-2-developer-workflow-changes-in-lm-studio-0-3-5|2 Developer Workflow changes in LM Studio 0.3.5]] · Developer Workflow
- [[Changes/LM Studio/2024-10-22-improved-performance-for-long-context-generation|Improved performance for long context generation]] · Context Window
- [[Changes/LM Studio/2024-10-22-3-interface-experience-changes-in-lm-studio-0-3-5|3 Interface Experience changes in LM Studio 0.3.5]] · Interface Experience
- [[Changes/LM Studio/2024-10-22-mac-mlx-vision-bump-mlx-vlm-version-to-0-0-15-support-qwen2vl|MacMLX Vision Bump mlx-vlm version to 0.0.15, support Qwen2VL]] · Multimodal Input
- [[Changes/LM Studio/2024-10-22-2-accessibility-and-localization-changes-in-lm-studio-0-3-5|2 Accessibility and Localization changes in LM Studio 0.3.5]] · Accessibility and Localization
- [[Changes/LM Studio/2024-10-22-22-other-changes-in-lm-studio-0-3-5|22 other changes in LM Studio 0.3.5]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2024-10-22 · Aider · [[Changes/Aider/2024-10-22-5-model-support-changes-in-v0-60-0|5 Model Support changes in v0.60.0]]
- Later: 2024-10-23 · Dify · [[Changes/Dify/2024-10-23-6-model-support-changes-in-0-10-1|6 Model Support changes in 0.10.1]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20lm-studio-2024-10-22-24f1af&body=Card%3A%20Changes%2FLM%20Studio%2F2024-10-22-8-model-support-changes-in-lm-studio-0-3-5.md%0ACard%20ID%3A%20lm-studio-2024-10-22-24f1af%0ASource%3A%20https%3A%2F%2Flmstudio.ai%2Fchangelog%2Flmstudio%2Flmstudio-v0.3.5%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->