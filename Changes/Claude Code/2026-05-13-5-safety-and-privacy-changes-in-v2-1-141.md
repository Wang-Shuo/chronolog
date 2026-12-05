---
card_id: claude-code-2026-05-13-007ea3
date: '2026-05-13'
description: 'Claude Code · 2026-05-13 · Safety and Privacy: 5 changes in v2.1.141
  — Auto mode permission dialog now explains when a `permissions.ask` rule caused
  the prompt'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2115
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: a1a38ff5bc573529d7f0f42d1280dff7ef92569c49519e9f0313a0bc05660a83
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-05-13-007ea3
  comparison: ''
  date: '2026-05-13'
  description: 'Claude Code — v2.1.141: 5 Safety and Privacy changes'
  evidence:
  - quote: Auto mode permission dialog now explains when a `permissions.ask` rule
      caused the prompt
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
  - quote: Restored the "view diff in your IDE" option on file-edit permission prompts
      when an IDE is connected
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
  - quote: Background agents launched via `/bg` or `←←` now preserve the current permission
      mode instead of reverting to default
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
  - quote: Fixed switching permission mode while a tool-permission prompt is open
      not auto-dismissing the prompt when the new setting permits the tool
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
  - quote: Fixed pressing Enter while a permission/dialog prompt is open also submitting
      text in the input box
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 5-safety-and-privacy-changes-in-v2-1-141
  source_release: claude-code-2026-05-13-v2-1-141-github-322186176-9f8e2e22
  source_type: github_releases
  theme: safety-privacy
  title: 5 Safety and Privacy changes in v2.1.141
  type: change
related_changes:
- '[[Changes/Dify/2026-05-12-3-safety-and-privacy-changes-in-1-14-1|3 Safety and Privacy
  changes in 1.14.1]]'
- '[[Changes/Gemini CLI/2026-05-12-3-safety-and-privacy-changes-in-v0-42-0|3 Safety
  and Privacy changes in v0.42.0]]'
- '[[Changes/v0/2026-05-12-v0-can-now-run-terminal-commands-in-your-chats-with-a-permission-prompt-before-e|v0
  can now run terminal commands in your chats, with a permission prompt before each
  one]]'
source_release: '[[Releases/Claude Code/claude-code-2026-05-13-v2-1-141-github-322186176-9f8e2e22|claude-code-2026-05-13-v2-1-141-github-322186176-9f8e2e22]]'
source_type: github_releases
theme: safety-privacy
title: 5 Safety and Privacy changes in v2.1.141
type: change
---

<!-- chronolog:begin region="header" -->
# 5 Safety and Privacy changes in v2.1.141

**Claude Code** · 2026-05-13 · [[Themes/safety-privacy|Safety and Privacy]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.141) · from [[Releases/Claude Code/claude-code-2026-05-13-v2-1-141-github-322186176-9f8e2e22|v2.1.141]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Auto mode permission dialog now explains when a `permissions.ask` rule caused the prompt

> Restored the "view diff in your IDE" option on file-edit permission prompts when an IDE is connected

> Background agents launched via `/bg` or `←←` now preserve the current permission mode instead of reverting to default

> Fixed switching permission mode while a tool-permission prompt is open not auto-dismissing the prompt when the new setting permits the tool

> Fixed pressing Enter while a permission/dialog prompt is open also submitting text in the input box

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.141
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-05-13-2-interface-experience-changes-in-v2-1-141|2 Interface Experience changes in v2.1.141]] · Interface Experience
- [[Changes/Claude Code/2026-05-13-vscode-voice-mode-the-wsl-error-now-suggests-installing-sox-libsox-fmt-pulse-for|VSCode Voice mode]] · Voice and Audio
- [[Changes/Claude Code/2026-05-13-rewind-menu-added-summarize-up-to-here-to-compress-earlier-context-while-keeping|Rewind menu: added "Summarize up to here" to compress earlier context while keeping…]] · Context Window
- [[Changes/Claude Code/2026-05-13-feedback-can-now-include-recent-sessions-last-24-hours-or-7-days-for-issues-span|/feedback can now include recent sessions (last 24 hours or 7 days) for issues…]] · Projects and Workspaces
- [[Changes/Claude Code/2026-05-13-bedrock-awscredentialexport-now-always-runs-when-configured-instead-of-being-ski|Bedrock: awsCredentialExport now always runs when configured instead of being…]] · Account and Access
- [[Changes/Claude Code/2026-05-13-added-terminalsequence-field-to-hook-json-output-so-hooks-can-emit-desktop-notif|Added terminalSequence field to hook JSON output so hooks can emit desktop…]] · Developer Workflow
- [[Changes/Claude Code/2026-05-13-added-claude-code-plugin-prefer-https-to-clone-github-plugin-sources-over-https|Added CLAUDE_CODE_PLUGIN_PREFER_HTTPS to clone GitHub plugin sources over HTTPS…]] · Apps and Integrations
- [[Changes/Claude Code/2026-05-13-4-agent-mode-changes-in-v2-1-141|4 Agent Mode changes in v2.1.141]] · Agent Mode
- [[Changes/Claude Code/2026-05-13-added-anthropic-workspace-id-environment-variable-for-workload-identity-federati|Added ANTHROPIC_WORKSPACE_ID environment variable for workload identity federation]] · Enterprise and Administration
- [[Changes/Claude Code/2026-05-13-empty-idle-background-sessions-left-over-from-are-now-automatically-retired-by-t|Empty idle background sessions left over from ← are now automatically retired…]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2026-05-12 · v0 · [[Changes/v0/2026-05-12-v0-can-now-run-terminal-commands-in-your-chats-with-a-permission-prompt-before-e|v0 can now run terminal commands in your chats, with a permission prompt before each one]]
- Later: 2026-05-13 · Cursor · [[Changes/Cursor/2026-05-13-environment-governance-and-security-controls|Environment governance and security controls]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-05-13-007ea3&body=Card%3A%20Changes%2FClaude%20Code%2F2026-05-13-5-safety-and-privacy-changes-in-v2-1-141.md%0ACard%20ID%3A%20claude-code-2026-05-13-007ea3%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.141%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->