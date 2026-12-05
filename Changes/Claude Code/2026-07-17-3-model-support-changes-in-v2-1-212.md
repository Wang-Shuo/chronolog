---
card_id: claude-code-2026-07-17-b03858
date: '2026-07-17'
description: 'Claude Code · 2026-07-17 · Model Support: 3 changes in v2.1.212 — Improved
  prompt caching: the mid-conversation system block now works behind LLM gateways
  and…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1285
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: ffb9f125fc065a179bc60eca6902dadffe0d6ed88a0d6e752d54316e25fe44ca
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-07-17-b03858
  comparison: ''
  date: '2026-07-17'
  description: 'Claude Code — v2.1.212: 3 Model Support changes'
  evidence:
  - quote: 'Improved prompt caching: the mid-conversation system block now works behind
      LLM gateways and custom base URLs (Bedrock, Vertex, 1P)'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.212
  - quote: Changed session transcripts to record the reasoning effort level on each
      assistant message
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.212
  - quote: Changed headless/SDK sessions to apply a `set_model` control request mid-turn;
      the next model round-trip uses the new model instead of waiting for the next
      turn
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.212
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 3-model-support-changes-in-v2-1-212
  source_release: claude-code-2026-07-17-v2-1-212-github-355310036-d94b4e11
  source_type: github_releases
  theme: model-support
  title: 3 Model Support changes in v2.1.212
  type: change
related_changes:
- '[[Changes/Ollama/2026-07-16-2-model-support-changes-in-v0-32-1|2 Model Support
  changes in v0.32.1]]'
- '[[Changes/Raycast/2026-07-16-ai-settings-added-default-reasoning-effort-settings-to-models-view|AI
  Settings : Added default reasoning effort settings to models view]]'
- '[[Changes/Raycast/2026-07-16-ai-settings-added-default-reasoning-effort-settings-to-models-view-a8b1e4|AI
  Settings : Added default reasoning effort settings to models view]]'
source_release: '[[Releases/Claude Code/claude-code-2026-07-17-v2-1-212-github-355310036-d94b4e11|claude-code-2026-07-17-v2-1-212-github-355310036-d94b4e11]]'
source_type: github_releases
theme: model-support
title: 3 Model Support changes in v2.1.212
type: change
---

<!-- chronolog:begin region="header" -->
# 3 Model Support changes in v2.1.212

**Claude Code** · 2026-07-17 · [[Themes/model-support|Model Support]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.212) · from [[Releases/Claude Code/claude-code-2026-07-17-v2-1-212-github-355310036-d94b4e11|v2.1.212]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Improved prompt caching: the mid-conversation system block now works behind LLM gateways and custom base URLs (Bedrock, Vertex, 1P)

> Changed session transcripts to record the reasoning effort level on each assistant message

> Changed headless/SDK sessions to apply a `set_model` control request mid-turn; the next model round-trip uses the new model instead of waiting for the next turn

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.212
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-07-17-7-agent-mode-changes-in-v2-1-212|7 Agent Mode changes in v2.1.212]] · Agent Mode
- [[Changes/Claude Code/2026-07-17-mcp-tool-calls-running-longer-than-2-minutes-now-move-to-the-background-automati|MCP tool calls running longer than 2 minutes now move to the background…]] · Apps and Integrations
- [[Changes/Claude Code/2026-07-17-typing-resume-in-the-agent-view-now-opens-a-picker-of-past-sessions-including-se|Typing /resume in the agent view now opens a picker of past sessions]] · Interface Experience
- [[Changes/Claude Code/2026-07-17-updated-the-auth-status-panel-title-from-cloud-authentication-to-authentication|Updated the auth status panel title from "Cloud authentication" to "Authentication"]] · Account and Access
- [[Changes/Claude Code/2026-07-17-changed-enterprise-forceloginmethod-to-be-enforced-for-vs-code-extension-sdk-set|Changed Enterprise forceLoginMethod to be enforced for VS Code extension, SDK…]] · Developer Workflow
- [[Changes/Claude Code/2026-07-17-3-search-and-browsing-changes-in-v2-1-212|3 Search and Browsing changes in v2.1.212]] · Search and Browsing
- [[Changes/Claude Code/2026-07-17-3-safety-and-privacy-changes-in-v2-1-212|3 Safety and Privacy changes in v2.1.212]] · Safety and Privacy
- [[Changes/Claude Code/2026-07-17-corrected-an-earlier-release-note-2-1-200-tmux-through-the-3-6-series-lacks-sync|Corrected an earlier release note (2.1.200)]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-07-16 · Raycast · [[Changes/Raycast/2026-07-16-ai-settings-added-default-reasoning-effort-settings-to-models-view-a8b1e4|AI Settings : Added default reasoning effort settings to models view]]
- Later: 2026-07-17 · Dify · [[Changes/Dify/2026-07-17-12-model-support-changes-in-1-16-0|12 Model Support changes in 1.16.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-07-17-b03858&body=Card%3A%20Changes%2FClaude%20Code%2F2026-07-17-3-model-support-changes-in-v2-1-212.md%0ACard%20ID%3A%20claude-code-2026-07-17-b03858%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.212%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->