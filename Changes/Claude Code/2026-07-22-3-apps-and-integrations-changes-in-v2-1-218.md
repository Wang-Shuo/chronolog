---
card_id: claude-code-2026-07-22-7ebd31
date: '2026-07-22'
description: 'Claude Code · 2026-07-22 · Apps and Integrations: 3 changes in v2.1.218
  — Added HTTP status and error text to `claude mcp list` and `/mcp` when a server
  fails…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2777
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: d69b279e112e314df243f376aa4bb5bbceefe261ffb349c80bc351e598b71562
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-07-22-7ebd31
  comparison: ''
  date: '2026-07-22'
  description: 'Claude Code — v2.1.218: 3 Apps and Integrations changes'
  evidence:
  - quote: Added HTTP status and error text to `claude mcp list` and `/mcp` when a
      server fails to connect, and a warning for MCP config values with hidden leading
      or trailing whitespace
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.218
  - quote: Changed agent markdown files to reject agent names containing `:`, which
      is reserved for plugin namespacing
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.218
  - quote: Added `yes`/`no`/`on`/`off`/`1`/`0` (case-insensitive) as accepted values
      for skill and plugin frontmatter booleans, alongside `true`/`false`
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.218
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 3-apps-and-integrations-changes-in-v2-1-218
  source_release: claude-code-2026-07-22-v2-1-218-github-358276841-57d73db4
  source_type: github_releases
  theme: apps-integrations
  title: 3 Apps and Integrations changes in v2.1.218
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-07-21-44-apps-and-integrations-changes-in-rust-v0-145-0|44
  Apps and Integrations changes in rust-v0.145.0]]'
- '[[Changes/Lovable/2026-07-21-app-connectors-apify-and-tally|App connectors: Apify
  and Tally]]'
- '[[Changes/v0/2026-07-21-3-apps-and-integrations-changes-in-slash-commands-the-shopify|3
  Apps and Integrations changes in Slash commands, the Shopify…]]'
source_release: '[[Releases/Claude Code/claude-code-2026-07-22-v2-1-218-github-358276841-57d73db4|claude-code-2026-07-22-v2-1-218-github-358276841-57d73db4]]'
source_type: github_releases
theme: apps-integrations
title: 3 Apps and Integrations changes in v2.1.218
type: change
---

<!-- chronolog:begin region="header" -->
# 3 Apps and Integrations changes in v2.1.218

**Claude Code** · 2026-07-22 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.218) · from [[Releases/Claude Code/claude-code-2026-07-22-v2-1-218-github-358276841-57d73db4|v2.1.218]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added HTTP status and error text to `claude mcp list` and `/mcp` when a server fails to connect, and a warning for MCP config values with hidden leading or trailing whitespace

> Changed agent markdown files to reject agent names containing `:`, which is reserved for plugin namespacing

> Added `yes`/`no`/`on`/`off`/`1`/`0` (case-insensitive) as accepted values for skill and plugin frontmatter booleans, alongside `true`/`false`

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.218
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-07-22-changed-plan-mode-with-auto-to-no-longer-prompt-for-bash-commands-the-static-ana|Changed plan mode with auto to no longer prompt for Bash commands the static…]] · Agent Mode
- [[Changes/Claude Code/2026-07-22-changed-server-managed-settings-so-benign-feature-and-cost-toggles-no-longer-tri|Changed server-managed settings so benign feature and cost toggles no longer trigger…]] · Pricing Model
- [[Changes/Claude Code/2026-07-22-3-safety-and-privacy-changes-in-v2-1-218|3 Safety and Privacy changes in v2.1.218]] · Safety and Privacy
- [[Changes/Claude Code/2026-07-22-added-an-announcement-when-fast-mode-changes-as-a-result-of-switching-models-via|Added an announcement when fast mode changes as a result of switching models…]] · Model Support
- [[Changes/Claude Code/2026-07-22-changed-deep-research-to-start-only-when-invoked-manually-claude-no-longer-launc|Changed /deep-research to start only when invoked manually]] · Search and Browsing
- [[Changes/Claude Code/2026-07-22-added-screen-reader-announcements-of-deleted-text-for-word-and-line-deletions-op|Added screen-reader announcements of deleted text for word and line deletions…]] · Accessibility and Localization
- [[Changes/Claude Code/2026-07-22-changed-code-review-to-run-as-a-background-subagent-so-review-work-no-longer-fil|Changed /code-review to run as a background subagent, so review work no longer…]] · Developer Workflow
- [[Changes/Claude Code/2026-07-22-changed-skills-with-context-fork-to-run-in-the-background-by-default-opt-out-per|Changed skills with context: fork to run in the background by default]] · Context Window
- [[Changes/Claude Code/2026-07-22-improved-trust-dialogs-to-name-the-repository-root-the-grant-covers|Improved trust dialogs to name the repository root the grant covers]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-07-21 · v0 · [[Changes/v0/2026-07-21-3-apps-and-integrations-changes-in-slash-commands-the-shopify|3 Apps and Integrations changes in Slash commands, the Shopify…]]
- Later: 2026-07-22 · Devin · [[Changes/Devin/2026-07-22-safer-mcp-access-changes|Safer MCP Access Changes]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-07-22-7ebd31&body=Card%3A%20Changes%2FClaude%20Code%2F2026-07-22-3-apps-and-integrations-changes-in-v2-1-218.md%0ACard%20ID%3A%20claude-code-2026-07-22-7ebd31%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.218%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->