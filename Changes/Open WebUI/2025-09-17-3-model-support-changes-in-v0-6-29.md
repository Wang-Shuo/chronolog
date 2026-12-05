---
card_id: open-webui-2025-09-17-b9939c
date: '2025-09-17'
description: "Open WebUI · 2025-09-17 · Model Support: 3 changes in v0.6.29 — \U0001F916
  AI models can now be mentioned in channels to automatically generate responses,
  enabling…"
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 982
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: c444bcc66913f775b6cad40ce301c7bdb18915295e0e997fd71cf8f68a40f715
product: open-webui
product_name: Open WebUI
record:
  card_id: open-webui-2025-09-17-b9939c
  comparison: ''
  date: '2025-09-17'
  description: 'Open WebUI — v0.6.29: 3 Model Support changes'
  evidence:
  - quote: "\U0001F916 AI models can now be mentioned in channels to automatically
      generate responses, enabling multi-model conversations where mentioned models
      participate directly in threaded discussions with full context awareness. [Commit](https://github.com/open-webui/open-webui/pull/17420/commits/4fe97d8794ee18e087790caab9e5d82886006145)"
    source_release: https://github.com/open-webui/open-webui/releases/tag/v0.6.29
  - quote: "\U0001F3A8 The command suggestion UI for prompts ('/'), models ('@'),
      and knowledge ('#') was completely overhauled with a more responsive and keyboard-navigable
      interface. [Commit](https://github.com/open-webui/open-webui/commit/6b69c4da0fb9329ccf7024483960e070cf52ccab),
      [Commit](https://github.com/open-webui/open-webui/commit/06a6855f844456eceaa4d410c93379460e208202),
      [Commit](https://github.com/open-webui/open-webui/commit/c55f5578280b936cf581a743df3703e3db1afd54),
      [Commit](https://github.com/open-webui/open-webui/commit/f68d1ba394d4423d369f827894cde99d760b2402)"
    source_release: https://github.com/open-webui/open-webui/releases/tag/v0.6.29
  - quote: "\U0001F4CA Usage information collection from Google models was corrected
      to handle providers that send usage data alongside content chunks instead of
      separately. [#17421](https://github.com/open-webui/open-webui/pull/17421), [Commit](https://github.com/open-webui/open-webui/commit/c2f98a4cd29ed738f395fef09c42ab8e73cd46a0)"
    source_release: https://github.com/open-webui/open-webui/releases/tag/v0.6.29
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: open-webui
  product_name: Open WebUI
  slug: 3-model-support-changes-in-v0-6-29
  source_release: open-webui-2025-09-17-v0-6-29-github-248041750-6e2b0cd0
  source_type: github_releases
  theme: model-support
  title: 3 Model Support changes in v0.6.29
  type: change
related_changes:
- '[[Changes/Cline/2025-09-17-updated-baseten-provider-to-fetch-models-from-server|Updated
  Baseten provider to fetch models from server]]'
- '[[Changes/Codex CLI/2025-09-17-3680-update-azure-model-provider-example-3680|♯3680
  Update azure model provider example (♯3680)]]'
- '[[Changes/Gemini CLI/2025-09-17-refactor-centralize-and-improve-model-fallback-handling-by-abhipatel12-in-https|refactor:
  Centralize and improve model fallback handling]]'
source_release: '[[Releases/Open WebUI/open-webui-2025-09-17-v0-6-29-github-248041750-6e2b0cd0|open-webui-2025-09-17-v0-6-29-github-248041750-6e2b0cd0]]'
source_type: github_releases
theme: model-support
title: 3 Model Support changes in v0.6.29
type: change
---

<!-- chronolog:begin region="header" -->
# 3 Model Support changes in v0.6.29

**Open WebUI** · 2025-09-17 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/open-webui/open-webui/releases/tag/v0.6.29) · from [[Releases/Open WebUI/open-webui-2025-09-17-v0-6-29-github-248041750-6e2b0cd0|v0.6.29]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> 🤖 AI models can now be mentioned in channels to automatically generate responses, enabling multi-model conversations where mentioned models participate directly in threaded discussions with full context awareness. [Commit](https://github.com/open-webui/open-webui/pull/17420/commits/4fe97d8794ee18e087790caab9e5d82886006145)

> 🎨 The command suggestion UI for prompts ('/'), models ('@'), and knowledge ('#') was completely overhauled with a more responsive and keyboard-navigable interface. [Commit](https://github.com/open-webui/open-webui/commit/6b69c4da0fb9329ccf7024483960e070cf52ccab), [Commit](https://github.com/open-webui/open-webui/commit/06a6855f844456eceaa4d410c93379460e208202), [Commit](https://github.com/open-webui/open-webui/commit/c55f5578280b936cf581a743df3703e3db1afd54), [Commit](https://github.com/open-webui/open-webui/commit/f68d1ba394d4423d369f827894cde99d760b2402)

> 📊 Usage information collection from Google models was corrected to handle providers that send usage data alongside content chunks instead of separately. [#17421](https://github.com/open-webui/open-webui/pull/17421), [Commit](https://github.com/open-webui/open-webui/commit/c2f98a4cd29ed738f395fef09c42ab8e73cd46a0)

Source: https://github.com/open-webui/open-webui/releases/tag/v0.6.29
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Open WebUI/2025-09-17-2-context-window-changes-in-v0-6-29|2 Context Window changes in v0.6.29]] · Context Window
- [[Changes/Open WebUI/2025-09-17-3-accessibility-and-localization-changes-in-v0-6-29|3 Accessibility and Localization changes in v0.6.29]] · Accessibility and Localization
- [[Changes/Open WebUI/2025-09-17-2-apps-and-integrations-changes-in-v0-6-29|2 Apps and Integrations changes in v0.6.29]] · Apps and Integrations
- [[Changes/Open WebUI/2025-09-17-channel-message-input-now-supports-direct-paste-functionality-for-images-and-fil|📎 Channel message input now supports direct paste functionality for images and files…]] · Collaboration
- [[Changes/Open WebUI/2025-09-17-2-editor-experience-changes-in-v0-6-29|2 Editor Experience changes in v0.6.29]] · Editor Experience
- [[Changes/Open WebUI/2025-09-17-looking-for-an-enterprise-plan-https-docs-openwebui-com-enterprise-speak-with-ou| Looking for an Enterprise Plan((source link)]] · Enterprise and Administration
- [[Changes/Open WebUI/2025-09-17-12-developer-workflow-changes-in-v0-6-29|12 Developer Workflow changes in v0.6.29]] · Developer Workflow
- [[Changes/Open WebUI/2025-09-17-models-can-now-be-configured-with-default-features-web-search-image-generation-a|⚙️ Models can now be configured with default features (Web Search, Image Generation)…]] · Image Generation
- [[Changes/Open WebUI/2025-09-17-3-files-and-data-changes-in-v0-6-29|3 Files and Data changes in v0.6.29]] · Files and Data
- [[Changes/Open WebUI/2025-09-17-8-reliability-and-performance-changes-in-v0-6-29|8 Reliability and Performance changes in v0.6.29]] · Reliability and Performance
- [[Changes/Open WebUI/2025-09-17-oauth-token-retrieval-logic-was-refactored-improving-the-reliability-and-consist|🔒 OAuth token retrieval logic was refactored, improving the reliability…]] · Account and Access
- [[Changes/Open WebUI/2025-09-17-knowledge-base-permission-logic-was-corrected-to-ensure-private-collection-owner|📚 Knowledge base permission logic was corrected to ensure private collection owners…]] · Safety and Privacy
- [[Changes/Open WebUI/2025-09-17-5-interface-experience-changes-in-v0-6-29|5 Interface Experience changes in v0.6.29]] · Interface Experience
- [[Changes/Open WebUI/2025-09-17-11-other-changes-in-v0-6-29|11 other changes in v0.6.29]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2025-09-17 · Gemini CLI · [[Changes/Gemini CLI/2025-09-17-refactor-centralize-and-improve-model-fallback-handling-by-abhipatel12-in-https|refactor: Centralize and improve model fallback handling]]
- Later: 2025-09-18 · ChatGPT · [[Changes/ChatGPT/2025-09-18-we-re-improving-the-quality-and-latency-of-responses-of-the-version-of-advanced|Voice Updates]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20open-webui-2025-09-17-b9939c&body=Card%3A%20Changes%2FOpen%20WebUI%2F2025-09-17-3-model-support-changes-in-v0-6-29.md%0ACard%20ID%3A%20open-webui-2025-09-17-b9939c%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopen-webui%2Fopen-webui%2Freleases%2Ftag%2Fv0.6.29%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->