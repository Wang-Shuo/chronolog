---
card_id: codex-cli-2026-06-15-67ad0d
date: '2026-06-15'
description: 'Codex CLI · 2026-06-15 · Context Window: 7 changes in 0.140.0 — #27438
  [codex] Add token budget context feature @pakrym-oai'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click
    to select a range]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2462
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: context-window
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 4c431629e333cfa47be6877624ac8846be4c80dfdcf6e9471c9fba047ea7695d
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-06-15-67ad0d
  comparison: ''
  date: '2026-06-15'
  description: 'Codex CLI — 0.140.0: 7 Context Window changes'
  evidence:
  - quote: '#27438 [codex] Add token budget context feature @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27488 [codex] Add new context window tool @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27518 [codex] Add context remaining tool @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27103 [codex-analytics] report cached input tokens for v2 compaction
      @rhan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27082 [codex-analytics] Emit structured compaction codex errors @rhan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27573 core: enable remote compaction v2 by default @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  - quote: '#27663 Include thread id in token budget context @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.140.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 7-context-window-changes-in-rust-v0-140-0
  source_release: codex-cli-2026-06-15-rust-v0-140-0-github-339797498-eb64f8cb
  source_type: github_releases
  theme: context-window
  title: 7 Context Window changes in rust-v0.140.0
  type: change
related_changes:
- '[[Changes/Kimi Code/2026-06-12-show-completed-and-cancelled-compaction-records-correctly-when-resuming-a-sessio|Show
  completed and cancelled compaction records correctly when resuming a session]]'
- '[[Changes/Ollama/2026-06-12-improved-prompt-caching-by-decoupling-it-from-context-shift-for-better-kv-cache|Improved
  prompt caching by decoupling it from context shift for better KV cache reuse]]'
- '[[Changes/GitHub Copilot CLI/2026-06-13-honor-max-output-tokens-for-byok-responses-providers|Honor
  max_output_tokens for BYOK Responses providers]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-06-15-rust-v0-140-0-github-339797498-eb64f8cb|codex-cli-2026-06-15-rust-v0-140-0-github-339797498-eb64f8cb]]'
source_type: github_releases
theme: context-window
title: 7 Context Window changes in rust-v0.140.0
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Context Window changes in rust-v0.140.0

**Codex CLI** · 2026-06-15 · [[Themes/context-window|Context Window]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.140.0) · from [[Releases/Codex CLI/codex-cli-2026-06-15-rust-v0-140-0-github-339797498-eb64f8cb|0.140.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> #27438 [codex] Add token budget context feature @pakrym-oai

> #27488 [codex] Add new context window tool @pakrym-oai

> #27518 [codex] Add context remaining tool @pakrym-oai

> #27103 [codex-analytics] report cached input tokens for v2 compaction @rhan-oai

> #27082 [codex-analytics] Emit structured compaction codex errors @rhan-oai

> #27573 core: enable remote compaction v2 by default @jif-oai

> #27663 Include thread id in token budget context @pakrym-oai

Source: https://github.com/openai/codex/releases/tag/rust-v0.140.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-06-15-27245-image-add-shared-data-url-preparation-utilities-fjord-oai|♯27245 image: add shared data URL preparation utilities @fjord-oai]] · Collaboration
- [[Changes/Codex CLI/2026-06-15-27501-codex-expand-hosted-web-search-citation-guidance-yuning-oai|♯27501 codex Expand hosted web search citation guidance @yuning-oai]] · Search and Browsing
- [[Changes/Codex CLI/2026-06-15-3-reliability-and-performance-changes-in-rust-v0-140-0|3 Reliability and Performance changes in rust-v0.140.0]] · Reliability and Performance
- [[Changes/Codex CLI/2026-06-15-2-editor-experience-changes-in-rust-v0-140-0|2 Editor Experience changes in rust-v0.140.0]] · Editor Experience
- [[Changes/Codex CLI/2026-06-15-added-import-for-selectively-importing-setup-project-configuration-and-recent-ch|Added /import for selectively importing setup, project configuration, and recent…]] · Interface Experience
- [[Changes/Codex CLI/2026-06-15-27920-handle-standalone-image-generation-failures-as-terminal-items-won-openai|♯27920 Handle standalone image generation failures as terminal items @won-openai]] · Image Generation
- [[Changes/Codex CLI/2026-06-15-27129-feat-use-provider-defaults-for-memory-models-celia-oai|♯27129 feat: use provider defaults for memory models @celia-oai]] · Memory and Personalization
- [[Changes/Codex CLI/2026-06-15-11-agent-mode-changes-in-rust-v0-140-0|11 Agent Mode changes in rust-v0.140.0]] · Agent Mode
- [[Changes/Codex CLI/2026-06-15-3-interface-experience-changes-in-rust-v0-140-0|3 Interface Experience changes in rust-v0.140.0]] · Interface Experience
- [[Changes/Codex CLI/2026-06-15-35-apps-and-integrations-changes-in-rust-v0-140-0|35 Apps and Integrations changes in rust-v0.140.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-06-15-5-account-and-access-changes-in-rust-v0-140-0|5 Account and Access changes in rust-v0.140.0]] · Account and Access
- [[Changes/Codex CLI/2026-06-15-4-model-support-changes-in-rust-v0-140-0|4 Model Support changes in rust-v0.140.0]] · Model Support
- [[Changes/Codex CLI/2026-06-15-clarified-contributor-guidance-around-keeping-crate-apis-narrow-and-supporting-l|Clarified contributor guidance around keeping crate APIs narrow and supporting…]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-06-15-27490-remove-tui-legacy-windows-sandbox-dependency-etraut-openai|♯27490 Remove TUI legacy Windows sandbox dependency @etraut-openai]] · Safety and Privacy
- [[Changes/Codex CLI/2026-06-15-6-developer-workflow-changes-in-rust-v0-140-0|6 Developer Workflow changes in rust-v0.140.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-06-15-2-voice-and-audio-changes-in-rust-v0-140-0|2 Voice and Audio changes in rust-v0.140.0]] · Voice and Audio
- [[Changes/Codex CLI/2026-06-15-121-other-changes-in-rust-v0-140-0|121 other changes in rust-v0.140.0]] · Other changes
- [[Changes/Codex CLI/2026-06-15-added-usage-views-for-daily-weekly-and-cumulative-account-token-activity-27925|Added /usage views for daily, weekly, and cumulative account token activity]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Context Window

- Earlier: 2026-06-13 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-06-13-honor-max-output-tokens-for-byok-responses-providers|Honor max_output_tokens for BYOK Responses providers]]
- Later: 2026-06-15 · Kimi Code · [[Changes/Kimi Code/2026-06-15-2-context-window-changes-in-kimi-code-0-15-0|2 Context Window changes in Kimi Code 0.15.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click to select a range]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-06-15-67ad0d&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-06-15-7-context-window-changes-in-rust-v0-140-0.md%0ACard%20ID%3A%20codex-cli-2026-06-15-67ad0d%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.140.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->