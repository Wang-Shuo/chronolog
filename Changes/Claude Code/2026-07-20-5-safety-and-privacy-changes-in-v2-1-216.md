---
card_id: claude-code-2026-07-20-198876
date: '2026-07-20'
description: 'Claude Code · 2026-07-20 · Safety and Privacy: 5 changes in v2.1.216
  — Added `sandbox.filesystem.disabled` setting to skip filesystem isolation while
  keeping…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2183
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: ee0da71b456972f5a084e92cdd5458b2cc695a9a490655adb804855d90f9aca5
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-07-20-198876
  comparison: ''
  date: '2026-07-20'
  description: 'Claude Code — v2.1.216: 5 Safety and Privacy changes'
  evidence:
  - quote: Added `sandbox.filesystem.disabled` setting to skip filesystem isolation
      while keeping network egress control
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
  - quote: Fixed Bash command permission checking for compound statements with redirects
      inside `&&` lists or negations
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
  - quote: Fixed read-only commands on Windows accessing network paths without a permission
      prompt
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
  - quote: Fixed PowerShell tool permission validation of commands containing invisible
      Unicode characters
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
  - quote: 'Fixed telemetry misreporting permission denials: failed permission-prompt
      requests no longer count as user rejections, and user interrupts are now reported
      as user aborts instead of rejections'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 5-safety-and-privacy-changes-in-v2-1-216
  source_release: claude-code-2026-07-20-v2-1-216-github-356972381-87e422ae
  source_type: github_releases
  theme: safety-privacy
  title: 5 Safety and Privacy changes in v2.1.216
  type: change
related_changes:
- '[[Changes/Dify/2026-07-17-20-safety-and-privacy-changes-in-1-16-0|20 Safety and
  Privacy changes in 1.16.0]]'
- '[[Changes/Dify/2026-07-17-agent-app-enters-open-beta-and-is-now-enabled-by-default-for-all-users-it-introd|Agent
  App enters open beta and is now enabled by default for all users]]'
- '[[Changes/Claude Code/2026-07-18-9-safety-and-privacy-changes-in-v2-1-214|9 Safety
  and Privacy changes in v2.1.214]]'
source_release: '[[Releases/Claude Code/claude-code-2026-07-20-v2-1-216-github-356972381-87e422ae|claude-code-2026-07-20-v2-1-216-github-356972381-87e422ae]]'
source_type: github_releases
theme: safety-privacy
title: 5 Safety and Privacy changes in v2.1.216
type: change
---

<!-- chronolog:begin region="header" -->
# 5 Safety and Privacy changes in v2.1.216

**Claude Code** · 2026-07-20 · [[Themes/safety-privacy|Safety and Privacy]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.216) · from [[Releases/Claude Code/claude-code-2026-07-20-v2-1-216-github-356972381-87e422ae|v2.1.216]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added `sandbox.filesystem.disabled` setting to skip filesystem isolation while keeping network egress control

> Fixed Bash command permission checking for compound statements with redirects inside `&&` lists or negations

> Fixed read-only commands on Windows accessing network paths without a permission prompt

> Fixed PowerShell tool permission validation of commands containing invisible Unicode characters

> Fixed telemetry misreporting permission denials: failed permission-prompt requests no longer count as user rejections, and user interrupts are now reported as user aborts instead of rejections

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.216
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-07-20-context-now-shows-an-explicit-warning-when-the-conversation-exceeds-the-context|/context now shows an explicit warning when the conversation exceeds the context…]] · Context Window
- [[Changes/Claude Code/2026-07-20-background-sessions-mcp-and-install-github-app-now-park-a-needs-input-request-in|Background sessions: /mcp and /install-github-app now park…]] · Apps and Integrations
- [[Changes/Claude Code/2026-07-20-improved-the-ultrareview-diff-too-large-error-to-show-configured-limits-measured|Improved the /ultrareview diff-too-large error to show configured limits, measured…]] · Editor Experience
- [[Changes/Claude Code/2026-07-20-2-developer-workflow-changes-in-v2-1-216|2 Developer Workflow changes in v2.1.216]] · Developer Workflow
- [[Changes/Claude Code/2026-07-20-4-other-changes-in-v2-1-216|4 other changes in v2.1.216]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2026-07-18 · Claude Code · [[Changes/Claude Code/2026-07-18-9-safety-and-privacy-changes-in-v2-1-214|9 Safety and Privacy changes in v2.1.214]]
- Later: 2026-07-20 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-07-20-4-safety-and-privacy-changes-in-v1-0-72|4 Safety and Privacy changes in v1.0.72]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-07-20-198876&body=Card%3A%20Changes%2FClaude%20Code%2F2026-07-20-5-safety-and-privacy-changes-in-v2-1-216.md%0ACard%20ID%3A%20claude-code-2026-07-20-198876%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.216%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->