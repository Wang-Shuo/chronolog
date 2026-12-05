---
card_id: windsurf-2026-08-13-2968e5
date: '2026-08-13'
description: 'Windsurf · 2026-08-13 · Automation and Scheduling: Faster sidebar for
  users with thousands of cached sessions: filtering, space grouping, and sorting
  now only…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-change-gain-with-volume-automation|Change
    gain, with volume automation]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2521
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: automation-scheduling
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: launch
machine_hash: 780b912d0d4a38324708f2a0cb641db05256893104ef9208449dd3aedb19c550
product: windsurf
product_name: Windsurf
record:
  card_id: windsurf-2026-08-13-2968e5
  comparison: ''
  date: '2026-08-13'
  description: 'Windsurf — v3.7.25: Faster sidebar for users with thousands of cached
    sessions: filtering, space grouping, and sorting now only process the sessions
    actually fetched for display, eliminating multi-second lag after "Reload Window"
    or while scrolling.'
  evidence:
  - quote: 'Faster sidebar for users with thousands of cached sessions: filtering,
      space grouping, and sorting now only process the sessions actually fetched for
      display, eliminating multi-second lag after "Reload Window" or while scrolling.'
    source_release: https://docs.devin.ai/desktop/changelog#v3-7-25
  - quote: 'Sessions appear immediately on startup: the agent sidebar and the Sessions
      board and list views are pre-populated from a per-session cache while the first
      session list request is still in flight. Mode and model selections, per-turn
      stats footers, turn and Fast Context feedback indicators, and pending in-editor
      diff review state now refresh from the server instead of being restored across
      restarts.'
    source_release: https://docs.devin.ai/desktop/changelog#v3-7-25
  - quote: Automation and scheduled sessions are filtered on the server when the connector
      supports it, and fall back to the local filter otherwise.
    source_release: https://docs.devin.ai/desktop/changelog#v3-7-25
  extractor_version: fallback-v5
  impact: incremental
  kind: launch
  product: windsurf
  product_name: Windsurf
  slug: devin-desktop
  source_release: windsurf-2026-08-13-v3-7-25-ed4fb4e7
  source_type: windsurf_changelog
  theme: automation-scheduling
  theme_resolution: semantic-boundary-review-v1
  title: Devin Desktop
  type: change
related_changes:
- '[[Changes/Claude Code/2026-08-13-pasted-and-clipboard-images-are-read-without-blocking-the-event-loop|Pasted
  and clipboard images are read without blocking the event loop]]'
- '[[Changes/OpenHands/2026-08-13-chore-bump-sdk-deps-software-agent-sdk-1-42-1-automation-1-7-1-typescript-client|chore:
  bump SDK deps…]]'
- '[[Changes/Suno/2026-08-13-automation-change-your-effect-parameters-over-time-to-breathe-life-into-your-fin|Automation:
  Change your effect parameters over time to breathe life into your final mix]]'
source_release: '[[Releases/Windsurf/windsurf-2026-08-13-v3-7-25-ed4fb4e7|windsurf-2026-08-13-v3-7-25-ed4fb4e7]]'
source_type: windsurf_changelog
theme: automation-scheduling
title: Devin Desktop
type: change
---

<!-- chronolog:begin region="header" -->
# Devin Desktop

**Windsurf** · 2026-08-13 · [[Themes/automation-scheduling|Automation and Scheduling]] · Launch · [Official source](https://docs.devin.ai/desktop/changelog#v3-7-25) · from [[Releases/Windsurf/windsurf-2026-08-13-v3-7-25-ed4fb4e7|v3.7.25]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Faster sidebar for users with thousands of cached sessions: filtering, space grouping, and sorting now only process the sessions actually fetched for display, eliminating multi-second lag after "Reload Window" or while scrolling.
>
> Sessions appear immediately on startup: the agent sidebar and the Sessions board and list views are pre-populated from a per-session cache while the first session list request is still in flight. Mode and model selections, per-turn stats footers, turn and Fast Context feedback indicators, and pending in-editor diff review state now refresh from the server instead of being restored across restarts.
>
> Automation and scheduled sessions are filtered on the server when the connector supports it, and fall back to the local filter otherwise.
>
> Source: https://docs.devin.ai/desktop/changelog#v3-7-25
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Windsurf/2026-08-13-devin-local|Devin Local]] · Collaboration
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Automation and Scheduling

- Earlier: 2026-08-13 · Suno · [[Changes/Suno/2026-08-13-automation-change-your-effect-parameters-over-time-to-breathe-life-into-your-fin|Automation: Change your effect parameters over time to breathe life into your final mix]]
- Later: 2026-08-14 · Cline · [[Changes/Cline/2026-08-14-stop-two-cline-installations-on-different-builds-from-shutting-each-other-s-hub|Stop two Cline installations on different builds from shutting each other's Hub…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-change-gain-with-volume-automation|Change gain, with volume automation]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20windsurf-2026-08-13-2968e5&body=Card%3A%20Changes%2FWindsurf%2F2026-08-13-devin-desktop.md%0ACard%20ID%3A%20windsurf-2026-08-13-2968e5%0ASource%3A%20https%3A%2F%2Fdocs.devin.ai%2Fdesktop%2Fchangelog%23v3-7-25%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->