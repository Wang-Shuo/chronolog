---
card_id: claude-code-2026-10-09-9252d3
date: '2026-10-09'
description: 'Claude Code · 2026-10-09 · Pricing Model: Updated `/cost`, the status
  line, `--max-budget-usd` and the SDK''s cost figures to price Sonnet 5.5 cache reads
  at…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-07-11-improved-the-design-usefulness-of-your-billing-history|Nicer
    Invoices]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 3012
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: pricing-model
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: pricing
machine_hash: b5aee371e445e6f062d108bb23e46f2bc2826b9ffc6e78fab958fa343964a67a
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-10-09-9252d3
  comparison: ''
  date: '2026-10-09'
  description: 'Claude Code — v2.1.296: Updated `/cost`, the status line, `--max-budget-usd`
    and the SDK''s cost figures to price Sonnet 5.5 cache reads at $0.10 per million
    tokens (was $0.20)'
  evidence:
  - quote: Updated `/cost`, the status line, `--max-budget-usd` and the SDK's cost
      figures to price Sonnet 5.5 cache reads at $0.10 per million tokens (was $0.20)
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.296
  extractor_version: fallback-v5
  impact: incremental
  kind: pricing
  product: claude-code
  product_name: Claude Code
  slug: updated-cost-the-status-line-max-budget-usd-and-the-sdk-s-cost-figures-to-price
  source_release: claude-code-2026-10-09-v2-1-296-github-408141042-fd950e7a
  source_type: github_releases
  theme: pricing-model
  theme_matches:
  - matched_terms:
    - status line
    score: 60
    theme: interface-experience
  - matched_terms:
    - tokens
    score: 50
    theme: context-window
  - matched_terms:
    - sonnet
    score: 50
    theme: model-support
  theme_resolution: manual-semantic-rule-v2
  theme_review:
    rationale: 'Capability evidence also supports this primary theme: Update displayed
      Sonnet 5.5 cache-read estimates from $0.20 to $0.10 per million tokens.'
    reviewed_on: '2026-11-10'
    reviewer: Codex · archived-evidence semantic review
    source_sha256: b30a68193fb7006ddaa3b87fa152fd6c401456d474b0c084b38761da59b395c4
    theme: pricing-model
  title: Updated `/cost`, the status line, `--max-budget-usd` and the SDK's cost figures…
  type: change
related_changes:
- '[[Changes/Lovable/2026-10-07-set-credit-usage-limits-and-alerts-for-your-workspace|Set
  credit usage limits and alerts for your workspace]]'
- '[[Changes/Krea/2026-10-08-let-krea-know-which-workspace-reports-open-source-usage|Let
  Krea know which workspace reports open-source usage]]'
- '[[Changes/OpenClaw/2026-10-08-claude-haiku-5-5-you-can-select-haiku-5-5-through-the-anthropic-api-and-claude-c|Claude
  Haiku 5.5. You can select Haiku 5.5 through the Anthropic API and Claude CLI]]'
source_release: '[[Releases/Claude Code/claude-code-2026-10-09-v2-1-296-github-408141042-fd950e7a|claude-code-2026-10-09-v2-1-296-github-408141042-fd950e7a]]'
source_type: github_releases
theme: pricing-model
title: Updated /cost, the status line, --max-budget-usd and the SDK's cost figures…
type: change
---

<!-- chronolog:begin region="header" -->
# Updated `/cost`, the status line, `--max-budget-usd` and the SDK's cost figures…

**Claude Code** · 2026-10-09 · [[Themes/pricing-model|Pricing Model]] · Pricing · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.296) · from [[Releases/Claude Code/claude-code-2026-10-09-v2-1-296-github-408141042-fd950e7a|v2.1.296]]

Theme classification reviewed: 2026-11-10 · Codex · archived-evidence semantic review. This is not a capability launch-date review.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Updated `/cost`, the status line, `--max-budget-usd` and the SDK's cost figures to price Sonnet 5.5 cache reads at $0.10 per million tokens (was $0.20)
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.296
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-10-09-3-editor-experience-changes-in-v2-1-296|3 Editor Experience changes in v2.1.296]] · Editor Experience
- [[Changes/Claude Code/2026-10-09-3-developer-workflow-changes-in-v2-1-296|3 Developer Workflow changes in v2.1.296]] · Developer Workflow
- [[Changes/Claude Code/2026-10-09-improved-transcript-toggle-ctrl-o-responsiveness-in-code-heavy-conversations-by|Improved transcript toggle (ctrl+o) responsiveness in code-heavy conversations…]] · Reliability and Performance
- [[Changes/Claude Code/2026-10-09-4-safety-and-privacy-changes-in-v2-1-296|4 Safety and Privacy changes in v2.1.296]] · Safety and Privacy
- [[Changes/Claude Code/2026-10-09-2-context-window-changes-in-v2-1-296|2 Context Window changes in v2.1.296]] · Context Window
- [[Changes/Claude Code/2026-10-09-3-agent-mode-changes-in-v2-1-296|3 Agent Mode changes in v2.1.296]] · Agent Mode
- [[Changes/Claude Code/2026-10-09-improved-the-errors-for-a-refused-cloud-session-they-now-say-why-your-organizati|Improved the errors for a refused cloud session]] · Account and Access
- [[Changes/Claude Code/2026-10-09-improved-fullscreen-mode-the-link-under-the-mouse-pointer-is-now-underlined-to-s|Improved fullscreen mode]] · Interface Experience
- [[Changes/Claude Code/2026-10-09-claude-tag-changed-claude-in-slack-to-show-the-footer-with-the-session-link-mode|Claude Tag Changed Claude in Slack to show the footer with the session link, model…]] · Model Support
- [[Changes/Claude Code/2026-10-09-3-apps-and-integrations-changes-in-v2-1-296|3 Apps and Integrations changes in v2.1.296]] · Apps and Integrations
- [[Changes/Claude Code/2026-10-09-3-other-changes-in-v2-1-296|3 other changes in v2.1.296]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Pricing Model

- Earlier: 2026-10-08 · OpenClaw · [[Changes/OpenClaw/2026-10-08-claude-haiku-5-5-you-can-select-haiku-5-5-through-the-anthropic-api-and-claude-c|Claude Haiku 5.5. You can select Haiku 5.5 through the Anthropic API and Claude CLI]]
- Later: 2026-10-09 · Lovable · [[Changes/Lovable/2026-10-09-get-a-warning-before-your-credits-run-out|Get a warning before your credits run out]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-07-11 · Descript · [[Changes/Descript/2018-07-11-improved-the-design-usefulness-of-your-billing-history|Nicer Invoices]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-10-09-9252d3&body=Card%3A%20Changes%2FClaude%20Code%2F2026-10-09-updated-cost-the-status-line-max-budget-usd-and-the-sdk-s-cost-figures-to-price.md%0ACard%20ID%3A%20claude-code-2026-10-09-9252d3%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.296%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->