---
card_id: github-copilot-cli-2025-10-01-bc98fd
date: '2025-10-01'
description: 'GitHub Copilot CLI · 2025-10-01 · Model Support: Improved the `/model`s
  list to ensure that a user only sees models they have access to use -- previously,
  if a…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 996
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: change
machine_hash: 6033efd2d9b422e165a42971a5759329ee647ce4402d26b3a92df2288d96dddd
product: github-copilot-cli
product_name: GitHub Copilot CLI
record:
  ai_generated: true
  card_id: github-copilot-cli-2025-10-01-bc98fd
  comparison: ''
  confidence: low
  date: '2025-10-01'
  description: 'GitHub Copilot CLI — 0.0.331: Improved the `/model`s list to ensure
    that a user only sees models they have access to use -- previously, if a user
    tries to use a model they do not have access to (because of their Copilot plan,
    their geographic region, etc), they received a `model_not_supported` error. This
    should prevent that by not even showing such models as options in the list (Fixes
    https://github.com/github/copilot-cli/issues/112, https://github.com/github/copilot-cli/issues/85,
    https://github.com/github/copilot-cli/issues/40)'
  evidence:
  - quote: Improved the `/model`s list to ensure that a user only sees models they
      have access to use -- previously, if a user tries to use a model they do not
      have access to (because of their Copilot plan, their geographic region, etc),
      they received a `model_not_supported` error. This should prevent that by not
      even showing such models as options in the list (Fixes https://github.com/github/copilot-cli/issues/112,
      https://github.com/github/copilot-cli/issues/85, https://github.com/github/copilot-cli/issues/40)
    source_release: https://github.com/github/copilot-cli/releases/tag/v0.0.331
  extractor_version: fallback-v5
  impact: significant
  kind: change
  product: github-copilot-cli
  product_name: GitHub Copilot CLI
  slug: improved-the-model-s-list-to-ensure-that-a-user-only-sees-models-they-have-acces
  source_release: github-copilot-cli-2025-10-01-v0-0-331-github-251406886-aee6dc09
  source_type: github_releases
  theme: model-support
  title: Improved the `/model`s list to ensure that a user only sees models they have
    access…
  type: change
related_changes:
- '[[Changes/Cline/2025-09-30-docs-update-documentation-for-claude-sonnet-4-5-release-by-nickbaumann98-in-http|docs:
  update documentation for Claude Sonnet 4.5 release]]'
- '[[Changes/Z.ai API/2025-09-30-we-ve-launched-glm-4-6-the-flagship-coding-model-showcasing-enhanced-performance|We’ve
  launched GLM-4.6, the flagship coding model, showcasing enhanced performance…]]'
- '[[Changes/Gemini CLI/2025-10-01-4-model-support-changes-in-v0-7-0|4 Model Support
  changes in v0.7.0]]'
source_release: '[[Releases/GitHub Copilot CLI/github-copilot-cli-2025-10-01-v0-0-331-github-251406886-aee6dc09|github-copilot-cli-2025-10-01-v0-0-331-github-251406886-aee6dc09]]'
source_type: github_releases
theme: model-support
title: Improved the /models list to ensure that a user only sees models they have
  access…
type: change
---

<!-- chronolog:begin region="header" -->
# Improved the `/model`s list to ensure that a user only sees models they have access…

**GitHub Copilot CLI** · 2025-10-01 · [[Themes/model-support|Model Support]] · [Official source](https://github.com/github/copilot-cli/releases/tag/v0.0.331) · from [[Releases/GitHub Copilot CLI/github-copilot-cli-2025-10-01-v0-0-331-github-251406886-aee6dc09|0.0.331]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Improved the `/model`s list to ensure that a user only sees models they have access to use -- previously, if a user tries to use a model they do not have access to (because of their Copilot plan, their geographic region, etc), they received a `model_not_supported` error. This should prevent that by not even showing such models as options in the list (Fixes https://github.com/github/copilot-cli/issues/112, https://github.com/github/copilot-cli/issues/85, https://github.com/github/copilot-cli/issues/40)
>
> Source: https://github.com/github/copilot-cli/releases/tag/v0.0.331
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/GitHub Copilot CLI/2025-10-01-2-editor-experience-changes-in-v0-0-331|2 Editor Experience changes in v0.0.331]] · Editor Experience
- [[Changes/GitHub Copilot CLI/2025-10-01-added-a-scrollbar-to-the-file-mentioning-picker-and-increased-the-size-of-the-ac|Added a scrollbar to the @ file mentioning picker and increased the size…]] · Interface Experience
- [[Changes/GitHub Copilot CLI/2025-10-01-improved-the-experience-of-writing-prompts-while-the-agent-is-running-up-down-ar|Improved the experience of writing prompts while the agent is running -- up/down…]] · Agent Mode
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2025-10-01 · Gemini CLI · [[Changes/Gemini CLI/2025-10-01-4-model-support-changes-in-v0-7-0|4 Model Support changes in v0.7.0]]
- Later: 2025-10-01 · LM Studio · [[Changes/LM Studio/2025-10-01-4-model-support-changes-in-lm-studio-0-3-28|4 Model Support changes in LM Studio 0.3.28]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20github-copilot-cli-2025-10-01-bc98fd&body=Card%3A%20Changes%2FGitHub%20Copilot%20CLI%2F2025-10-01-improved-the-model-s-list-to-ensure-that-a-user-only-sees-models-they-have-acces.md%0ACard%20ID%3A%20github-copilot-cli-2025-10-01-bc98fd%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fgithub%2Fcopilot-cli%2Freleases%2Ftag%2Fv0.0.331%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->