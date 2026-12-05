---
card_id: codex-cli-2025-11-13-88180b
date: '2025-11-13'
description: 'Codex CLI · 2025-11-13 · Model Support: 11 changes in 0.58.0 — Support
  for gpt5.1 models family. [Read more](www.openai.com/index/gpt-5-1)'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1039
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 185de77f05153d0a54d5eb15d12b9e65428681fb85e3c704e190f41cf92ce7bc
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2025-11-13-88180b
  comparison: ''
  date: '2025-11-13'
  description: 'Codex CLI — 0.58.0: 11 Model Support changes'
  evidence:
  - quote: Support for gpt5.1 models family. [Read more](www.openai.com/index/gpt-5-1)
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6433 — Add opt-out for rate limit model nudge (`e743d251a`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6507 — feat: warning switch model on resume (`530db0ad7`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6551 — Add gpt-5.1 model definitions (`ec69a4a81`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6561 — NUX for gpt5.1 (`e63ab0dd6`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6569 — Change model picker to include gpt5.1 (`ad7eaa80f`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6580 — remove porcupine model slug (`b1979b70a`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6585 — copy for model migration nudge (`305fe73d8`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6586 — Reasoning level update (`e3dd362c9`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6593 — Default to explicit medium reasoning for 5.1 (`34621166d`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  - quote: '#6588 — chore(core) Update prompt for gpt-5.1 (`8dcbd29ed`)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.58.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 11-model-support-changes-in-rust-v0-58-0
  source_release: codex-cli-2025-11-13-rust-v0-58-0-github-262201496-2a895bfb
  source_type: github_releases
  theme: model-support
  title: 11 Model Support changes in rust-v0.58.0
  type: change
related_changes:
- '[[Changes/Gemini CLI/2025-11-12-docs-add-model-documentation-by-jkcinouye-in-https-github-com-google-gemini-gemi|Docs:
  Add /model documentation]]'
- '[[Changes/Ollama/2025-11-12-ollama-will-now-prefer-dedicated-gpus-over-igpus-when-scheduling-models|Ollama
  will now prefer dedicated GPUs over iGPUs when scheduling models]]'
- '[[Changes/Cline/2025-11-13-8-model-support-changes-in-v3-37-0|8 Model Support changes
  in v3.37.0]]'
source_release: '[[Releases/Codex CLI/codex-cli-2025-11-13-rust-v0-58-0-github-262201496-2a895bfb|codex-cli-2025-11-13-rust-v0-58-0-github-262201496-2a895bfb]]'
source_type: github_releases
theme: model-support
title: 11 Model Support changes in rust-v0.58.0
type: change
---

<!-- chronolog:begin region="header" -->
# 11 Model Support changes in rust-v0.58.0

**Codex CLI** · 2025-11-13 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.58.0) · from [[Releases/Codex CLI/codex-cli-2025-11-13-rust-v0-58-0-github-262201496-2a895bfb|0.58.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Support for gpt5.1 models family. [Read more](https://www.openai.com/index/gpt-5-1)

> #6433 — Add opt-out for rate limit model nudge (`e743d251a`)

> #6507 — feat: warning switch model on resume (`530db0ad7`)

> #6551 — Add gpt-5.1 model definitions (`ec69a4a81`)

> #6561 — NUX for gpt5.1 (`e63ab0dd6`)

> #6569 — Change model picker to include gpt5.1 (`ad7eaa80f`)

> #6580 — remove porcupine model slug (`b1979b70a`)

> #6585 — copy for model migration nudge (`305fe73d8`)

> #6586 — Reasoning level update (`e3dd362c9`)

> #6593 — Default to explicit medium reasoning for 5.1 (`34621166d`)

> #6588 — chore(core) Update prompt for gpt-5.1 (`8dcbd29ed`)

Source: https://github.com/openai/codex/releases/tag/rust-v0.58.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2025-11-13-6597-feat-proxy-context-left-after-compaction-2a417c47a|♯6597 — feat: proxy context left after compaction (2a417c47a)]] · Context Window
- [[Changes/Codex CLI/2025-11-13-6425-fix-sdk-documentation-replace-file-diffs-with-file-change-notifications-8b8|♯6425 — Fix SDK documentation]] · Apps and Integrations
- [[Changes/Codex CLI/2025-11-13-6419-support-exiting-from-the-login-menu-b46012e48|♯6419 — Support exiting from the login menu (b46012e48)]] · Account and Access
- [[Changes/Codex CLI/2025-11-13-2-search-and-browsing-changes-in-rust-v0-58-0|2 Search and Browsing changes in rust-v0.58.0]] · Search and Browsing
- [[Changes/Codex CLI/2025-11-13-2-interface-experience-changes-in-rust-v0-58-0|2 Interface Experience changes in rust-v0.58.0]] · Interface Experience
- [[Changes/Codex CLI/2025-11-13-7-developer-workflow-changes-in-rust-v0-58-0|7 Developer Workflow changes in rust-v0.58.0]] · Developer Workflow
- [[Changes/Codex CLI/2025-11-13-6387-for-npm-upgrade-on-windows-go-through-cmd-exe-to-get-path-traversal-working|♯6387 — For npm upgrade on Windows, go through cmd.exe to get path traversal working…]] · Mobile and Desktop
- [[Changes/Codex CLI/2025-11-13-6510-feat-shell-command-tool-29364f3a9|♯6510 — feat: shell_command tool (29364f3a9)]] · Agent Mode
- [[Changes/Codex CLI/2025-11-13-6480-use-codex-linux-sandbox-in-unified-exec-6c36318bd|♯6480 — Use codex-linux-sandbox in unified exec (6c36318bd)]] · Safety and Privacy
- [[Changes/Codex CLI/2025-11-13-36-other-changes-in-rust-v0-58-0|36 other changes in rust-v0.58.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2025-11-13 · Cline · [[Changes/Cline/2025-11-13-8-model-support-changes-in-v3-37-0|8 Model Support changes in v3.37.0]]
- Later: 2025-11-13 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2025-11-13-gpt-5-1-gpt-5-1-codex-and-gpt-5-1-codex-mini-are-now-available-in-github-copilot|GPT-5.1, GPT-5.1-Codex, and GPT-5.1-Codex-Mini are now available in GitHub Copilot CLI]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2025-11-13-88180b&body=Card%3A%20Changes%2FCodex%20CLI%2F2025-11-13-11-model-support-changes-in-rust-v0-58-0.md%0ACard%20ID%3A%20codex-cli-2025-11-13-88180b%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.58.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->