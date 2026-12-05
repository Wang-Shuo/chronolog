---
card_id: cursor-2026-02-17-2e9f42
date: '2026-02-17'
description: 'Cursor · 2026-02-17 · Safety and Privacy: The sandbox now supports granular
  network access controls, as well as controls for access to directories and files
  on…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2030
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: paradigm-shift
kind: launch
machine_hash: 7cd751eeb064edc2d1c68036bf7fbda66d1554af8b65304b1bcf11059495bc31
product: cursor
product_name: Cursor
record:
  ai_generated: true
  card_id: cursor-2026-02-17-2e9f42
  comparison: ''
  confidence: low
  date: '2026-02-17'
  description: 'Cursor — Plugins, Sandbox Access Controls, and Async Subagents: The
    sandbox now supports granular network access controls, as well as controls for
    access to directories and files on your local filesystem. Define exactly which
    domains the agent is allowed to reach while running sandboxed commands:'
  evidence:
  - quote: 'The sandbox now supports granular network access controls, as well as
      controls for access to directories and files on your local filesystem. Define
      exactly which domains the agent is allowed to reach while running sandboxed
      commands:'
    source_release: https://cursor.com/changelog/2-5
  - quote: 'User config only: restricted to domains in your sandbox.json'
    source_release: https://cursor.com/changelog/2-5
  - quote: 'User config with defaults: restricted to your allowlist plus Cursor''s
      built-in defaults'
    source_release: https://cursor.com/changelog/2-5
  - quote: 'Allow all: unrestricted network access within the sandbox'
    source_release: https://cursor.com/changelog/2-5
  - quote: Admins on the Enterprise plan can enforce network allowlists and denylists
      from the admin dashboard, ensuring organization-wide egress policies apply to
      all agent sandbox sessions.
    source_release: https://cursor.com/changelog/2-5
  extractor_version: fallback-v5
  impact: paradigm-shift
  kind: launch
  product: cursor
  product_name: Cursor
  slug: sandbox-network-access-controls
  source_release: cursor-2026-02-17-2-5-https-cursor-com-changelog-2-5-82892320
  source_type: cursor_changelog
  theme: safety-privacy
  theme_matches: []
  theme_resolution: manual-semantic-rule-v2
  title: Sandbox network access controls
  type: change
related_changes:
- "[[Changes/Open WebUI/2026-02-14-public-sharing-security-fix-fixed-a-security-issue-where-users-with-write-access|\U0001F6E1️
  Public sharing security fix. Fixed a security issue where users with write…]]"
- '[[Changes/Claude Code/2026-02-17-vscode-improved-permission-destination-choice-project-user-session-to-persist-ac|VSCode
  Improved permission destination choice (project/user/session) to persist…]]'
- '[[Changes/Codex CLI/2026-02-17-9-safety-and-privacy-changes-in-rust-v0-102-0|9
  Safety and Privacy changes in rust-v0.102.0]]'
source_release: '[[Releases/Cursor/cursor-2026-02-17-2-5-https-cursor-com-changelog-2-5-82892320|cursor-2026-02-17-2-5-https-cursor-com-changelog-2-5-82892320]]'
source_type: cursor_changelog
theme: safety-privacy
title: Sandbox network access controls
type: change
---

<!-- chronolog:begin region="header" -->
# Sandbox network access controls

**Cursor** · 2026-02-17 · [[Themes/safety-privacy|Safety and Privacy]] · Launch · [Official source](https://cursor.com/changelog/2-5) · from [[Releases/Cursor/cursor-2026-02-17-2-5-https-cursor-com-changelog-2-5-82892320|Plugins, Sandbox Access Controls, and Async Subagents]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> The sandbox now supports granular network access controls, as well as controls for access to directories and files on your local filesystem. Define exactly which domains the agent is allowed to reach while running sandboxed commands:
>
> User config only: restricted to domains in your sandbox.json
>
> User config with defaults: restricted to your allowlist plus Cursor's built-in defaults
>
> Allow all: unrestricted network access within the sandbox
>
> Admins on the Enterprise plan can enforce network allowlists and denylists from the admin dashboard, ensuring organization-wide egress policies apply to all agent sandbox sessions.
>
> Source: https://cursor.com/changelog/2-5
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Cursor/2026-02-17-async-subagents|Async subagents]] · Agent Mode
- [[Changes/Cursor/2026-02-17-plugins-on-the-cursor-marketplace-0cef65|Plugins on the Cursor Marketplace]] · Apps and Integrations
- [[Changes/Cursor/2026-02-17-manual-edits-no-longer-create-in-line-diffs|Manual edits no longer create in-line diffs]] · Editor Experience
- [[Changes/Cursor/2026-02-17-removed-auto-accept-on-commit-setting-so-pending-diffs-are-automatically-accepte|Removed Auto-Accept on Commit setting so pending diffs are automatically accepted…]] · Developer Workflow
- [[Changes/Cursor/2026-02-17-3-interface-experience-changes-in-2-5|3 Interface Experience changes in 2.5]] · Interface Experience
- [[Changes/Cursor/2026-02-17-agents-can-now-search-past-conversations-and-use-chat-history-as-context|Agents can now search past conversations and use chat history as context]] · Context Window
- [[Changes/Cursor/2026-02-17-3-safety-and-privacy-changes-in-2-5|3 Safety and Privacy changes in 2.5]] · Safety and Privacy
- [[Changes/Cursor/2026-02-17-6-agent-mode-changes-in-2-5|6 Agent Mode changes in 2.5]] · Agent Mode
- [[Changes/Cursor/2026-02-17-this-release-introduces-plugins-for-extending-cursor-improvements-to-core-agent|Cursor introduces plugins for extending Cursor, improvements to core agent…]] · Agent Mode
- [[Changes/Cursor/2026-02-17-2-reliability-and-performance-changes-in-2-5|2 Reliability and Performance changes in 2.5]] · Reliability and Performance
- [[Changes/Cursor/2026-02-17-the-global-ignore-list-is-now-empty-by-default-to-fix-sandboxing-issues-existing|The global ignore list is now empty by default to fix sandboxing issues]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2026-02-17 · Codex CLI · [[Changes/Codex CLI/2026-02-17-9-safety-and-privacy-changes-in-rust-v0-102-0|9 Safety and Privacy changes in rust-v0.102.0]]
- Later: 2026-02-18 · Claude Code · [[Changes/Claude Code/2026-02-18-2-safety-and-privacy-changes-in-v2-1-47|2 Safety and Privacy changes in v2.1.47]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20cursor-2026-02-17-2e9f42&body=Card%3A%20Changes%2FCursor%2F2026-02-17-sandbox-network-access-controls.md%0ACard%20ID%3A%20cursor-2026-02-17-2e9f42%0ASource%3A%20https%3A%2F%2Fcursor.com%2Fchangelog%2F2-5%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->