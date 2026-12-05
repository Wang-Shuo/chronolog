---
card_id: codex-cli-2026-09-29-046c66
date: '2026-09-29'
description: 'Codex CLI · 2026-09-29 · Model Support: 3 changes in 0.159.0 — Opt-in
  `instant_interrupt` lets new input steer Codex during model responses or long-running…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1359
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 83b62e8be802a38d65aad17bc3b4bde580df842fa82ef44f0d5f9099bd22958d
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-09-29-046c66
  comparison: ''
  date: '2026-09-29'
  description: 'Codex CLI — 0.159.0: 3 Model Support changes'
  evidence:
  - quote: 'Opt-in `instant_interrupt` lets new input steer Codex during model responses
      or long-running code-mode calls. (#48135, #48141)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.159.0
  - quote: '#48141 Preempt model responses when new user input arrives @pakrym-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.159.0
  - quote: '#48224 Preserve model and access program pairs during compaction @jamy-OAI'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.159.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 3-model-support-changes-in-rust-v0-159-0
  source_release: codex-cli-2026-09-29-rust-v0-159-0-github-398926954-1ffcd516
  source_type: github_releases
  theme: model-support
  title: 3 Model Support changes in rust-v0.159.0
  type: change
related_changes:
- '[[Changes/ChatGPT/2026-09-29-gpt-6-1-sol-improves-on-gpt-6-sol-in-agentic-coding-computer-use-and-professiona-815850|GPT-6.1
  Sol in ChatGPT Work and Codex]]'
- '[[Changes/ChatGPT/2026-09-29-eligible-plus-and-pro-users-can-authorize-participating-apps-to-use-their-chatgp|Eligible
  Plus and Pro users can authorize participating apps to use their ChatGPT…]]'
- '[[Changes/Claude Code/2026-09-29-3-model-support-changes-in-v2-1-285|3 Model Support
  changes in v2.1.285]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-09-29-rust-v0-159-0-github-398926954-1ffcd516|codex-cli-2026-09-29-rust-v0-159-0-github-398926954-1ffcd516]]'
source_type: github_releases
theme: model-support
title: 3 Model Support changes in rust-v0.159.0
type: change
---

<!-- chronolog:begin region="header" -->
# 3 Model Support changes in rust-v0.159.0

**Codex CLI** · 2026-09-29 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.159.0) · from [[Releases/Codex CLI/codex-cli-2026-09-29-rust-v0-159-0-github-398926954-1ffcd516|0.159.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Opt-in `instant_interrupt` lets new input steer Codex during model responses or long-running code-mode calls. (#48135, #48141)

> #48141 Preempt model responses when new user input arrives @pakrym-oai

> #48224 Preserve model and access program pairs during compaction @jamy-OAI

Source: https://github.com/openai/codex/releases/tag/rust-v0.159.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-09-29-3-account-and-access-changes-in-rust-v0-159-0|3 Account and Access changes in rust-v0.159.0]] · Account and Access
- [[Changes/Codex CLI/2026-09-29-48824-keep-voice-rtp-timestamps-aligned-to-20-ms-packets-bc-openai|♯48824 Keep voice RTP timestamps aligned to 20 ms packets @bc-openai]] · Voice and Audio
- [[Changes/Codex CLI/2026-09-29-4-interface-experience-changes-in-rust-v0-159-0|4 Interface Experience changes in rust-v0.159.0]] · Interface Experience
- [[Changes/Codex CLI/2026-09-29-3-safety-and-privacy-changes-in-rust-v0-159-0|3 Safety and Privacy changes in rust-v0.159.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-09-29-4-mobile-and-desktop-changes-in-rust-v0-159-0|4 Mobile and Desktop changes in rust-v0.159.0]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-09-29-3-editor-experience-changes-in-rust-v0-159-0|3 Editor Experience changes in rust-v0.159.0]] · Editor Experience
- [[Changes/Codex CLI/2026-09-29-8-apps-and-integrations-changes-in-rust-v0-159-0|8 Apps and Integrations changes in rust-v0.159.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-09-29-5-developer-workflow-changes-in-rust-v0-159-0|5 Developer Workflow changes in rust-v0.159.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-09-29-2-collaboration-changes-in-rust-v0-159-0|2 Collaboration changes in rust-v0.159.0]] · Collaboration
- [[Changes/Codex CLI/2026-09-29-4-context-window-changes-in-rust-v0-159-0|4 Context Window changes in rust-v0.159.0]] · Context Window
- [[Changes/Codex CLI/2026-09-29-48190-bound-agent-message-board-sse-frames-before-parsing-jif-oai|♯48190 Bound agent message board SSE frames before parsing @jif-oai]] · Agent Mode
- [[Changes/Codex CLI/2026-09-29-60-other-changes-in-rust-v0-159-0|60 other changes in rust-v0.159.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-09-29 · Claude Code · [[Changes/Claude Code/2026-09-29-3-model-support-changes-in-v2-1-285|3 Model Support changes in v2.1.285]]
- Later: 2026-09-29 · Codex CLI · [[Changes/Codex CLI/2026-09-29-2-model-support-changes-in-rust-v0-159-1|2 Model Support changes in rust-v0.159.1]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-09-29-046c66&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-09-29-3-model-support-changes-in-rust-v0-159-0.md%0ACard%20ID%3A%20codex-cli-2026-09-29-046c66%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.159.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->