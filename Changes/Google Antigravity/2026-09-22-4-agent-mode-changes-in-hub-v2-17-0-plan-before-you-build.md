---
card_id: google-antigravity-2026-09-22-e4d659
date: '2026-09-22'
description: 'Google Antigravity · 2026-09-22 · Agent Mode: 4 changes in HUB v2.17.0
  — Plan before you build — Custom agents can declare their own hooks. A Markdown
  agent…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1174
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 4c8a9f26f113fa8fc3201dd4eaa8a0acc7a95da30902aedfda2dcc131940a7e0
product: google-antigravity
product_name: Google Antigravity
record:
  card_id: google-antigravity-2026-09-22-e4d659
  comparison: ''
  date: '2026-09-22'
  description: 'Google Antigravity — HUB v2.17.0 — Plan before you build: 4 Agent
    Mode changes'
  evidence:
  - quote: 'Custom agents can declare their own hooks. A Markdown agent can list hook
      files in its front matter with a hooks: entry. Paths may be relative to the
      agent, relative to the project, or absolute.'
    source_release: https://antigravity.google/releases?tab=hub&version=2.17.0
  - quote: Rules no longer crowd out everything else. Rules get their own 20,000-token
      budget, so a large rules file stops pushing your skills, subagents and MCP tools
      out of the agent's context. A rule over budget is listed by file path and description
      for the agent to open when relevant, instead of being cut short.
    source_release: https://antigravity.google/releases?tab=hub&version=2.17.0
  - quote: Custom rules, workflows and agents load on large projects. They no longer
      report a load failure when scanning your project folders takes more than three
      seconds; the timeout is now fifteen seconds, matching what skills already had.
    source_release: https://antigravity.google/releases?tab=hub&version=2.17.0
  - quote: /btw keeps your agent. A side question runs with the same agent and settings
      as the conversation you asked it in, instead of falling back to the default
      agent.
    source_release: https://antigravity.google/releases?tab=hub&version=2.17.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: google-antigravity
  product_name: Google Antigravity
  slug: 4-agent-mode-changes-in-hub-v2-17-0-plan-before-you-build
  source_release: google-antigravity-2026-09-22-rel-hub-2-17-0-0461611e
  source_type: antigravity_changelog
  theme: agent-mode
  title: 4 Agent Mode changes in HUB v2.17.0 — Plan before you build
  type: change
related_changes:
- '[[Changes/GitHub Copilot CLI/2026-09-22-2-agent-mode-changes-in-v1-0-88|2 Agent
  Mode changes in v1.0.88]]'
- '[[Changes/Google Antigravity/2026-09-22-windows-subsystem-for-linux-office-attachments-and-live-subagent-cards|Windows
  Subsystem for Linux, Office attachments, and live subagent cards]]'
- '[[Changes/Google Antigravity/2026-09-22-2-agent-mode-changes-in-hub-v2-16-0-windows-subsystem|2
  Agent Mode changes in HUB v2.16.0 — Windows Subsystem…]]'
source_release: '[[Releases/Google Antigravity/google-antigravity-2026-09-22-rel-hub-2-17-0-0461611e|google-antigravity-2026-09-22-rel-hub-2-17-0-0461611e]]'
source_type: antigravity_changelog
theme: agent-mode
title: 4 Agent Mode changes in HUB v2.17.0 — Plan before you build
type: change
---

<!-- chronolog:begin region="header" -->
# 4 Agent Mode changes in HUB v2.17.0 — Plan before you build

**Google Antigravity** · 2026-09-22 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://antigravity.google/releases?tab=hub&version=2.17.0) · from [[Releases/Google Antigravity/google-antigravity-2026-09-22-rel-hub-2-17-0-0461611e|HUB v2.17.0 — Plan before you build]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Custom agents can declare their own hooks. A Markdown agent can list hook files in its front matter with a hooks: entry. Paths may be relative to the agent, relative to the project, or absolute.

> Rules no longer crowd out everything else. Rules get their own 20,000-token budget, so a large rules file stops pushing your skills, subagents and MCP tools out of the agent's context. A rule over budget is listed by file path and description for the agent to open when relevant, instead of being cut short.

> Custom rules, workflows and agents load on large projects. They no longer report a load failure when scanning your project folders takes more than three seconds; the timeout is now fifteen seconds, matching what skills already had.

> /btw keeps your agent. A side question runs with the same agent and settings as the conversation you asked it in, instead of falling back to the default agent.

Source: https://antigravity.google/releases?tab=hub&version=2.17.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Google Antigravity/2026-09-22-4-interface-experience-changes-in-hub-v2-17-0-plan-before-you-build|4 Interface Experience changes in HUB v2.17.0 — Plan before you build]] · Interface Experience
- [[Changes/Google Antigravity/2026-09-22-fewer-link-cards-you-did-not-ask-for-the-agent-surfaces-a-link-card-in-the-conve|Fewer link cards you did not ask for]] · Files and Data
- [[Changes/Google Antigravity/2026-09-22-2-model-support-changes-in-hub-v2-17-0-plan-before-you-build|2 Model Support changes in HUB v2.17.0 — Plan before you build]] · Model Support
- [[Changes/Google Antigravity/2026-09-22-right-clicking-an-image-caption-or-an-enlarged-image-no-longer-pops-open-the-thu|Right-clicking an image caption or an enlarged image no longer pops open…]] · Voice and Audio
- [[Changes/Google Antigravity/2026-09-22-plan-before-you-build|Plan before you build]] · Agent Mode
- [[Changes/Google Antigravity/2026-09-22-8-other-changes-in-hub-v2-17-0-plan-before-you-build|8 other changes in HUB v2.17.0 — Plan before you build]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-09-22 · Google Antigravity · [[Changes/Google Antigravity/2026-09-22-2-agent-mode-changes-in-hub-v2-16-0-windows-subsystem|2 Agent Mode changes in HUB v2.16.0 — Windows Subsystem…]]
- Later: 2026-09-22 · OpenHands · [[Changes/OpenHands/2026-09-22-docs-refresh-agents-md-guidance-by-all-hands-bot-in-https-github-com-openhands-o|docs: refresh AGENTS.md guidance]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20google-antigravity-2026-09-22-e4d659&body=Card%3A%20Changes%2FGoogle%20Antigravity%2F2026-09-22-4-agent-mode-changes-in-hub-v2-17-0-plan-before-you-build.md%0ACard%20ID%3A%20google-antigravity-2026-09-22-e4d659%0ASource%3A%20https%3A%2F%2Fantigravity.google%2Freleases%3Ftab%3Dhub%26version%3D2.17.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->