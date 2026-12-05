---
card_id: claude-code-2026-09-08-7a773a
date: '2026-09-08'
description: 'Claude Code · 2026-09-08 · Apps and Integrations: 4 changes in v2.1.265
  — Added support for pointing `--plugin-dir` at a folder of plugins: each child folder…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2825
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: de7b8d074e7a033c9ea0f3005a8cb86dbfd62101a70b212e373b5ac98aa2d5fd
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-09-08-7a773a
  comparison: ''
  date: '2026-09-08'
  description: 'Claude Code — v2.1.265: 4 Apps and Integrations changes'
  evidence:
  - quote: 'Added support for pointing `--plugin-dir` at a folder of plugins: each
      child folder with a manifest loads, and children added or removed while running
      are picked up'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.265
  - quote: 'Improved slash commands typed mid-prompt: matches now show in a list (Tab
      opens it outside fullscreen) instead of a single suggestion, and a plugin skill
      is now found by its bare name'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.265
  - quote: Changed plugin display metadata to prefer the marketplace entry over `plugin.json`
      on the Installed tab and `claude plugin details`, filling gaps from `plugin.json`
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.265
  - quote: Changed Claude apps gateway sessions to export OpenTelemetry directly to
      a collector the gateway's managed settings name in `OTEL_EXPORTER_OTLP_ENDPOINT`,
      instead of through the gateway's relay; sessions without a named collector still
      use the relay
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.265
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 4-apps-and-integrations-changes-in-v2-1-265
  source_release: claude-code-2026-09-08-v2-1-265-github-384990084-dc34b405
  source_type: github_releases
  theme: apps-integrations
  title: 4 Apps and Integrations changes in v2.1.265
  type: change
related_changes:
- '[[Changes/OpenClaw/2026-09-05-35-apps-and-integrations-changes-in-v2026-9-2|35
  Apps and Integrations changes in v2026.9.2]]'
- '[[Changes/Lovable/2026-09-07-connect-your-app-to-gong|Connect your app to Gong]]'
- '[[Changes/Lovable/2026-09-07-connector-forms-are-split-into-collapsible-sections|Connector
  forms are split into collapsible sections]]'
source_release: '[[Releases/Claude Code/claude-code-2026-09-08-v2-1-265-github-384990084-dc34b405|claude-code-2026-09-08-v2-1-265-github-384990084-dc34b405]]'
source_type: github_releases
theme: apps-integrations
title: 4 Apps and Integrations changes in v2.1.265
type: change
---

<!-- chronolog:begin region="header" -->
# 4 Apps and Integrations changes in v2.1.265

**Claude Code** · 2026-09-08 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.265) · from [[Releases/Claude Code/claude-code-2026-09-08-v2-1-265-github-384990084-dc34b405|v2.1.265]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added support for pointing `--plugin-dir` at a folder of plugins: each child folder with a manifest loads, and children added or removed while running are picked up

> Improved slash commands typed mid-prompt: matches now show in a list (Tab opens it outside fullscreen) instead of a single suggestion, and a plugin skill is now found by its bare name

> Changed plugin display metadata to prefer the marketplace entry over `plugin.json` on the Installed tab and `claude plugin details`, filling gaps from `plugin.json`

> Changed Claude apps gateway sessions to export OpenTelemetry directly to a collector the gateway's managed settings name in `OTEL_EXPORTER_OTLP_ENDPOINT`, instead of through the gateway's relay; sessions without a named collector still use the relay

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.265
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-09-08-3-safety-and-privacy-changes-in-v2-1-265|3 Safety and Privacy changes in v2.1.265]] · Safety and Privacy
- [[Changes/Claude Code/2026-09-08-2-account-and-access-changes-in-v2-1-265|2 Account and Access changes in v2.1.265]] · Account and Access
- [[Changes/Claude Code/2026-09-08-2-developer-workflow-changes-in-v2-1-265|2 Developer Workflow changes in v2.1.265]] · Developer Workflow
- [[Changes/Claude Code/2026-09-08-improved-workflows-agent-detail-tool-calls-are-marked-running-failed-or-done-the|Improved /workflows agent detail]] · Agent Mode
- [[Changes/Claude Code/2026-09-08-6-other-changes-in-v2-1-265|6 other changes in v2.1.265]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-09-07 · Lovable · [[Changes/Lovable/2026-09-07-connector-forms-are-split-into-collapsible-sections|Connector forms are split into collapsible sections]]
- Later: 2026-09-08 · OpenClaw · [[Changes/OpenClaw/2026-09-08-23-apps-and-integrations-changes-in-v2026-9-3|23 Apps and Integrations changes in v2026.9.3]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-09-08-7a773a&body=Card%3A%20Changes%2FClaude%20Code%2F2026-09-08-4-apps-and-integrations-changes-in-v2-1-265.md%0ACard%20ID%3A%20claude-code-2026-09-08-7a773a%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.265%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->