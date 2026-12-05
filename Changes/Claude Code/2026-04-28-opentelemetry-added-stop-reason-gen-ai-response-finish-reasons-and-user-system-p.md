---
card_id: claude-code-2026-04-28-5ec108
date: '2026-04-28'
description: 'Claude Code · 2026-04-28 · Model Support: OpenTelemetry: added `stop_reason`,
  `gen_ai.response.finish_reasons`, and `user_system_prompt` (gated behind…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1205
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: 5af2939ebac93f7a01d54bcf6414bc694899ec377307f2b1d7113134e12fd712
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-04-28-5ec108
  comparison: ''
  date: '2026-04-28'
  description: 'Claude Code — v2.1.121: OpenTelemetry: added `stop_reason`, `gen_ai.response.finish_reasons`,
    and `user_system_prompt` (gated behind `OTEL_LOG_USER_PROMPTS`) to LLM request
    spans'
  evidence:
  - quote: 'OpenTelemetry: added `stop_reason`, `gen_ai.response.finish_reasons`,
      and `user_system_prompt` (gated behind `OTEL_LOG_USER_PROMPTS`) to LLM request
      spans'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.121
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: opentelemetry-added-stop-reason-gen-ai-response-finish-reasons-and-user-system-p
  source_release: claude-code-2026-04-28-v2-1-121-github-314262096-ff31d5ce
  source_type: github_releases
  theme: model-support
  title: 'OpenTelemetry: added `stop_reason`, `gen_ai.response.finish_reasons`…'
  type: change
related_changes:
- '[[Changes/GitHub Copilot CLI/2026-04-27-2-model-support-changes-in-v1-0-37|2 Model
  Support changes in v1.0.37]]'
- '[[Changes/Midjourney/2026-04-27-we-re-preparing-some-major-aesthetic-updates-for-v8-1-8-2-and-we-want-your-help|We''re
  preparing some major aesthetic updates for v8.1/8.2 and we want your help…]]'
- '[[Changes/ChatGPT/2026-04-28-we-re-making-it-easier-to-choose-the-right-model-before-you-send-a-message-model|Easier
  model selection in ChatGPT]]'
source_release: '[[Releases/Claude Code/claude-code-2026-04-28-v2-1-121-github-314262096-ff31d5ce|claude-code-2026-04-28-v2-1-121-github-314262096-ff31d5ce]]'
source_type: github_releases
theme: model-support
title: 'OpenTelemetry: added stop_reason, gen_ai.response.finish_reasons…'
type: change
---

<!-- chronolog:begin region="header" -->
# OpenTelemetry: added `stop_reason`, `gen_ai.response.finish_reasons`…

**Claude Code** · 2026-04-28 · [[Themes/model-support|Model Support]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.121) · from [[Releases/Claude Code/claude-code-2026-04-28-v2-1-121-github-314262096-ff31d5ce|v2.1.121]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> OpenTelemetry: added `stop_reason`, `gen_ai.response.finish_reasons`, and `user_system_prompt` (gated behind `OTEL_LOG_USER_PROMPTS`) to LLM request spans
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.121
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-04-28-faster-startup-after-upgrading-removed-the-recent-activity-panel-from-the-releas|Faster startup after upgrading]] · Reliability and Performance
- [[Changes/Claude Code/2026-04-28-2-agent-mode-changes-in-v2-1-121|2 Agent Mode changes in v2.1.121]] · Agent Mode
- [[Changes/Claude Code/2026-04-28-vscode-voice-dictation-now-respects-the-accessibility-voice-speechlanguage-setti|VSCode Voice dictation now respects the accessibility.voice.speechLanguage…]] · Voice and Audio
- [[Changes/Claude Code/2026-04-28-4-developer-workflow-changes-in-v2-1-121|4 Developer Workflow changes in v2.1.121]] · Developer Workflow
- [[Changes/Claude Code/2026-04-28-4-interface-experience-changes-in-v2-1-121|4 Interface Experience changes in v2.1.121]] · Interface Experience
- [[Changes/Claude Code/2026-04-28-6-apps-and-integrations-changes-in-v2-1-121|6 Apps and Integrations changes in v2.1.121]] · Apps and Integrations
- [[Changes/Claude Code/2026-04-28-vscode-context-now-opens-a-native-token-usage-dialog|VSCode /context now opens a native token usage dialog]] · Context Window
- [[Changes/Claude Code/2026-04-28-vertex-ai-support-x-509-certificate-based-workload-identity-federation-mtls-adc|Vertex AI: support X.509 certificate-based Workload Identity Federation (mTLS ADC)]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-04-28 · ChatGPT · [[Changes/ChatGPT/2026-04-28-we-re-making-it-easier-to-choose-the-right-model-before-you-send-a-message-model|Easier model selection in ChatGPT]]
- Later: 2026-04-28 · Gemini CLI · [[Changes/Gemini CLI/2026-04-28-2-model-support-changes-in-v0-40-0|2 Model Support changes in v0.40.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-04-28-5ec108&body=Card%3A%20Changes%2FClaude%20Code%2F2026-04-28-opentelemetry-added-stop-reason-gen-ai-response-finish-reasons-and-user-system-p.md%0ACard%20ID%3A%20claude-code-2026-04-28-5ec108%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.121%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->