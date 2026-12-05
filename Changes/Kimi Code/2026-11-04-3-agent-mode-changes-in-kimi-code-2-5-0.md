---
card_id: kimi-code-2026-11-04-dafa54
date: '2026-11-04'
description: 'Kimi Code · 2026-11-04 · Agent Mode: 3 changes in Kimi Code 2.5.0 (2026-11-04)
  — Use `/model` and `/effort` while the agent is working; changes apply from the…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1217
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: ffff2934775222a56bc715f404addb18d37a23cb59d7dfb6e214f936d820faac
product: kimi-code
product_name: Kimi Code
record:
  card_id: kimi-code-2026-11-04-dafa54
  comparison: ''
  date: '2026-11-04'
  description: 'Kimi Code — Kimi Code 2.5.0 (2026-11-04): 3 Agent Mode changes'
  evidence:
  - quote: Use `/model` and `/effort` while the agent is working; changes apply from
      the next turn.
    source_release: https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md
  - quote: With only `default_model` configured, newly spawned Agent and AgentSwarm
      subagents use that model; the legacy `force` key is ignored with a warning.
    source_release: https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md
  - quote: Agent and AgentSwarm remove the implicit `primary`; list the main model
      explicitly in the pool to use it. Without `[secondary_model]`, subagents still
      inherit the caller's model.
    source_release: https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: kimi-code
  product_name: Kimi Code
  slug: 3-agent-mode-changes-in-kimi-code-2-5-0
  source_release: kimi-code-2026-11-04-2-5-0-47ff4482
  source_type: kimi_code_changelog
  theme: agent-mode
  title: 3 Agent Mode changes in Kimi Code 2.5.0
  type: change
related_changes:
- '[[Changes/OpenClaw/2026-11-03-you-can-now-work-directly-in-a-folder-on-another-computer-connected-to-openclaw|Work
  directly in a folder on another computer connected to OpenClaw]]'
- '[[Changes/OpenHands/2026-11-03-3-agent-mode-changes-in-v1-35-0|3 Agent Mode changes
  in v1.35.0]]'
- '[[Changes/Dify/2026-11-04-14-agent-mode-changes-in-1-19-0|14 Agent Mode changes
  in 1.19.0]]'
source_release: '[[Releases/Kimi Code/kimi-code-2026-11-04-2-5-0-47ff4482|kimi-code-2026-11-04-2-5-0-47ff4482]]'
source_type: kimi_code_changelog
theme: agent-mode
title: 3 Agent Mode changes in Kimi Code 2.5.0
type: change
---

<!-- chronolog:begin region="header" -->
# 3 Agent Mode changes in Kimi Code 2.5.0

**Kimi Code** · 2026-11-04 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md) · from [[Releases/Kimi Code/kimi-code-2026-11-04-2-5-0-47ff4482|Kimi Code 2.5.0 (2026-11-04)]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Use `/model` and `/effort` while the agent is working; changes apply from the next turn.

> With only `default_model` configured, newly spawned Agent and AgentSwarm subagents use that model; the legacy `force` key is ignored with a warning.

> Agent and AgentSwarm remove the implicit `primary`; list the main model explicitly in the pool to use it. Without `[secondary_model]`, subagents still inherit the caller's model.

Source: https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Kimi Code/2026-11-04-create-remote-sessions-in-ssh-docker-or-custom-command-environments|Create remote sessions in SSH, Docker, or custom-command environments]] · Developer Workflow
- [[Changes/Kimi Code/2026-11-04-3-other-changes-in-kimi-code-2-5-0|3 other changes in Kimi Code 2.5.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-11-04 · Dify · [[Changes/Dify/2026-11-04-14-agent-mode-changes-in-1-19-0|14 Agent Mode changes in 1.19.0]]
- Later: 2026-11-04 · Krea · [[Changes/Krea/2026-11-04-turn-agent-on-or-off-with-access-controls|Turn Agent on or off with Access Controls]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20kimi-code-2026-11-04-dafa54&body=Card%3A%20Changes%2FKimi%20Code%2F2026-11-04-3-agent-mode-changes-in-kimi-code-2-5-0.md%0ACard%20ID%3A%20kimi-code-2026-11-04-dafa54%0ASource%3A%20https%3A%2F%2Fgithub.com%2FMoonshotAI%2Fkimi-code%2Fblob%2Fmain%2Fdocs%2Fen%2Frelease-notes%2Fchangelog.md%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->