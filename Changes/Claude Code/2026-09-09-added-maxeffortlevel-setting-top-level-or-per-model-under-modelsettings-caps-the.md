---
card_id: claude-code-2026-09-09-dfdb1b
date: '2026-09-09'
description: 'Claude Code · 2026-09-09 · Model Support: Added `maxEffortLevel` setting
  (top-level or per model under `modelSettings`): caps the effort level on every…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1339
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: change
machine_hash: baab51aabd70054a183155e4804361f8106ce8b2c2a61455fcd55e0b59a2c286
product: claude-code
product_name: Claude Code
record:
  ai_generated: true
  card_id: claude-code-2026-09-09-dfdb1b
  comparison: ''
  confidence: low
  date: '2026-09-09'
  description: 'Claude Code — v2.1.267: Added `maxEffortLevel` setting (top-level
    or per model under `modelSettings`): caps the effort level on every provider,
    including Bedrock, Vertex and Foundry; users can still pick a lower level'
  evidence:
  - quote: 'Added `maxEffortLevel` setting (top-level or per model under `modelSettings`):
      caps the effort level on every provider, including Bedrock, Vertex and Foundry;
      users can still pick a lower level'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.267
  extractor_version: fallback-v5
  impact: significant
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: added-maxeffortlevel-setting-top-level-or-per-model-under-modelsettings-caps-the
  source_release: claude-code-2026-09-09-v2-1-267-github-385748811-6409148e
  source_type: github_releases
  theme: model-support
  theme_review:
    rationale: A setting caps model inference effort across providers.
    reviewed_on: '2026-11-10'
    reviewer: Codex · archived-evidence semantic review
    source_sha256: ecec48e2c1c7dd0b5d51325ab257db9b8c2fa8d41e5777c3e1df555261d7d407
    theme: model-support
  title: Added `maxEffortLevel` setting (top-level or per model under `modelSettings`)
  type: change
related_changes:
- '[[Changes/Raycast/2026-09-08-ai-added-support-openai-compatible-custom-providers-local-models-via-ollama-and-872926|AI
  : Added support OpenAI-compatible custom providers, local models via Ollama…]]'
- '[[Changes/Raycast/2026-09-08-bring-your-own-model-brings-three-familiar-ways-to-use-your-preferred-ai-models-ad9a1b|Bring
  Your Own Model brings three familiar ways to use your preferred AI models back…]]'
- '[[Changes/ChatGPT/2026-09-09-chatgpt-voice-can-now-use-gpt-5-6-or-gpt-6-astra-when-it-needs-to-search-or-reas-848954|ChatGPT
  Voice can now use GPT-5.6 or GPT-6 Astra when it needs to search or reason…]]'
source_release: '[[Releases/Claude Code/claude-code-2026-09-09-v2-1-267-github-385748811-6409148e|claude-code-2026-09-09-v2-1-267-github-385748811-6409148e]]'
source_type: github_releases
theme: model-support
title: Added maxEffortLevel setting (top-level or per model under modelSettings)
type: change
---

<!-- chronolog:begin region="header" -->
# Added `maxEffortLevel` setting (top-level or per model under `modelSettings`)

**Claude Code** · 2026-09-09 · [[Themes/model-support|Model Support]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.267) · from [[Releases/Claude Code/claude-code-2026-09-09-v2-1-267-github-385748811-6409148e|v2.1.267]]

Theme classification reviewed: 2026-11-10 · Codex · archived-evidence semantic review. This is not a capability launch-date review.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Added `maxEffortLevel` setting (top-level or per model under `modelSettings`): caps the effort level on every provider, including Bedrock, Vertex and Foundry; users can still pick a lower level
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.267
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-09-09-3-developer-workflow-changes-in-v2-1-267|3 Developer Workflow changes in v2.1.267]] · Developer Workflow
- [[Changes/Claude Code/2026-09-09-improved-the-diff-panel-it-no-longer-flashes-0-files-changed-and-a-spinner-befor|Improved the /diff panel]] · Interface Experience
- [[Changes/Claude Code/2026-09-09-improved-prompt-cache-stability-subagents-and-sessions-started-with-system-promp|Improved prompt-cache stability]] · Context Window
- [[Changes/Claude Code/2026-09-09-claude-tag-added-a-use-a-custom-connector-link-to-the-preset-connection-forms-in|Claude Tag Added a "Use a custom connector" link to the preset connection forms…]] · Apps and Integrations
- [[Changes/Claude Code/2026-09-09-2-safety-and-privacy-changes-in-v2-1-267|2 Safety and Privacy changes in v2.1.267]] · Safety and Privacy
- [[Changes/Claude Code/2026-09-09-improved-prompt-input-responsiveness-keystrokes-no-longer-occasionally-wait-a-fr|Improved prompt input responsiveness]] · Reliability and Performance
- [[Changes/Claude Code/2026-09-09-3-other-changes-in-v2-1-267|3 other changes in v2.1.267]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-09-09 · ChatGPT · [[Changes/ChatGPT/2026-09-09-chatgpt-voice-can-now-use-gpt-5-6-or-gpt-6-astra-when-it-needs-to-search-or-reas-848954|ChatGPT Voice can now use GPT-5.6 or GPT-6 Astra when it needs to search or reason…]]
- Later: 2026-09-09 · Codex CLI · [[Changes/Codex CLI/2026-09-09-21-model-support-changes-in-rust-v0-154-0|21 Model Support changes in rust-v0.154.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-09-09-dfdb1b&body=Card%3A%20Changes%2FClaude%20Code%2F2026-09-09-added-maxeffortlevel-setting-top-level-or-per-model-under-modelsettings-caps-the.md%0ACard%20ID%3A%20claude-code-2026-09-09-dfdb1b%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.267%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->