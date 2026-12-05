---
card_id: claude-code-2026-08-25-9d49af
date: '2026-08-25'
description: 'Claude Code · 2026-08-25 · Developer Workflow: 2 changes in v2.1.246
  — Added a startup warning for Bash allow rules with a wildcard before the subcommand
  (e.g…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter
    Colors]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2905
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: developer-workflow
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 45e1230e4c7df8af7d1e4978840da9fbda31cc55efa270b808aa57759d83e6f4
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-08-25-9d49af
  comparison: ''
  date: '2026-08-25'
  description: 'Claude Code — v2.1.246: 2 Developer Workflow changes'
  evidence:
  - quote: Added a startup warning for Bash allow rules with a wildcard before the
      subcommand (e.g. `Bash(git * main)`), since they also match options inserted
      before the subcommand
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.246
  - quote: Changed `/code-review` so Claude can also start it on its own on Bedrock,
      Vertex AI, and Foundry, through the Claude apps gateway, and when telemetry
      or non-essential traffic is disabled
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.246
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-developer-workflow-changes-in-v2-1-246
  source_release: claude-code-2026-08-25-v2-1-246-github-376644211-dd9805a0
  source_type: github_releases
  theme: developer-workflow
  title: 2 Developer Workflow changes in v2.1.246
  type: change
related_changes:
- '[[Changes/Ollama/2026-08-21-deepseek-harness-launcher-now-falls-back-to-npx-when-the-global-npm-install-fail|DeepSeek
  Harness launcher now falls back to npx when the global npm install fails…]]'
- '[[Changes/Google Antigravity/2026-08-24-introduced-git-version-control-in-the-review-pane-to-inspect-working-tree-diffs|Introduced
  Git version control in the Review pane to inspect working tree diffs…]]'
- '[[Changes/ChatGPT/2026-08-25-plus-and-pro-users-can-ask-work-on-web-ios-and-android-to-respond-when-a-new-gma|Create
  webhook-triggered tasks]]'
source_release: '[[Releases/Claude Code/claude-code-2026-08-25-v2-1-246-github-376644211-dd9805a0|claude-code-2026-08-25-v2-1-246-github-376644211-dd9805a0]]'
source_type: github_releases
theme: developer-workflow
title: 2 Developer Workflow changes in v2.1.246
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Developer Workflow changes in v2.1.246

**Claude Code** · 2026-08-25 · [[Themes/developer-workflow|Developer Workflow]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.246) · from [[Releases/Claude Code/claude-code-2026-08-25-v2-1-246-github-376644211-dd9805a0|v2.1.246]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added a startup warning for Bash allow rules with a wildcard before the subcommand (e.g. `Bash(git * main)`), since they also match options inserted before the subcommand

> Changed `/code-review` so Claude can also start it on its own on Bedrock, Vertex AI, and Foundry, through the Claude apps gateway, and when telemetry or non-essential traffic is disabled

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.246
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-08-25-improved-subagent-results-a-subagent-that-stops-at-its-maxturns-limit-now-return|Improved subagent results]] · Agent Mode
- [[Changes/Claude Code/2026-08-25-improved-bash-tool-latency-on-bash-shells-by-replaying-snapshot-functions-withou|Improved Bash tool latency on bash shells by replaying snapshot functions without…]] · Reliability and Performance
- [[Changes/Claude Code/2026-08-25-6-safety-and-privacy-changes-in-v2-1-246|6 Safety and Privacy changes in v2.1.246]] · Safety and Privacy
- [[Changes/Claude Code/2026-08-25-windows-macos-fixed-headless-sessions-not-cleaning-up-stale-entries-in-claude-se|Windows/macOS: Fixed headless sessions not cleaning up stale entries…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-08-25-added-the-turn-s-completion-time-to-the-end-of-turn-duration-line-e-g-saut-ed-fo|Added the turn's completion time to the end-of-turn duration line…]] · Editor Experience
- [[Changes/Claude Code/2026-08-25-3-apps-and-integrations-changes-in-v2-1-246|3 Apps and Integrations changes in v2.1.246]] · Apps and Integrations
- [[Changes/Claude Code/2026-08-25-improved-attribution-of-usage-telemetry-to-your-organization-for-workload-identi|Improved attribution of usage telemetry to your organization for workload identity…]] · Account and Access
- [[Changes/Claude Code/2026-08-25-goal-changed-idle-sessions-to-start-at-most-three-check-ins-on-long-running-back|/goal: Changed idle sessions to start at most three check-ins on long-running…]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Developer Workflow

- Earlier: 2026-08-25 · ChatGPT · [[Changes/ChatGPT/2026-08-25-plus-and-pro-users-can-ask-work-on-web-ios-and-android-to-respond-when-a-new-gma|Create webhook-triggered tasks]]
- Later: 2026-08-25 · Dify · [[Changes/Dify/2026-08-25-4-developer-workflow-changes-in-1-17-0|4 Developer Workflow changes in 1.17.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-09-11 · Descript · [[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter Colors]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-08-25-9d49af&body=Card%3A%20Changes%2FClaude%20Code%2F2026-08-25-2-developer-workflow-changes-in-v2-1-246.md%0ACard%20ID%3A%20claude-code-2026-08-25-9d49af%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.246%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->