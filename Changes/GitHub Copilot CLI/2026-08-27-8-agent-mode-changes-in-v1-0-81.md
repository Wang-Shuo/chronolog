---
card_id: github-copilot-cli-2026-08-27-54df79
date: '2026-08-27'
description: 'GitHub Copilot CLI · 2026-08-27 · Agent Mode: 8 changes in 1.0.81 —
  Add per-agent usage metrics to --usage-output-file JSON output'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1148
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: d6b3baabe0e7474d5e1bd84d90b32d0561ca3a771c505846e64fe53be01726df
product: github-copilot-cli
product_name: GitHub Copilot CLI
record:
  card_id: github-copilot-cli-2026-08-27-54df79
  comparison: ''
  date: '2026-08-27'
  description: 'GitHub Copilot CLI — 1.0.81: 8 Agent Mode changes'
  evidence:
  - quote: Add per-agent usage metrics to --usage-output-file JSON output
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: Repeated read_agent calls now consistently return the full turn history
      unless since_turn is provided
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: Hook lifecycle events (`hook.start`/`hook.end`) from hooks inside a subagent
      are now recorded on that subagent's session and re-emitted on its parent, instead
      of being dropped on an internal session.
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: A prompt sent while the agent is working no longer leaves a second copy
      of itself stuck as `(pending)` at the bottom of the transcript after it has
      been answered
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: A prompt queued while the agent is working stays visible instead of vanishing
      when you send another one
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: Render the autopilot goal panel as a pinned prompt frame, drop its progress
      bar for the exact todo count, fold the subagent hint into the row it toggles,
      and keep its metrics on a narrow pane
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: Skills and custom agents are discovered from directories added with --add-dir
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  - quote: ACP clients receive subagent IDs, raw event subscriptions, and live title,
      mode, command, and plan updates
    source_release: https://github.com/github/copilot-cli/releases/tag/v1.0.81
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: github-copilot-cli
  product_name: GitHub Copilot CLI
  slug: 8-agent-mode-changes-in-v1-0-81
  source_release: github-copilot-cli-2026-08-27-v1-0-81-github-377993714-523d567a
  source_type: github_releases
  theme: agent-mode
  title: 8 Agent Mode changes in v1.0.81
  type: change
related_changes:
- '[[Changes/Claude Code/2026-08-27-3-agent-mode-changes-in-v2-1-248|3 Agent Mode
  changes in v2.1.248]]'
- '[[Changes/Cursor/2026-08-27-cloud-agents-no-longer-require-a-connected-github-or-other-third-party-scm-provi|Cloud
  Agents no longer require a connected GitHub or other third-party SCM provider…]]'
- '[[Changes/Cursor/2026-08-27-cursor-now-port-forwards-your-cloud-agent-s-live-environment-straight-to-your-br|A
  live preview, right in the browser]]'
source_release: '[[Releases/GitHub Copilot CLI/github-copilot-cli-2026-08-27-v1-0-81-github-377993714-523d567a|github-copilot-cli-2026-08-27-v1-0-81-github-377993714-523d567a]]'
source_type: github_releases
theme: agent-mode
title: 8 Agent Mode changes in v1.0.81
type: change
---

<!-- chronolog:begin region="header" -->
# 8 Agent Mode changes in v1.0.81

**GitHub Copilot CLI** · 2026-08-27 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/github/copilot-cli/releases/tag/v1.0.81) · from [[Releases/GitHub Copilot CLI/github-copilot-cli-2026-08-27-v1-0-81-github-377993714-523d567a|1.0.81]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Add per-agent usage metrics to --usage-output-file JSON output

> Repeated read_agent calls now consistently return the full turn history unless since_turn is provided

> Hook lifecycle events (`hook.start`/`hook.end`) from hooks inside a subagent are now recorded on that subagent's session and re-emitted on its parent, instead of being dropped on an internal session.

> A prompt sent while the agent is working no longer leaves a second copy of itself stuck as `(pending)` at the bottom of the transcript after it has been answered

> A prompt queued while the agent is working stays visible instead of vanishing when you send another one

> Render the autopilot goal panel as a pinned prompt frame, drop its progress bar for the exact todo count, fold the subagent hint into the row it toggles, and keep its metrics on a narrow pane

> Skills and custom agents are discovered from directories added with --add-dir

> ACP clients receive subagent IDs, raw event subscriptions, and live title, mode, command, and plan updates

Source: https://github.com/github/copilot-cli/releases/tag/v1.0.81
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/GitHub Copilot CLI/2026-08-27-resume-large-sessions-faster-by-showing-recent-history-first-while-older-message|Resume large sessions faster by showing recent history first while older messages load]] · Reliability and Performance
- [[Changes/GitHub Copilot CLI/2026-08-27-2-enterprise-and-administration-changes-in-v1-0-81|2 Enterprise and Administration changes in v1.0.81]] · Enterprise and Administration
- [[Changes/GitHub Copilot CLI/2026-08-27-sandboxed-builds-on-windows-create-their-scratch-caches-on-first-run-so-cargo-go|Sandboxed builds on Windows create their scratch caches on first run, so cargo, go…]] · Mobile and Desktop
- [[Changes/GitHub Copilot CLI/2026-08-27-5-developer-workflow-changes-in-v1-0-81|5 Developer Workflow changes in v1.0.81]] · Developer Workflow
- [[Changes/GitHub Copilot CLI/2026-08-27-3-interface-experience-changes-in-v1-0-81|3 Interface Experience changes in v1.0.81]] · Interface Experience
- [[Changes/GitHub Copilot CLI/2026-08-27-12-apps-and-integrations-changes-in-v1-0-81|12 Apps and Integrations changes in v1.0.81]] · Apps and Integrations
- [[Changes/GitHub Copilot CLI/2026-08-27-hooks-can-now-receive-the-current-opentelemetry-trace-context-and-emit-correlate|Hooks can now receive the current OpenTelemetry trace context and emit correlated spans]] · Context Window
- [[Changes/GitHub Copilot CLI/2026-08-27-ship-mcp-2026-07-28-support-to-cli-sdk-ide-and-in-memory-clients|Ship MCP 2026-07-28 support to CLI, SDK, IDE, and in-memory clients]] · Memory and Personalization
- [[Changes/GitHub Copilot CLI/2026-08-27-add-copilot-app-to-open-the-github-copilot-app-in-the-current-directory|Add copilot app to open the GitHub Copilot app in the current directory]] · Editor Experience
- [[Changes/GitHub Copilot CLI/2026-08-27-2-account-and-access-changes-in-v1-0-81|2 Account and Access changes in v1.0.81]] · Account and Access
- [[Changes/GitHub Copilot CLI/2026-08-27-use-x-to-remove-scheduled-every-and-after-prompts-in-schedule-manager|Use x to remove scheduled /every and /after prompts in Schedule Manager]] · Automation and Scheduling
- [[Changes/GitHub Copilot CLI/2026-08-27-canvas-windows-open-and-refresh-in-the-background-instead-of-stealing-focus-from|Canvas windows open and refresh in the background instead of stealing focus…]] · Files and Data
- [[Changes/GitHub Copilot CLI/2026-08-27-4-model-support-changes-in-v1-0-81|4 Model Support changes in v1.0.81]] · Model Support
- [[Changes/GitHub Copilot CLI/2026-08-27-5-safety-and-privacy-changes-in-v1-0-81|5 Safety and Privacy changes in v1.0.81]] · Safety and Privacy
- [[Changes/GitHub Copilot CLI/2026-08-27-use-ctrl-space-to-toggle-voice-dictation|Use Ctrl+Space to toggle voice dictation]] · Voice and Audio
- [[Changes/GitHub Copilot CLI/2026-08-27-6-other-changes-in-v1-0-81|6 other changes in v1.0.81]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-08-27 · Cursor · [[Changes/Cursor/2026-08-27-cursor-now-port-forwards-your-cloud-agent-s-live-environment-straight-to-your-br|A live preview, right in the browser]]
- Later: 2026-08-27 · Kimi Code · [[Changes/Kimi Code/2026-08-27-4-agent-mode-changes-in-kimi-code-0-39-0|4 Agent Mode changes in Kimi Code 0.39.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20github-copilot-cli-2026-08-27-54df79&body=Card%3A%20Changes%2FGitHub%20Copilot%20CLI%2F2026-08-27-8-agent-mode-changes-in-v1-0-81.md%0ACard%20ID%3A%20github-copilot-cli-2026-08-27-54df79%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fgithub%2Fcopilot-cli%2Freleases%2Ftag%2Fv1.0.81%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->