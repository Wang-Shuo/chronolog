---
card_id: gemini-cli-2025-12-16-4a3abb
date: '2025-12-16'
description: 'Gemini CLI · 2025-12-16 · Model Support: 6 changes in Release v0.21.0
  — feat(mcp): add `--type` alias for `--transport` flag in gemini mcp add by…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1072
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 4d991aaa434355895b7521547809bbfae22fbabb829a6601df6a5fa2e25c3b1f
product: gemini-cli
product_name: Gemini CLI
record:
  card_id: gemini-cli-2025-12-16-4a3abb
  comparison: ''
  date: '2025-12-16'
  description: 'Gemini CLI — Release v0.21.0: 6 Model Support changes'
  evidence:
  - quote: 'feat(mcp): add `--type` alias for `--transport` flag in gemini mcp add
      by @jackwotherspoon in https://github.com/google-gemini/gemini-cli/pull/14503'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  - quote: 'Docs: Model routing clarification by @jkcinouye in https://github.com/google-gemini/gemini-cli/pull/14373'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  - quote: 'Docs: Update Gemini 3 on Gemini CLI documentation by @jkcinouye in https://github.com/google-gemini/gemini-cli/pull/14601'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  - quote: 'feat(modelAvailabilityService): integrate model availability service into
      backend logic by @adamfweidman in https://github.com/google-gemini/gemini-cli/pull/14470'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  - quote: 'feat: Add OTEL log event `gemini_cli.startup_stats` for startup stats.
      by @kevin-ramdass in https://github.com/google-gemini/gemini-cli/pull/14734'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  - quote: 'chore(deps): bump express from 5.1.0 to 5.2.0 by @dependabot[bot] in https://github.com/google-gemini/gemini-cli/pull/14325'
    source_release: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: gemini-cli
  product_name: Gemini CLI
  slug: 6-model-support-changes-in-v0-21-0
  source_release: gemini-cli-2025-12-16-v0-21-0-github-270848833-3e3b19fe
  source_type: github_releases
  theme: model-support
  title: 6 Model Support changes in v0.21.0
  type: change
related_changes:
- '[[Changes/Codex CLI/2025-12-13-5-model-support-changes-in-rust-v0-72-0|5 Model
  Support changes in rust-v0.72.0]]'
- '[[Changes/Ollama/2025-12-13-2-model-support-changes-in-v0-13-4|2 Model Support
  changes in v0.13.4]]'
- '[[Changes/Cline/2025-12-16-3-model-support-changes-in-v3-43-1|3 Model Support changes
  in v3.43.1]]'
source_release: '[[Releases/Gemini CLI/gemini-cli-2025-12-16-v0-21-0-github-270848833-3e3b19fe|gemini-cli-2025-12-16-v0-21-0-github-270848833-3e3b19fe]]'
source_type: github_releases
theme: model-support
title: 6 Model Support changes in v0.21.0
type: change
---

<!-- chronolog:begin region="header" -->
# 6 Model Support changes in v0.21.0

**Gemini CLI** · 2025-12-16 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0) · from [[Releases/Gemini CLI/gemini-cli-2025-12-16-v0-21-0-github-270848833-3e3b19fe|Release v0.21.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> feat(mcp): add `--type` alias for `--transport` flag in gemini mcp add by @jackwotherspoon in https://github.com/google-gemini/gemini-cli/pull/14503

> Docs: Model routing clarification by @jkcinouye in https://github.com/google-gemini/gemini-cli/pull/14373

> Docs: Update Gemini 3 on Gemini CLI documentation by @jkcinouye in https://github.com/google-gemini/gemini-cli/pull/14601

> feat(modelAvailabilityService): integrate model availability service into backend logic by @adamfweidman in https://github.com/google-gemini/gemini-cli/pull/14470

> feat: Add OTEL log event `gemini_cli.startup_stats` for startup stats. by @kevin-ramdass in https://github.com/google-gemini/gemini-cli/pull/14734

> chore(deps): bump express from 5.1.0 to 5.2.0 by @dependabot[bot] in https://github.com/google-gemini/gemini-cli/pull/14325

Source: https://github.com/google-gemini/gemini-cli/releases/tag/v0.21.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Gemini CLI/2025-12-16-allow-telemetry-exporters-to-gcp-to-utilize-user-s-login-credentials-if-requeste|Allow telemetry exporters to GCP to utilize user's login credentials, if requested]] · Account and Access
- [[Changes/Gemini CLI/2025-12-16-9-apps-and-integrations-changes-in-v0-21-0|9 Apps and Integrations changes in v0.21.0]] · Apps and Integrations
- [[Changes/Gemini CLI/2025-12-16-chore-tests-remove-obsolete-test-for-hierarchical-memory-by-pareshjoshij-in-http|chore(tests): remove obsolete test for hierarchical memory]] · Memory and Personalization
- [[Changes/Gemini CLI/2025-12-16-5-developer-workflow-changes-in-v0-21-0|5 Developer Workflow changes in v0.21.0]] · Developer Workflow
- [[Changes/Gemini CLI/2025-12-16-2-safety-and-privacy-changes-in-v0-21-0|2 Safety and Privacy changes in v0.21.0]] · Safety and Privacy
- [[Changes/Gemini CLI/2025-12-16-add-new-enterprise-instructions-by-chrstnb-in-https-github-com-google-gemini-gem|Add new enterprise instructions]] · Enterprise and Administration
- [[Changes/Gemini CLI/2025-12-16-3-editor-experience-changes-in-v0-21-0|3 Editor Experience changes in v0.21.0]] · Editor Experience
- [[Changes/Gemini CLI/2025-12-16-39-other-changes-in-v0-21-0|39 other changes in v0.21.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2025-12-16 · Cline · [[Changes/Cline/2025-12-16-3-model-support-changes-in-v3-43-1|3 Model Support changes in v3.43.1]]
- Later: 2025-12-16 · OpenHands · [[Changes/OpenHands/2025-12-16-enabled-native-tool-calling-for-gemini-3-pro-preview-by-enyst-in-https-github-co|Enabled native tool calling for gemini-3-pro-preview]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20gemini-cli-2025-12-16-4a3abb&body=Card%3A%20Changes%2FGemini%20CLI%2F2025-12-16-6-model-support-changes-in-v0-21-0.md%0ACard%20ID%3A%20gemini-cli-2025-12-16-4a3abb%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fgoogle-gemini%2Fgemini-cli%2Freleases%2Ftag%2Fv0.21.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->