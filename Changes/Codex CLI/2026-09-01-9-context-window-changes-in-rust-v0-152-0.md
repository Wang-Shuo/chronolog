---
card_id: codex-cli-2026-09-01-7b343a
date: '2026-09-01'
description: 'Codex CLI · 2026-09-01 · Context Window: 9 changes in 0.152.0 — Automatic
  approval reviews preserve user instructions, answers, and valid authorizations across…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click
    to select a range]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2540
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: context-window
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: fedb915ace46a7e1dfecc4cbb2f42df3fbf756e993a26fa47c747ae70a7cae16
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-09-01-7b343a
  comparison: ''
  date: '2026-09-01'
  description: 'Codex CLI — 0.152.0: 9 Context Window changes'
  evidence:
  - quote: 'Automatic approval reviews preserve user instructions, answers, and valid
      authorizations across history compaction. (#41660, #41846, #41852)'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41215 Roll over Guardian context before follow-up reviews @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41232 Expose the PowerShell version in environment context @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41392 Add shared Guardian context primitives @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41424 Preserve context baselines across nested agent forks @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41429 Retain the last selected step context for each turn @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41660 Preserve Guardian authorization across history compaction @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41846 Preserve Guardian review evidence across compaction @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  - quote: '#41852 Preserve Guardian user answers across compaction @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.152.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 9-context-window-changes-in-rust-v0-152-0
  source_release: codex-cli-2026-09-01-rust-v0-152-0-github-380164108-cd339544
  source_type: github_releases
  theme: context-window
  title: 9 Context Window changes in rust-v0.152.0
  type: change
related_changes:
- '[[Changes/GitHub Copilot CLI/2026-08-27-hooks-can-now-receive-the-current-opentelemetry-trace-context-and-emit-correlate|Hooks
  can now receive the current OpenTelemetry trace context and emit correlated spans]]'
- '[[Changes/Claude Code/2026-08-28-improved-retry-when-the-model-s-tool-call-is-malformed-the-broken-output-is-now|Improved
  retry when the model''s tool call is malformed]]'
- '[[Changes/ChatGPT/2026-08-31-bring-your-browser-into-work-and-codex-mention-open-tabs-to-use-them-as-context-af2c3a|Bring
  your browser into Work and Codex]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-09-01-rust-v0-152-0-github-380164108-cd339544|codex-cli-2026-09-01-rust-v0-152-0-github-380164108-cd339544]]'
source_type: github_releases
theme: context-window
title: 9 Context Window changes in rust-v0.152.0
type: change
---

<!-- chronolog:begin region="header" -->
# 9 Context Window changes in rust-v0.152.0

**Codex CLI** · 2026-09-01 · [[Themes/context-window|Context Window]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.152.0) · from [[Releases/Codex CLI/codex-cli-2026-09-01-rust-v0-152-0-github-380164108-cd339544|0.152.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Automatic approval reviews preserve user instructions, answers, and valid authorizations across history compaction. (#41660, #41846, #41852)

> #41215 Roll over Guardian context before follow-up reviews @copyberry

> #41232 Expose the PowerShell version in environment context @copyberry

> #41392 Add shared Guardian context primitives @copyberry

> #41424 Preserve context baselines across nested agent forks @copyberry

> #41429 Retain the last selected step context for each turn @copyberry

> #41660 Preserve Guardian authorization across history compaction @copyberry

> #41846 Preserve Guardian review evidence across compaction @copyberry

> #41852 Preserve Guardian user answers across compaction @copyberry

Source: https://github.com/openai/codex/releases/tag/rust-v0.152.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-09-01-5-collaboration-changes-in-rust-v0-152-0|5 Collaboration changes in rust-v0.152.0]] · Collaboration
- [[Changes/Codex CLI/2026-09-01-4-agent-mode-changes-in-rust-v0-152-0|4 Agent Mode changes in rust-v0.152.0]] · Agent Mode
- [[Changes/Codex CLI/2026-09-01-41457-source-proactive-multi-agent-instructions-from-the-model-catalog-copyberry|♯41457 Source proactive multi-agent instructions from the model catalog @copyberry]] · Automation and Scheduling
- [[Changes/Codex CLI/2026-09-01-6-model-support-changes-in-rust-v0-152-0|6 Model Support changes in rust-v0.152.0]] · Model Support
- [[Changes/Codex CLI/2026-09-01-rate-limit-banners-offer-actions-for-checking-usage-managing-credits-resetting-l|Rate-limit banners offer actions for checking usage, managing credits, resetting…]] · Pricing Model
- [[Changes/Codex CLI/2026-09-01-6-developer-workflow-changes-in-rust-v0-152-0|6 Developer Workflow changes in rust-v0.152.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-09-01-41227-use-compatible-powershell-for-elevated-windows-sandbox-commands-copyberry|♯41227 Use compatible PowerShell for elevated Windows sandbox commands @copyberry]] · Safety and Privacy
- [[Changes/Codex CLI/2026-09-01-2-account-and-access-changes-in-rust-v0-152-0|2 Account and Access changes in rust-v0.152.0]] · Account and Access
- [[Changes/Codex CLI/2026-09-01-3-interface-experience-changes-in-rust-v0-152-0|3 Interface Experience changes in rust-v0.152.0]] · Interface Experience
- [[Changes/Codex CLI/2026-09-01-16-apps-and-integrations-changes-in-rust-v0-152-0|16 Apps and Integrations changes in rust-v0.152.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-09-01-50-other-changes-in-rust-v0-152-0|50 other changes in rust-v0.152.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Context Window

- Earlier: 2026-08-31 · ChatGPT · [[Changes/ChatGPT/2026-08-31-bring-your-browser-into-work-and-codex-mention-open-tabs-to-use-them-as-context-af2c3a|Bring your browser into Work and Codex]]
- Later: 2026-09-01 · OpenClaw · [[Changes/OpenClaw/2026-09-01-3-context-window-changes-in-v2026-8-2|3 Context Window changes in v2026.8.2]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click to select a range]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-09-01-7b343a&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-09-01-9-context-window-changes-in-rust-v0-152-0.md%0ACard%20ID%3A%20codex-cli-2026-09-01-7b343a%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.152.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->