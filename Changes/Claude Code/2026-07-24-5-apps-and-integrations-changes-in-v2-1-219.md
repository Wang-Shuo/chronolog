---
card_id: claude-code-2026-07-24-09043f
date: '2026-07-24'
description: 'Claude Code · 2026-07-24 · Apps and Integrations: 5 changes in v2.1.219
  — Added `DirectoryAdded` hook that fires after `/add-dir` or the SDK…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2779
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 0e471125bb391fd807e08a4c3f8312fe403073741dfb55df62f35dfe4fc639de
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-07-24-09043f
  comparison: ''
  date: '2026-07-24'
  description: 'Claude Code — v2.1.219: 5 Apps and Integrations changes'
  evidence:
  - quote: Added `DirectoryAdded` hook that fires after `/add-dir` or the SDK `register_repo_root`
      control request registers a new working directory mid-session
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
  - quote: Added `mcp_server_errors` to the headless stream-json init event, listing
      `--mcp-config` entries skipped by config validation; terminal runs print a startup
      warning
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
  - quote: Added HTTP status and error text to `claude mcp list` and `/mcp` when a
      server fails to connect, and a warning for MCP config values with hidden leading
      or trailing whitespace
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
  - quote: Improved the "Remote Control is only available via api.anthropic.com" error
      to name the specific setting that caused it
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
  - quote: Changed managed MCP allowlist/denylist `${VAR}` entries to resolve from
      the startup environment and managed-settings env instead of settings-file env
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 5-apps-and-integrations-changes-in-v2-1-219
  source_release: claude-code-2026-07-24-v2-1-219-github-359412713-6c14d233
  source_type: github_releases
  theme: apps-integrations
  title: 5 Apps and Integrations changes in v2.1.219
  type: change
related_changes:
- '[[Changes/Lovable/2026-07-23-recommended-connectors-in-search|Recommended connectors
  in search]]'
- '[[Changes/Ollama/2026-07-23-improved-integrations-restored-claude-code-channels-fixed-anthropic-thinking-str|Improved
  integrations: restored Claude Code Channels, fixed Anthropic thinking…]]'
- '[[Changes/Raycast/2026-07-23-quick-fix-added-an-experimental-option-to-preserve-text-formatting-in-supported|Quick
  Fix : Added an experimental option to preserve text formatting in supported…]]'
source_release: '[[Releases/Claude Code/claude-code-2026-07-24-v2-1-219-github-359412713-6c14d233|claude-code-2026-07-24-v2-1-219-github-359412713-6c14d233]]'
source_type: github_releases
theme: apps-integrations
title: 5 Apps and Integrations changes in v2.1.219
type: change
---

<!-- chronolog:begin region="header" -->
# 5 Apps and Integrations changes in v2.1.219

**Claude Code** · 2026-07-24 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.219) · from [[Releases/Claude Code/claude-code-2026-07-24-v2-1-219-github-359412713-6c14d233|v2.1.219]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added `DirectoryAdded` hook that fires after `/add-dir` or the SDK `register_repo_root` control request registers a new working directory mid-session

> Added `mcp_server_errors` to the headless stream-json init event, listing `--mcp-config` entries skipped by config validation; terminal runs print a startup warning

> Added HTTP status and error text to `claude mcp list` and `/mcp` when a server fails to connect, and a warning for MCP config values with hidden leading or trailing whitespace

> Improved the "Remote Control is only available via api.anthropic.com" error to name the specific setting that caused it

> Changed managed MCP allowlist/denylist `${VAR}` entries to resolve from the startup environment and managed-settings env instead of settings-file env

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.219
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-07-24-2-interface-experience-changes-in-v2-1-219|2 Interface Experience changes in v2.1.219]] · Interface Experience
- [[Changes/Claude Code/2026-07-24-3-model-support-changes-in-v2-1-219|3 Model Support changes in v2.1.219]] · Model Support
- [[Changes/Claude Code/2026-07-24-2-safety-and-privacy-changes-in-v2-1-219|2 Safety and Privacy changes in v2.1.219]] · Safety and Privacy
- [[Changes/Claude Code/2026-07-24-4-agent-mode-changes-in-v2-1-219|4 Agent Mode changes in v2.1.219]] · Agent Mode
- [[Changes/Claude Code/2026-07-24-2-other-changes-in-v2-1-219|2 other changes in v2.1.219]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-07-23 · Raycast · [[Changes/Raycast/2026-07-23-quick-fix-added-an-experimental-option-to-preserve-text-formatting-in-supported|Quick Fix : Added an experimental option to preserve text formatting in supported…]]
- Later: 2026-07-24 · Cline · [[Changes/Cline/2026-07-24-include-the-host-plugin-version-in-telemetry-events|Include the host plugin version in telemetry events]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-07-24-09043f&body=Card%3A%20Changes%2FClaude%20Code%2F2026-07-24-5-apps-and-integrations-changes-in-v2-1-219.md%0ACard%20ID%3A%20claude-code-2026-07-24-09043f%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.219%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->