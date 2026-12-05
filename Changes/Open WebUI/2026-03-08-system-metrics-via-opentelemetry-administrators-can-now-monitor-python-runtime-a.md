---
card_id: open-webui-2026-03-08-ba0d6d
date: '2026-03-08'
description: "Open WebUI · 2026-03-08 · Reliability and Performance: \U0001F4E1 **System
  metrics via OpenTelemetry.** Administrators can now monitor Python runtime and system
  metrics…"
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-11-19-opening-projects-is-now-much-faster|Opening
    Projects is now much faster]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2666
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: reliability-performance
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: 3a9867d8732e8d486a5f9624bcd2be2ad1185db1cb515d2809944f00f24b5cca
product: open-webui
product_name: Open WebUI
record:
  card_id: open-webui-2026-03-08-ba0d6d
  comparison: ''
  date: '2026-03-08'
  description: "Open WebUI — v0.8.9: \U0001F4E1 **System metrics via OpenTelemetry.**
    Administrators can now monitor Python runtime and system metrics including CPU,
    memory, garbage collection, and thread counts through the existing OpenTelemetry
    pipeline. [#22265](https://github.com/open-webui/open-webui/pull/22265)"
  evidence:
  - quote: "\U0001F4E1 **System metrics via OpenTelemetry.** Administrators can now
      monitor Python runtime and system metrics including CPU, memory, garbage collection,
      and thread counts through the existing OpenTelemetry pipeline. [#22265](https://github.com/open-webui/open-webui/pull/22265)"
    source_release: https://github.com/open-webui/open-webui/releases/tag/v0.8.9
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: open-webui
  product_name: Open WebUI
  slug: system-metrics-via-opentelemetry-administrators-can-now-monitor-python-runtime-a
  source_release: open-webui-2026-03-08-v0-8-9-github-294335564-7bdc11cb
  source_type: github_releases
  theme: reliability-performance
  theme_resolution: evidence-bound-semantic-review-v1
  theme_review:
    rationale: CPU, memory, garbage collection and threads are runtime metrics.
    reviewed_on: '2026-11-10'
    reviewer: Codex · archived-evidence semantic review
    source_sha256: 05864386a18117bdc8e6a7809e9b6ef626e245c68a89e60239b2971b61b3f6c1
    theme: reliability-performance
  title: "\U0001F4E1 **System metrics via OpenTelemetry.** Administrators can now
    monitor Python…"
  type: change
related_changes:
- '[[Changes/OpenCode/2026-03-06-core-stop-leaking-fsmonitor-daemons-that-caused-60gb-of-committed-memory-after-r|Core
  Stop leaking fsmonitor daemons that caused 60GB+ of committed memory after…]]'
- '[[Changes/Devin/2026-03-07-various-bug-fixes-performance-improvements-and-visual-polish-across-the-platform|Various
  bug fixes, performance improvements, and visual polish across the platform]]'
- '[[Changes/OpenCode/2026-03-07-core-speed-up-share-loads|Core Speed up share loads]]'
source_release: '[[Releases/Open WebUI/open-webui-2026-03-08-v0-8-9-github-294335564-7bdc11cb|open-webui-2026-03-08-v0-8-9-github-294335564-7bdc11cb]]'
source_type: github_releases
theme: reliability-performance
title: "\U0001F4E1 System metrics via OpenTelemetry. Administrators can now monitor
  Python…"
type: change
---

<!-- chronolog:begin region="header" -->
# 📡 **System metrics via OpenTelemetry.** Administrators can now monitor Python…

**Open WebUI** · 2026-03-08 · [[Themes/reliability-performance|Reliability and Performance]] · [Official source](https://github.com/open-webui/open-webui/releases/tag/v0.8.9) · from [[Releases/Open WebUI/open-webui-2026-03-08-v0-8-9-github-294335564-7bdc11cb|v0.8.9]]

Theme classification reviewed: 2026-11-10 · Codex · archived-evidence semantic review. This is not a capability launch-date review.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> 📡 **System metrics via OpenTelemetry.** Administrators can now monitor Python runtime and system metrics including CPU, memory, garbage collection, and thread counts through the existing OpenTelemetry pipeline. [#22265](https://github.com/open-webui/open-webui/pull/22265)
>
> Source: https://github.com/open-webui/open-webui/releases/tag/v0.8.9
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Open WebUI/2026-03-08-image-generation-in-temporary-chats-generated-images-now-display-correctly-in-te|🖌️ Image generation in temporary chats. Generated images now display correctly…]] · Image Generation
- [[Changes/Open WebUI/2026-03-08-2-context-window-changes-in-v0-8-9|2 Context Window changes in v0.8.9]] · Context Window
- [[Changes/Open WebUI/2026-03-08-microsoft-oauth-refresh-token-fix-fixed-a-bug-where-microsoft-oauth-refresh-toke|🔐 Microsoft OAuth refresh token fix. Fixed a bug where Microsoft OAuth refresh…]] · Account and Access
- [[Changes/Open WebUI/2026-03-08-17-developer-workflow-changes-in-v0-8-9|17 Developer Workflow changes in v0.8.9]] · Developer Workflow
- [[Changes/Open WebUI/2026-03-08-5-interface-experience-changes-in-v0-8-9|5 Interface Experience changes in v0.8.9]] · Interface Experience
- [[Changes/Open WebUI/2026-03-08-2-voice-and-audio-changes-in-v0-8-9|2 Voice and Audio changes in v0.8.9]] · Voice and Audio
- [[Changes/Open WebUI/2026-03-08-android-photo-capture-fixed-an-issue-where-the-first-photo-taken-in-chat-appeare|📷 Android photo capture. Fixed an issue where the first photo taken in chat…]] · Files and Data
- [[Changes/Open WebUI/2026-03-08-2-search-and-browsing-changes-in-v0-8-9|2 Search and Browsing changes in v0.8.9]] · Search and Browsing
- [[Changes/Open WebUI/2026-03-08-open-terminal-html-editing-users-can-now-edit-html-source-files-in-open-terminal|✏️ Open Terminal HTML editing. Users can now edit HTML source files in Open…]] · Editor Experience
- [[Changes/Open WebUI/2026-03-08-artifacts-reactive-loop-fix-fixed-an-infinite-reactive-loop-in-chat-when-artifac|♾️ Artifacts reactive loop fix. Fixed an infinite reactive loop in chat…]] · Automation and Scheduling
- [[Changes/Open WebUI/2026-03-08-13-reliability-and-performance-changes-in-v0-8-9|13 Reliability and Performance changes in v0.8.9]] · Reliability and Performance
- [[Changes/Open WebUI/2026-03-08-9-model-support-changes-in-v0-8-9|9 Model Support changes in v0.8.9]] · Model Support
- [[Changes/Open WebUI/2026-03-08-open-terminal-permission-fix-open-terminal-is-now-visible-without-requiring-allo|🖥️ Open Terminal permission fix. Open Terminal is now visible without requiring…]] · Safety and Privacy
- [[Changes/Open WebUI/2026-03-08-14-other-changes-in-v0-8-9|14 other changes in v0.8.9]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Reliability and Performance

- Earlier: 2026-03-07 · OpenCode · [[Changes/OpenCode/2026-03-07-core-speed-up-share-loads|Core Speed up share loads]]
- Later: 2026-03-09 · Google Antigravity · [[Changes/Google Antigravity/2026-03-09-stability-and-ui-improvements|Stability and UI improvements]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-11-19 · Descript · [[Changes/Descript/2018-11-19-opening-projects-is-now-much-faster|Opening Projects is now much faster]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20open-webui-2026-03-08-ba0d6d&body=Card%3A%20Changes%2FOpen%20WebUI%2F2026-03-08-system-metrics-via-opentelemetry-administrators-can-now-monitor-python-runtime-a.md%0ACard%20ID%3A%20open-webui-2026-03-08-ba0d6d%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopen-webui%2Fopen-webui%2Freleases%2Ftag%2Fv0.8.9%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->