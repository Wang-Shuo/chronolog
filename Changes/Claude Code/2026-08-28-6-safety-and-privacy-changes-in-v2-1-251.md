---
card_id: claude-code-2026-08-28-fe1922
date: '2026-08-28'
description: 'Claude Code · 2026-08-28 · Safety and Privacy: 6 changes in v2.1.251
  — Fixed file tools (Read, Write, Edit) following a symlink swapped inside the working…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2222
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: ffbb422d6a87d48eb5b8316af141e24b17b67e7794d6cebc2c5ec561def7e427
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-08-28-fe1922
  comparison: ''
  date: '2026-08-28'
  description: 'Claude Code — v2.1.251: 6 Safety and Privacy changes'
  evidence:
  - quote: Fixed file tools (Read, Write, Edit) following a symlink swapped inside
      the working directory after the permission check, which could read or write
      outside the approved location
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  - quote: Fixed the Workflow tool reading (and quoting in errors) a `scriptPath`
      outside what the session may read before the permission check ran
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  - quote: Fixed Bash permission checks auto-approving commands that assign an arithmetic
      expression to an integer shell variable (e.g. `OPTIND=1/0`, `RANDOM=2+2`); these
      now prompt for approval
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  - quote: Changed Claude in Chrome so browser actions always go through Claude Code's
      permission checks, including in sessions with telemetry disabled, which previously
      used the Chrome extension's own prompts
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  - quote: Changed how Bash command output files are created and read back when commands
      run in the sandbox, so a sandboxed command cannot redirect or replace them
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  - quote: Changed server-managed settings that terminate sandbox TLS, route sandbox
      traffic through your own proxy, inject credentials, or weaken sandbox isolation
      to require approval before they apply
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 6-safety-and-privacy-changes-in-v2-1-251
  source_release: claude-code-2026-08-28-v2-1-251-github-378586104-42ac2f96
  source_type: github_releases
  theme: safety-privacy
  title: 6 Safety and Privacy changes in v2.1.251
  type: change
related_changes:
- '[[Changes/GitHub Copilot CLI/2026-08-27-5-safety-and-privacy-changes-in-v1-0-81|5
  Safety and Privacy changes in v1.0.81]]'
- '[[Changes/Lovable/2026-08-27-restrict-external-invites-to-verified-email-domains|Restrict
  external invites to verified email domains]]'
- '[[Changes/Qoder/2026-08-27-harness-for-complex-tasks-qoder-s-harness-keeps-planning-execution-verification|Harness
  for complex tasks]]'
source_release: '[[Releases/Claude Code/claude-code-2026-08-28-v2-1-251-github-378586104-42ac2f96|claude-code-2026-08-28-v2-1-251-github-378586104-42ac2f96]]'
source_type: github_releases
theme: safety-privacy
title: 6 Safety and Privacy changes in v2.1.251
type: change
---

<!-- chronolog:begin region="header" -->
# 6 Safety and Privacy changes in v2.1.251

**Claude Code** · 2026-08-28 · [[Themes/safety-privacy|Safety and Privacy]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.251) · from [[Releases/Claude Code/claude-code-2026-08-28-v2-1-251-github-378586104-42ac2f96|v2.1.251]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Fixed file tools (Read, Write, Edit) following a symlink swapped inside the working directory after the permission check, which could read or write outside the approved location

> Fixed the Workflow tool reading (and quoting in errors) a `scriptPath` outside what the session may read before the permission check ran

> Fixed Bash permission checks auto-approving commands that assign an arithmetic expression to an integer shell variable (e.g. `OPTIND=1/0`, `RANDOM=2+2`); these now prompt for approval

> Changed Claude in Chrome so browser actions always go through Claude Code's permission checks, including in sessions with telemetry disabled, which previously used the Chrome extension's own prompts

> Changed how Bash command output files are created and read back when commands run in the sandbox, so a sandboxed command cannot redirect or replace them

> Changed server-managed settings that terminate sandbox TLS, route sandbox traffic through your own proxy, inject credentials, or weaken sandbox isolation to require approval before they apply

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.251
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-08-28-changed-analytics-to-no-longer-turn-off-before-sign-in-solely-because-managed-se|Changed analytics to no longer turn off before sign-in solely because managed…]] · Account and Access
- [[Changes/Claude Code/2026-08-28-added-a-per-session-prompt-cache-line-to-cost-hit-ratio-misses-tokens-re-cached|Added a per-session prompt-cache line to /cost…]] · Pricing Model
- [[Changes/Claude Code/2026-08-28-4-apps-and-integrations-changes-in-v2-1-251|4 Apps and Integrations changes in v2.1.251]] · Apps and Integrations
- [[Changes/Claude Code/2026-08-28-3-developer-workflow-changes-in-v2-1-251|3 Developer Workflow changes in v2.1.251]] · Developer Workflow
- [[Changes/Claude Code/2026-08-28-improved-retry-when-the-model-s-tool-call-is-malformed-the-broken-output-is-now|Improved retry when the model's tool call is malformed]] · Context Window
- [[Changes/Claude Code/2026-08-28-4-agent-mode-changes-in-v2-1-251|4 Agent Mode changes in v2.1.251]] · Agent Mode
- [[Changes/Claude Code/2026-08-28-added-a-spend-limit-bar-to-usage-and-a-rate-limits-spend-limit-status-line-field|Added a Spend limit bar to /usage and a rate_limits.spend_limit status line…]] · Interface Experience
- [[Changes/Claude Code/2026-08-28-5-model-support-changes-in-v2-1-251|5 Model Support changes in v2.1.251]] · Model Support
- [[Changes/Claude Code/2026-08-28-7-other-changes-in-v2-1-251|7 other changes in v2.1.251]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2026-08-27 · Qoder · [[Changes/Qoder/2026-08-27-harness-for-complex-tasks-qoder-s-harness-keeps-planning-execution-verification|Harness for complex tasks]]
- Later: 2026-08-28 · Kimi Code · [[Changes/Kimi Code/2026-08-28-web-fix-switching-the-permission-mode-in-one-session-changing-it-for-every-sessi|web: Fix switching the permission mode in one session changing it for every session]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-08-28-fe1922&body=Card%3A%20Changes%2FClaude%20Code%2F2026-08-28-6-safety-and-privacy-changes-in-v2-1-251.md%0ACard%20ID%3A%20claude-code-2026-08-28-fe1922%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.251%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->