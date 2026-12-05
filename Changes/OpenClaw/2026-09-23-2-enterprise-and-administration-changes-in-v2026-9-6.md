---
card_id: openclaw-2026-09-23-6edb55
date: '2026-09-23'
description: 'OpenClaw · 2026-09-23 · Enterprise and Administration: 2 changes in
  v2026.9.6 — The Windows installer can continue after a failed Node package-manager
  attempt…'
diffusion:
  first_in_tracked: '[[Changes/Notion/2020-01-14-export-members-as-csv-for-enterprise-plans-quickly-download-a-list-of-the-people|Export
    members as CSV (for Enterprise Plans) Quickly download a list of the people…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2444
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: enterprise-admin
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: f4815ada55e8c0dd826fdb90b47ae9f598db665bf70c2967f8a298e06a59f001
product: openclaw
product_name: OpenClaw
record:
  card_id: openclaw-2026-09-23-6edb55
  comparison: ''
  date: '2026-09-23'
  description: 'OpenClaw — v2026.9.6: 2 Enterprise and Administration changes'
  evidence:
  - quote: The Windows installer can continue after a failed Node package-manager
      attempt, trying the remaining options before downloading an official portable
      runtime into your user account. That portable recovery needs no administrator
      access, while setup still stops if it cannot validate a supported runtime. OpenClaw
      also recognizes supported JavaScript command-line launchers configured by their
      full path without requiring changes to Windows' executable-extension settings.
      See the installer guide for setup options.
    source_release: https://docs.openclaw.ai/releases/2026.9.6
  - quote: An administrator can explicitly link a stable channel account to an existing
      person with users.linkChannelIdentity , then inspect or remove links with users.listChannelIdentities
      and users.unlinkChannelIdentity . Linked people who already have effective administrator
      access can use owner-only channel commands without duplicate owner lists. Display
      names and session identity links do not establish this connection, and channel
      restrictions still apply. Links do not expand conversation visibility or give
      a group the administrator's authority. Demotion, unlinking, reassignment, or
      revocation blocks pending privileged actions; a replacement grant cannot revive
      the original request.
    source_release: https://docs.openclaw.ai/releases/2026.9.6
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: openclaw
  product_name: OpenClaw
  slug: 2-enterprise-and-administration-changes-in-v2026-9-6
  source_release: openclaw-2026-09-23-v2026-9-6-3f12c824
  source_type: openclaw_changelog
  theme: enterprise-admin
  title: 2 Enterprise and Administration changes in v2026.9.6
  type: change
related_changes:
- '[[Changes/Microsoft 365 Copilot/2026-09-23-people-skills-removal-and-deletion-admin-control-web-microsoft-365-copilot|People
  Skills - removal and deletion admin control Web (Microsoft 365 Copilot)]]'
- '[[Changes/Microsoft 365 Copilot/2026-09-23-new-dedicated-license-requests-page-in-microsoft-365-admin-center-web-microsoft|New
  dedicated License Requests page in Microsoft 365 Admin Center…]]'
- '[[Changes/Microsoft 365 Copilot/2026-09-23-unlocking-deeper-copilot-insights-with-enhanced-power-bi-filtering-web-microsoft|Unlocking
  Deeper Copilot Insights with Enhanced Power BI Filtering…]]'
source_release: '[[Releases/OpenClaw/openclaw-2026-09-23-v2026-9-6-3f12c824|openclaw-2026-09-23-v2026-9-6-3f12c824]]'
source_type: openclaw_changelog
theme: enterprise-admin
title: 2 Enterprise and Administration changes in v2026.9.6
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Enterprise and Administration changes in v2026.9.6

**OpenClaw** · 2026-09-23 · [[Themes/enterprise-admin|Enterprise and Administration]] · Digest · [Official source](https://docs.openclaw.ai/releases/2026.9.6) · from [[Releases/OpenClaw/openclaw-2026-09-23-v2026-9-6-3f12c824|v2026.9.6]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> The Windows installer can continue after a failed Node package-manager attempt, trying the remaining options before downloading an official portable runtime into your user account. That portable recovery needs no administrator access, while setup still stops if it cannot validate a supported runtime. OpenClaw also recognizes supported JavaScript command-line launchers configured by their full path without requiring changes to Windows' executable-extension settings. See the installer guide for setup options.

> An administrator can explicitly link a stable channel account to an existing person with users.linkChannelIdentity , then inspect or remove links with users.listChannelIdentities and users.unlinkChannelIdentity . Linked people who already have effective administrator access can use owner-only channel commands without duplicate owner lists. Display names and session identity links do not establish this connection, and channel restrictions still apply. Links do not expand conversation visibility or give a group the administrator's authority. Demotion, unlinking, reassignment, or revocation blocks pending privileged actions; a replacement grant cannot revive the original request.

Source: https://docs.openclaw.ai/releases/2026.9.6
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/OpenClaw/2026-09-23-50-safety-and-privacy-changes-in-v2026-9-6|50 Safety and Privacy changes in v2026.9.6]] · Safety and Privacy
- [[Changes/OpenClaw/2026-09-23-localization-maintenance-removes-entries-whose-interface-text-has-already-been-r|Localization maintenance removes entries whose interface text has already been…]] · Accessibility and Localization
- [[Changes/OpenClaw/2026-09-23-5-reliability-and-performance-changes-in-v2026-9-6|5 Reliability and Performance changes in v2026.9.6]] · Reliability and Performance
- [[Changes/OpenClaw/2026-09-23-2-image-generation-changes-in-v2026-9-6|2 Image Generation changes in v2026.9.6]] · Image Generation
- [[Changes/OpenClaw/2026-09-23-18-voice-and-audio-changes-in-v2026-9-6|18 Voice and Audio changes in v2026.9.6]] · Voice and Audio
- [[Changes/OpenClaw/2026-09-23-25-context-window-changes-in-v2026-9-6|25 Context Window changes in v2026.9.6]] · Context Window
- [[Changes/OpenClaw/2026-09-23-16-mobile-and-desktop-changes-in-v2026-9-6|16 Mobile and Desktop changes in v2026.9.6]] · Mobile and Desktop
- [[Changes/OpenClaw/2026-09-23-41-agent-mode-changes-in-v2026-9-6|41 Agent Mode changes in v2026.9.6]] · Agent Mode
- [[Changes/OpenClaw/2026-09-23-16-collaboration-changes-in-v2026-9-6|16 Collaboration changes in v2026.9.6]] · Collaboration
- [[Changes/OpenClaw/2026-09-23-15-editor-experience-changes-in-v2026-9-6|15 Editor Experience changes in v2026.9.6]] · Editor Experience
- [[Changes/OpenClaw/2026-09-23-31-developer-workflow-changes-in-v2026-9-6|31 Developer Workflow changes in v2026.9.6]] · Developer Workflow
- [[Changes/OpenClaw/2026-09-23-8-pricing-model-changes-in-v2026-9-6|8 Pricing Model changes in v2026.9.6]] · Pricing Model
- [[Changes/OpenClaw/2026-09-23-plugin-requested-answer-revisions-wait-for-session-history-to-become-available-a|Plugin-requested answer revisions wait for session history to become available…]] · Apps and Integrations
- [[Changes/OpenClaw/2026-09-23-6-files-and-data-changes-in-v2026-9-6|6 Files and Data changes in v2026.9.6]] · Files and Data
- [[Changes/OpenClaw/2026-09-23-58-apps-and-integrations-changes-in-v2026-9-6|58 Apps and Integrations changes in v2026.9.6]] · Apps and Integrations
- [[Changes/OpenClaw/2026-09-23-17-account-and-access-changes-in-v2026-9-6|17 Account and Access changes in v2026.9.6]] · Account and Access
- [[Changes/OpenClaw/2026-09-23-background-image-video-and-music-generation-can-complete-independently-of-the-re|Background image, video, and music generation can complete independently…]] · Reliability and Performance
- [[Changes/OpenClaw/2026-09-23-3-search-and-browsing-changes-in-v2026-9-6|3 Search and Browsing changes in v2026.9.6]] · Search and Browsing
- [[Changes/OpenClaw/2026-09-23-19-interface-experience-changes-in-v2026-9-6|19 Interface Experience changes in v2026.9.6]] · Interface Experience
- [[Changes/OpenClaw/2026-09-23-9-automation-and-scheduling-changes-in-v2026-9-6|9 Automation and Scheduling changes in v2026.9.6]] · Automation and Scheduling
- [[Changes/OpenClaw/2026-09-23-22-model-support-changes-in-v2026-9-6|22 Model Support changes in v2026.9.6]] · Model Support
- [[Changes/OpenClaw/2026-09-23-119-other-changes-in-v2026-9-6|119 other changes in v2026.9.6]] · Other changes
- [[Changes/OpenClaw/2026-09-23-23-memory-and-personalization-changes-in-v2026-9-6|23 other changes in v2026.9.6]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Enterprise and Administration

- Earlier: 2026-09-23 · Microsoft 365 Copilot · [[Changes/Microsoft 365 Copilot/2026-09-23-unlocking-deeper-copilot-insights-with-enhanced-power-bi-filtering-web-microsoft|Unlocking Deeper Copilot Insights with Enhanced Power BI Filtering…]]
- Later: 2026-09-24 · Lovable · [[Changes/Lovable/2026-09-24-see-which-credit-limit-applies-to-each-member-in-the-people-export|See which credit limit applies to each member in the People export]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-01-14 · Notion · [[Changes/Notion/2020-01-14-export-members-as-csv-for-enterprise-plans-quickly-download-a-list-of-the-people|Export members as CSV (for Enterprise Plans) Quickly download a list of the people…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20openclaw-2026-09-23-6edb55&body=Card%3A%20Changes%2FOpenClaw%2F2026-09-23-2-enterprise-and-administration-changes-in-v2026-9-6.md%0ACard%20ID%3A%20openclaw-2026-09-23-6edb55%0ASource%3A%20https%3A%2F%2Fdocs.openclaw.ai%2Freleases%2F2026.9.6%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->