---
card_id: claude-code-2026-09-30-0a23c6
date: '2026-09-30'
description: 'Claude Code · 2026-09-30 · Model Support: Changed how failed API requests
  are retried: one limit now covers a whole model call, so with the default retry…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1360
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: change
machine_hash: 47ad1256bc216d0a1c76085739b445218a26d1048f6412f7bb5b66bff6b209d2
product: claude-code
product_name: Claude Code
record:
  ai_generated: true
  card_id: claude-code-2026-09-30-0a23c6
  comparison: ''
  confidence: low
  date: '2026-09-30'
  description: 'Claude Code — v2.1.286: Changed how failed API requests are retried:
    one limit now covers a whole model call, so with the default retry settings a
    failing call sends at most 14 requests'
  evidence:
  - quote: 'Changed how failed API requests are retried: one limit now covers a whole
      model call, so with the default retry settings a failing call sends at most
      14 requests'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.286
  extractor_version: fallback-v5
  impact: significant
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: changed-how-failed-api-requests-are-retried-one-limit-now-covers-a-whole-model-c
  source_release: claude-code-2026-09-30-v2-1-286-github-400266224-9fb31eb7
  source_type: github_releases
  theme: model-support
  title: Changed how failed API requests are retried
  type: change
related_changes:
- '[[Changes/Ollama/2026-09-29-3-model-support-changes-in-v0-35-1|3 Model Support
  changes in v0.35.1]]'
- '[[Changes/v0/2026-09-29-what-counts-towards-chatgpt-usage|What counts towards ChatGPT
  usage?]]'
- '[[Changes/v0/2026-09-29-supported-models-currently-include-gpt-6-astra-gpt-5-6-sol-and-gpt-5-6-luna-use|Supported
  models currently include GPT-6 Astra, GPT-5.6 Sol, and GPT-5.6 Luna]]'
source_release: '[[Releases/Claude Code/claude-code-2026-09-30-v2-1-286-github-400266224-9fb31eb7|claude-code-2026-09-30-v2-1-286-github-400266224-9fb31eb7]]'
source_type: github_releases
theme: model-support
title: Changed how failed API requests are retried
type: change
---

<!-- chronolog:begin region="header" -->
# Changed how failed API requests are retried

**Claude Code** · 2026-09-30 · [[Themes/model-support|Model Support]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.286) · from [[Releases/Claude Code/claude-code-2026-09-30-v2-1-286-github-400266224-9fb31eb7|v2.1.286]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Changed how failed API requests are retried: one limit now covers a whole model call, so with the default retry settings a failing call sends at most 14 requests
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.286
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-09-30-6-agent-mode-changes-in-v2-1-286|6 Agent Mode changes in v2.1.286]] · Agent Mode
- [[Changes/Claude Code/2026-09-30-11-apps-and-integrations-changes-in-v2-1-286|11 Apps and Integrations changes in v2.1.286]] · Apps and Integrations
- [[Changes/Claude Code/2026-09-30-4-interface-experience-changes-in-v2-1-286|4 Interface Experience changes in v2.1.286]] · Interface Experience
- [[Changes/Claude Code/2026-09-30-3-developer-workflow-changes-in-v2-1-286|3 Developer Workflow changes in v2.1.286]] · Developer Workflow
- [[Changes/Claude Code/2026-09-30-improved-the-external-editor-ctrl-g-editors-that-take-a-line-number-now-open-on|Improved the external editor (Ctrl+G)]] · Editor Experience
- [[Changes/Claude Code/2026-09-30-improved-the-model-fallback-notice-and-the-autocompact-thrashing-error-to-say-wh|Improved the model fallback notice and the autocompact-thrashing error to say…]] · Context Window
- [[Changes/Claude Code/2026-09-30-4-safety-and-privacy-changes-in-v2-1-286|4 Safety and Privacy changes in v2.1.286]] · Safety and Privacy
- [[Changes/Claude Code/2026-09-30-8-other-changes-in-v2-1-286|8 other changes in v2.1.286]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-09-29 · v0 · [[Changes/v0/2026-09-29-supported-models-currently-include-gpt-6-astra-gpt-5-6-sol-and-gpt-5-6-luna-use|Supported models currently include GPT-6 Astra, GPT-5.6 Sol, and GPT-5.6 Luna]]
- Later: 2026-09-30 · Cline · [[Changes/Cline/2026-09-30-6-model-support-changes-in-v4-1-22|6 Model Support changes in v4.1.22]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-09-30-0a23c6&body=Card%3A%20Changes%2FClaude%20Code%2F2026-09-30-changed-how-failed-api-requests-are-retried-one-limit-now-covers-a-whole-model-c.md%0ACard%20ID%3A%20claude-code-2026-09-30-0a23c6%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.286%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->