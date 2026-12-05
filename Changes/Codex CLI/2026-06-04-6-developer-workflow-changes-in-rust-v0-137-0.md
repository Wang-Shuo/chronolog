---
card_id: codex-cli-2026-06-04-3654b7
date: '2026-06-04'
description: 'Codex CLI · 2026-06-04 · Developer Workflow: 6 changes in 0.137.0 —
  Slash-command filtering and footer shortcut hints now reset or render according
  to the…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter
    Colors]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2823
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: developer-workflow
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 94ed4b72d4f4f6789b80a758be191062c2cf27342ed6645f07d103775fc610a8
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-06-04-3654b7
  comparison: ''
  date: '2026-06-04'
  description: 'Codex CLI — 0.137.0: 6 Developer Workflow changes'
  evidence:
  - quote: 'Slash-command filtering and footer shortcut hints now reset or render
      according to the current UI state (#25492, #25625).'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  - quote: 'Rust CI and release workflows use the git CLI for Cargo fetches to avoid
      intermittent libgit2/submodule failures (#25644, #25775).'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  - quote: '#25644 [codex] Use git CLI for release Cargo fetches @shijie-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  - quote: '#24980 refactor: hide shell override for zsh fork unified exec @bolinfest'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  - quote: '#25738 Move code review rules into AGENTS @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  - quote: '#25775 [codex] Use git CLI for Cargo fetches across Rust workflows @anp-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.137.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 6-developer-workflow-changes-in-rust-v0-137-0
  source_release: codex-cli-2026-06-04-rust-v0-137-0-github-334076532-fadfeece
  source_type: github_releases
  theme: developer-workflow
  title: 6 Developer Workflow changes in rust-v0.137.0
  type: change
related_changes:
- '[[Changes/Kimi Code/2026-06-02-3-developer-workflow-changes-in-kimi-code-0-8-0|3
  Developer Workflow changes in Kimi Code 0.8.0]]'
- '[[Changes/Claude Code/2026-06-03-tools-explicitly-listing-grep-glob-now-provides-the-dedicated-search-tools-on-na|--tools:
  explicitly listing Grep/Glob now provides the dedicated search tools…]]'
- '[[Changes/Claude Code/2026-06-04-skills-added-escape-syntax-to-include-a-literal-before-a-digit-in-command-bodies|Skills:
  added \$ escape syntax to include a literal $ before a digit in command bodies]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-06-04-rust-v0-137-0-github-334076532-fadfeece|codex-cli-2026-06-04-rust-v0-137-0-github-334076532-fadfeece]]'
source_type: github_releases
theme: developer-workflow
title: 6 Developer Workflow changes in rust-v0.137.0
type: change
---

<!-- chronolog:begin region="header" -->
# 6 Developer Workflow changes in rust-v0.137.0

**Codex CLI** · 2026-06-04 · [[Themes/developer-workflow|Developer Workflow]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.137.0) · from [[Releases/Codex CLI/codex-cli-2026-06-04-rust-v0-137-0-github-334076532-fadfeece|0.137.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Slash-command filtering and footer shortcut hints now reset or render according to the current UI state (#25492, #25625).

> Rust CI and release workflows use the git CLI for Cargo fetches to avoid intermittent libgit2/submodule failures (#25644, #25775).

> #25644 [codex] Use git CLI for release Cargo fetches @shijie-oai

> #24980 refactor: hide shell override for zsh fork unified exec @bolinfest

> #25738 Move code review rules into AGENTS @pakrym-oai

> #25775 [codex] Use git CLI for Cargo fetches across Rust workflows @anp-oai

Source: https://github.com/openai/codex/releases/tag/rust-v0.137.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-06-04-25702-codex-enable-parallel-standalone-web-search-calls-sayan-oai|♯25702 codex enable parallel standalone web search calls @sayan-oai]] · Search and Browsing
- [[Changes/Codex CLI/2026-06-04-3-image-generation-changes-in-rust-v0-137-0|3 Image Generation changes in rust-v0.137.0]] · Image Generation
- [[Changes/Codex CLI/2026-06-04-2-interface-experience-changes-in-rust-v0-137-0|2 Interface Experience changes in rust-v0.137.0]] · Interface Experience
- [[Changes/Codex CLI/2026-06-04-19-apps-and-integrations-changes-in-rust-v0-137-0|19 Apps and Integrations changes in rust-v0.137.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-06-04-2-enterprise-and-administration-changes-in-rust-v0-137-0|2 Enterprise and Administration changes in rust-v0.137.0]] · Enterprise and Administration
- [[Changes/Codex CLI/2026-06-04-local-session-history-is-safer-for-compressed-rollouts-renamed-titles-pathless-s|Local session history is safer for compressed rollouts, renamed titles, pathless…]] · Projects and Workspaces
- [[Changes/Codex CLI/2026-06-04-4-collaboration-changes-in-rust-v0-137-0|4 Collaboration changes in rust-v0.137.0]] · Collaboration
- [[Changes/Codex CLI/2026-06-04-3-context-window-changes-in-rust-v0-137-0|3 Context Window changes in rust-v0.137.0]] · Context Window
- [[Changes/Codex CLI/2026-06-04-2-mobile-and-desktop-changes-in-rust-v0-137-0|2 Mobile and Desktop changes in rust-v0.137.0]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-06-04-12-agent-mode-changes-in-rust-v0-137-0|12 Agent Mode changes in rust-v0.137.0]] · Agent Mode
- [[Changes/Codex CLI/2026-06-04-25682-codex-document-out-of-line-test-module-convention-anp-oai|♯25682 codex document out-of-line test module convention @anp-oai]] · Files and Data
- [[Changes/Codex CLI/2026-06-04-3-model-support-changes-in-rust-v0-137-0|3 Model Support changes in rust-v0.137.0]] · Model Support
- [[Changes/Codex CLI/2026-06-04-8-safety-and-privacy-changes-in-rust-v0-137-0|8 Safety and Privacy changes in rust-v0.137.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-06-04-69-other-changes-in-rust-v0-137-0|69 other changes in rust-v0.137.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Developer Workflow

- Earlier: 2026-06-04 · Claude Code · [[Changes/Claude Code/2026-06-04-skills-added-escape-syntax-to-include-a-literal-before-a-digit-in-command-bodies|Skills: added \$ escape syntax to include a literal $ before a digit in command bodies]]
- Later: 2026-06-04 · Kimi Code · [[Changes/Kimi Code/2026-06-04-3-developer-workflow-changes-in-kimi-code-0-10-0|3 Developer Workflow changes in Kimi Code 0.10.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-09-11 · Descript · [[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter Colors]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-06-04-3654b7&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-06-04-6-developer-workflow-changes-in-rust-v0-137-0.md%0ACard%20ID%3A%20codex-cli-2026-06-04-3654b7%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.137.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->