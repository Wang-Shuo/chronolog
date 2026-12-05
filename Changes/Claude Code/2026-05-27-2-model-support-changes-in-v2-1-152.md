---
card_id: claude-code-2026-05-27-670489
date: '2026-05-27'
description: 'Claude Code · 2026-05-27 · Model Support: 2 changes in v2.1.152 — Skills
  and slash commands can now set `disallowed-tools` in frontmatter to remove tools
  from…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1234
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 28923f0f5ffda5ffad4cf606063c4d3dbf0b1a4d60689055981dfa33abee91bd
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-05-27-670489
  comparison: ''
  date: '2026-05-27'
  description: 'Claude Code — v2.1.152: 2 Model Support changes'
  evidence:
  - quote: Skills and slash commands can now set `disallowed-tools` in frontmatter
      to remove tools from the model while the skill is active
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.152
  - quote: Claude Code now switches to your configured `--fallback-model` for the
      rest of the session when the primary model is not found, instead of failing
      every request
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.152
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-model-support-changes-in-v2-1-152
  source_release: claude-code-2026-05-27-v2-1-152-github-329718732-e62ea850
  source_type: github_releases
  theme: model-support
  title: 2 Model Support changes in v2.1.152
  type: change
related_changes:
- '[[Changes/AnythingLLM/2026-05-26-11-model-support-changes-in-v1-13-0|11 Model Support
  changes in v1.13.0]]'
- '[[Changes/Kimi Code/2026-05-26-3-model-support-changes-in-kimi-code-0-2-0|3 Model
  Support changes in Kimi Code 0.2.0]]'
- '[[Changes/Kimi Code/2026-05-26-2-model-support-changes-in-kimi-code-0-3-0|2 Model
  Support changes in Kimi Code 0.3.0]]'
source_release: '[[Releases/Claude Code/claude-code-2026-05-27-v2-1-152-github-329718732-e62ea850|claude-code-2026-05-27-v2-1-152-github-329718732-e62ea850]]'
source_type: github_releases
theme: model-support
title: 2 Model Support changes in v2.1.152
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Model Support changes in v2.1.152

**Claude Code** · 2026-05-27 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.152) · from [[Releases/Claude Code/claude-code-2026-05-27-v2-1-152-github-329718732-e62ea850|v2.1.152]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Skills and slash commands can now set `disallowed-tools` in frontmatter to remove tools from the model while the skill is active

> Claude Code now switches to your configured `--fallback-model` for the rest of the session when the primary model is not found, instead of failing every request

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.152
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-05-27-in-fullscreen-mode-the-thinking-for-ns-indicator-now-counts-up-live-while-the-mo|In fullscreen mode, the "Thinking for Ns" indicator now counts up live…]] · Interface Experience
- [[Changes/Claude Code/2026-05-27-added-pluginsuggestionmarketplaces-managed-setting-admins-can-allowlist-org-mark|Added pluginSuggestionMarketplaces managed setting]] · Context Window
- [[Changes/Claude Code/2026-05-27-2-agent-mode-changes-in-v2-1-152|2 Agent Mode changes in v2.1.152]] · Agent Mode
- [[Changes/Claude Code/2026-05-27-4-apps-and-integrations-changes-in-v2-1-152|4 Apps and Integrations changes in v2.1.152]] · Apps and Integrations
- [[Changes/Claude Code/2026-05-27-2-developer-workflow-changes-in-v2-1-152|2 Developer Workflow changes in v2.1.152]] · Developer Workflow
- [[Changes/Claude Code/2026-05-27-added-reload-skills-command-to-re-scan-skill-directories-without-restarting-the|Added /reload-skills command to re-scan skill directories without restarting the session]] · Developer Workflow
- [[Changes/Claude Code/2026-05-27-2-safety-and-privacy-changes-in-v2-1-152|2 Safety and Privacy changes in v2.1.152]] · Safety and Privacy
- [[Changes/Claude Code/2026-05-27-the-usage-breakdown-now-includes-large-session-files-files-are-scanned-with-a-st|The /usage breakdown now includes large session files]] · Reliability and Performance
- [[Changes/Claude Code/2026-05-27-2-other-changes-in-v2-1-152|2 other changes in v2.1.152]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-05-26 · Kimi Code · [[Changes/Kimi Code/2026-05-26-2-model-support-changes-in-kimi-code-0-3-0|2 Model Support changes in Kimi Code 0.3.0]]
- Later: 2026-05-27 · Kimi Code · [[Changes/Kimi Code/2026-05-27-use-one-retry-classification-for-transient-llm-failures-across-regular-turns-and|Use one retry classification for transient LLM failures across regular turns…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-05-27-670489&body=Card%3A%20Changes%2FClaude%20Code%2F2026-05-27-2-model-support-changes-in-v2-1-152.md%0ACard%20ID%3A%20claude-code-2026-05-27-670489%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.152%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->