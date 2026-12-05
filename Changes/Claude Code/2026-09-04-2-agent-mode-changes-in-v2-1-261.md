---
card_id: claude-code-2026-09-04-7b3163
date: '2026-09-04'
description: 'Claude Code · 2026-09-04 · Agent Mode: 2 changes in v2.1.261 — Added
  `--append-subagent-system-prompt-file` to read the subagent system prompt from a
  file, for…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1156
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: e32ef4f441bcc9f74eeea3d7555b06faef383a9fb52958a4c36918aa6c0d2c8c
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-09-04-7b3163
  comparison: ''
  date: '2026-09-04'
  description: 'Claude Code — v2.1.261: 2 Agent Mode changes'
  evidence:
  - quote: Added `--append-subagent-system-prompt-file` to read the subagent system
      prompt from a file, for prompts too large to pass on the command line
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.261
  - quote: 'Changed auto mode to treat a link that packs content into a public diagram
      renderer''s URL as an upload to that site: no longer auto-approved unless you
      asked for it'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.261
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-agent-mode-changes-in-v2-1-261
  source_release: claude-code-2026-09-04-v2-1-261-github-382913543-2cb10519
  source_type: github_releases
  theme: agent-mode
  title: 2 Agent Mode changes in v2.1.261
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-09-03-4-agent-mode-changes-in-rust-v0-153-0|4 Agent Mode
  changes in rust-v0.153.0]]'
- '[[Changes/OpenClaw/2026-09-03-14-agent-mode-changes-in-v2026-9-1|14 Agent Mode
  changes in v2026.9.1]]'
- '[[Changes/Qoder/2026-09-03-artifact-preview-in-a-separate-window-open-agent-generated-artifacts-in-a-standa|Artifact
  preview in a separate window]]'
source_release: '[[Releases/Claude Code/claude-code-2026-09-04-v2-1-261-github-382913543-2cb10519|claude-code-2026-09-04-v2-1-261-github-382913543-2cb10519]]'
source_type: github_releases
theme: agent-mode
title: 2 Agent Mode changes in v2.1.261
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Agent Mode changes in v2.1.261

**Claude Code** · 2026-09-04 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.261) · from [[Releases/Claude Code/claude-code-2026-09-04-v2-1-261-github-382913543-2cb10519|v2.1.261]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added `--append-subagent-system-prompt-file` to read the subagent system prompt from a file, for prompts too large to pass on the command line

> Changed auto mode to treat a link that packs content into a public diagram renderer's URL as an upload to that site: no longer auto-approved unless you asked for it

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.261
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-09-04-improved-streaming-performance-already-rendered-blocks-are-no-longer-re-checked|Improved streaming performance]] · Reliability and Performance
- [[Changes/Claude Code/2026-09-04-3-interface-experience-changes-in-v2-1-261|3 Interface Experience changes in v2.1.261]] · Interface Experience
- [[Changes/Claude Code/2026-09-04-3-developer-workflow-changes-in-v2-1-261|3 Developer Workflow changes in v2.1.261]] · Developer Workflow
- [[Changes/Claude Code/2026-09-04-vscode-added-an-add-server-form-and-a-remove-action-to-the-mcp-servers-dialog-so|VSCode Added an Add server form and a Remove action to the MCP servers dialog…]] · Apps and Integrations
- [[Changes/Claude Code/2026-09-04-2-account-and-access-changes-in-v2-1-261|2 Account and Access changes in v2.1.261]] · Account and Access
- [[Changes/Claude Code/2026-09-04-changed-context-token-counting-to-use-a-local-estimate-when-the-token-counting-a|Changed /context token counting to use a local estimate when the token-counting…]] · Context Window
- [[Changes/Claude Code/2026-09-04-added-skill-doctor-to-show-which-loaded-skills-go-unused-and-what-they-cost-in-c|Added /skill-doctor to show which loaded skills go unused and what they cost…]] · Pricing Model
- [[Changes/Claude Code/2026-09-04-4-safety-and-privacy-changes-in-v2-1-261|4 Safety and Privacy changes in v2.1.261]] · Safety and Privacy
- [[Changes/Claude Code/2026-09-04-improved-the-model-picker-and-the-vs-code-model-pill-to-show-a-model-s-name-inst|Improved the /model picker and the VS Code model pill to show a model's name…]] · Model Support
- [[Changes/Claude Code/2026-09-04-3-other-changes-in-v2-1-261|3 other changes in v2.1.261]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-09-03 · Qoder · [[Changes/Qoder/2026-09-03-artifact-preview-in-a-separate-window-open-agent-generated-artifacts-in-a-standa|Artifact preview in a separate window]]
- Later: 2026-09-04 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-09-04-stopping-a-timed-out-shell-command-now-lets-queued-messages-run-and-sessions-ret|Stopping a timed-out shell command now lets queued messages run and sessions return…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-09-04-7b3163&body=Card%3A%20Changes%2FClaude%20Code%2F2026-09-04-2-agent-mode-changes-in-v2-1-261.md%0ACard%20ID%3A%20claude-code-2026-09-04-7b3163%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.261%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->