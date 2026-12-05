---
card_id: deepseek-api-2024-09-05-4a7ffc
date: '2024-09-05'
description: 'DeepSeek API · 2024-09-05 · Model Support: The DeepSeek V2 Chat and
  DeepSeek Coder V2 models have been merged and upgraded into the new model, DeepSeek
  V2.5.'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 605
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: launch
machine_hash: dd9a243da0be8ee10a5eb9f7317447eea3767c0e6b082dc788eff383474b0c02
product: deepseek-api
product_name: DeepSeek API
record:
  ai_generated: true
  card_id: deepseek-api-2024-09-05-4a7ffc
  comparison: ''
  confidence: low
  date: '2024-09-05'
  description: 'DeepSeek API — DeepSeek API updates — 2024-09-05: The DeepSeek V2
    Chat and DeepSeek Coder V2 models have been merged and upgraded into the new model,
    DeepSeek V2.5.'
  evidence:
  - quote: The DeepSeek V2 Chat and DeepSeek Coder V2 models have been merged and
      upgraded into the new model, DeepSeek V2.5.
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: For backward compatibility, API users can access the new model through
      either deepseek-coder or deepseek-chat .
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: The new model significantly surpasses the previous versions in both general
      capabilities and code abilities.
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: 'The new model better aligns with human preferences and has been optimized
      in various areas such as writing tasks and instruction following:'
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: ArenaHard win rate improved from 68.3% to 76.3%
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: AlpacaEval 2.0 LC win rate increased from 46.61% to 50.52%
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: MT-Bench score rose from 8.84 to 9.02
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: AlignBench score increased from 7.88 to 8.04
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: 'The new model has further enhanced its code generation capabilities based
      on the original Coder model, optimized for common programming application scenarios,
      and achieved the following results on the standard test set:'
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: 'HumanEval: 89%'
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  - quote: 'LiveCodeBench (January-September): 41%'
    source_release: https://api-docs.deepseek.com/updates/#date-2024-09-05
  extractor_version: fallback-v5
  impact: significant
  kind: launch
  product: deepseek-api
  product_name: DeepSeek API
  slug: deepseek-coder-deepseek-chat-upgraded-to-deepseek-v2-5-model
  source_release: deepseek-api-2024-09-05-2024-09-05-fafe6eae
  source_type: deepseek_changelog
  theme: model-support
  theme_review:
    rationale: A new model merges and replaces earlier model families.
    reviewed_on: '2026-11-10'
    reviewer: Codex · archived-evidence semantic review
    source_sha256: f629f5a34693070993a9650d25fc0983d641d46c48386f47bd3a764f1d3ab672
    theme: model-support
  title: deepseek-coder & deepseek-chat Upgraded to DeepSeek V2.5 Model
  type: change
related_changes:
- '[[Changes/Superwhisper/2024-09-03-utility-to-download-model-if-not-installed-prompt-on-recording-start|Utility
  to download model if not installed prompt on recording start]]'
- '[[Changes/Aider/2024-09-04-3-model-support-changes-in-v0-55-0|3 Model Support changes
  in v0.55.0]]'
- '[[Changes/OpenHands/2024-09-04-2-model-support-changes-in-0-9-2|2 Model Support
  changes in 0.9.2]]'
source_release: '[[Releases/DeepSeek API/deepseek-api-2024-09-05-2024-09-05-fafe6eae|deepseek-api-2024-09-05-2024-09-05-fafe6eae]]'
source_type: deepseek_changelog
theme: model-support
title: deepseek-coder & deepseek-chat Upgraded to DeepSeek V2.5 Model
type: change
---

<!-- chronolog:begin region="header" -->
# deepseek-coder & deepseek-chat Upgraded to DeepSeek V2.5 Model

**DeepSeek API** · 2024-09-05 · [[Themes/model-support|Model Support]] · Launch · [Official source](https://api-docs.deepseek.com/updates/#date-2024-09-05) · from [[Releases/DeepSeek API/deepseek-api-2024-09-05-2024-09-05-fafe6eae|DeepSeek API updates — 2024-09-05]]

Theme classification reviewed: 2026-11-10 · Codex · archived-evidence semantic review. This is not a capability launch-date review.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> The DeepSeek V2 Chat and DeepSeek Coder V2 models have been merged and upgraded into the new model, DeepSeek V2.5.
>
> For backward compatibility, API users can access the new model through either deepseek-coder or deepseek-chat .
>
> The new model significantly surpasses the previous versions in both general capabilities and code abilities.
>
> The new model better aligns with human preferences and has been optimized in various areas such as writing tasks and instruction following:
>
> ArenaHard win rate improved from 68.3% to 76.3%
>
> AlpacaEval 2.0 LC win rate increased from 46.61% to 50.52%
>
> MT-Bench score rose from 8.84 to 9.02
>
> AlignBench score increased from 7.88 to 8.04
>
> The new model has further enhanced its code generation capabilities based on the original Coder model, optimized for common programming application scenarios, and achieved the following results on the standard test set:
>
> HumanEval: 89%
>
> LiveCodeBench (January-September): 41%
>
> Source: https://api-docs.deepseek.com/updates/#date-2024-09-05
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->

<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2024-09-04 · OpenHands · [[Changes/OpenHands/2024-09-04-2-model-support-changes-in-0-9-2|2 Model Support changes in 0.9.2]]
- Later: 2024-09-09 · Aider · [[Changes/Aider/2024-09-09-3-model-support-changes-in-v0-56-0|3 Model Support changes in v0.56.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20deepseek-api-2024-09-05-4a7ffc&body=Card%3A%20Changes%2FDeepSeek%20API%2F2024-09-05-deepseek-coder-deepseek-chat-upgraded-to-deepseek-v2-5-model.md%0ACard%20ID%3A%20deepseek-api-2024-09-05-4a7ffc%0ASource%3A%20https%3A%2F%2Fapi-docs.deepseek.com%2Fupdates%2F%23date-2024-09-05%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->