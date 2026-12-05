---
card_id: elevenlabs-2026-02-16-146497
date: '2026-02-16'
description: 'ElevenLabs · 2026-02-16 · Agent Mode: [Get agent](https://elevenlabs.io/docs/api-reference/agents/get)'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 956
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: paradigm-shift
kind: launch
machine_hash: 4fc9c6262a0e65d185480338770a914026725ebaf80de5f1b9b886ceee5d7186
product: elevenlabs
product_name: ElevenLabs
record:
  ai_generated: true
  card_id: elevenlabs-2026-02-16-146497
  comparison: ''
  confidence: low
  date: '2026-02-16'
  description: 'ElevenLabs — ElevenLabs updates — 2026-02-16: [Get agent](https://elevenlabs.io/docs/api-reference/agents/get)'
  evidence:
  - quote: '[Get agent](https://elevenlabs.io/docs/api-reference/agents/get)'
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `version_id` query parameter (string, optional) for fetching a specific
      agent version
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `branch_id` query parameter (string, optional) for fetching from
      a specific branch
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: '[Update agent](https://elevenlabs.io/docs/api-reference/agents/update)'
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `branch_id` query parameter (string, optional) for branch-specific
      updates
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: '[Create agent](https://elevenlabs.io/docs/api-reference/agents/create)'
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `search_documentation` to system tools with multi-source RAG configuration
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `mcp` tool type to tool discriminator
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `content` field to `GuardrailsV1` for content moderation guardrails
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `expressive_mode` field (boolean) to agent configuration
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: '[Create agent test](https://elevenlabs.io/docs/api-reference/tests/create),
      [Update agent test](https://elevenlabs.io/docs/api-reference/tests/update),
      [Get agent test](https://elevenlabs.io/docs/api-reference/tests/get)'
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Changed to discriminated union schemas with `type` field (`llm`, `tool`,
      `simulation`)
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  - quote: Added `simulation_scenario` and `simulation_max_turns` fields for simulation
      tests
    source_release: https://elevenlabs.io/docs/changelog/2026/2/16
  extractor_version: fallback-v5
  impact: paradigm-shift
  kind: launch
  product: elevenlabs
  product_name: ElevenLabs
  slug: elevenagents
  source_release: elevenlabs-2026-02-16-2026-02-16-06b87f89
  source_type: elevenlabs_changelog
  theme: agent-mode
  title: ElevenAgents
  type: change
related_changes:
- '[[Changes/HeyGen/2026-02-13-describe-the-video-you-want-in-natural-language-video-agent-handles-the-rest-scr|Describe
  the video you want in natural language]]'
- '[[Changes/Replit/2026-02-13-agent-production-sql-database-access|Agent production
  SQL database access]]'
- '[[Changes/ElevenLabs/2026-02-16-widget-packages|Widget Packages]]'
source_release: '[[Releases/ElevenLabs/elevenlabs-2026-02-16-2026-02-16-06b87f89|elevenlabs-2026-02-16-2026-02-16-06b87f89]]'
source_type: elevenlabs_changelog
theme: agent-mode
title: ElevenAgents
type: change
---

<!-- chronolog:begin region="header" -->
# ElevenAgents

**ElevenLabs** · 2026-02-16 · [[Themes/agent-mode|Agent Mode]] · Launch · [Official source](https://elevenlabs.io/docs/changelog/2026/2/16) · from [[Releases/ElevenLabs/elevenlabs-2026-02-16-2026-02-16-06b87f89|ElevenLabs updates — 2026-02-16]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> [Get agent](https://elevenlabs.io/docs/api-reference/agents/get)
>
> Added `version_id` query parameter (string, optional) for fetching a specific agent version
>
> Added `branch_id` query parameter (string, optional) for fetching from a specific branch
>
> [Update agent](https://elevenlabs.io/docs/api-reference/agents/update)
>
> Added `branch_id` query parameter (string, optional) for branch-specific updates
>
> [Create agent](https://elevenlabs.io/docs/api-reference/agents/create)
>
> Added `search_documentation` to system tools with multi-source RAG configuration
>
> Added `mcp` tool type to tool discriminator
>
> Added `content` field to `GuardrailsV1` for content moderation guardrails
>
> Added `expressive_mode` field (boolean) to agent configuration
>
> [Create agent test](https://elevenlabs.io/docs/api-reference/tests/create), [Update agent test](https://elevenlabs.io/docs/api-reference/tests/update), [Get agent test](https://elevenlabs.io/docs/api-reference/tests/get)
>
> Changed to discriminated union schemas with `type` field (`llm`, `tool`, `simulation`)
>
> Added `simulation_scenario` and `simulation_max_turns` fields for simulation tests
>
> Source: https://elevenlabs.io/docs/changelog/2026/2/16
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/ElevenLabs/2026-02-16-widget-packages|Widget Packages]] · Agent Mode
- [[Changes/ElevenLabs/2026-02-16-elevenagents-31304c|ElevenAgents]] · Agent Mode
- [[Changes/ElevenLabs/2026-02-16-javascript-sdk|JavaScript SDK]] · Apps and Integrations
- [[Changes/ElevenLabs/2026-02-16-new-schemas|New Schemas]] · Model Support
- [[Changes/ElevenLabs/2026-02-16-knowledge-base|Knowledge Base]] · Files and Data
- [[Changes/ElevenLabs/2026-02-16-python-sdk|Python SDK]] · Apps and Integrations
- [[Changes/ElevenLabs/2026-02-16-new-endpoints|New Endpoints]] · Agent Mode
- [[Changes/ElevenLabs/2026-02-16-knowledge-base-d4f24c|Knowledge Base]] · Files and Data
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-02-13 · Replit · [[Changes/Replit/2026-02-13-agent-production-sql-database-access|Agent production SQL database access]]
- Later: 2026-02-17 · Codex CLI · [[Changes/Codex CLI/2026-02-17-7-agent-mode-changes-in-rust-v0-102-0|7 Agent Mode changes in rust-v0.102.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20elevenlabs-2026-02-16-146497&body=Card%3A%20Changes%2FElevenLabs%2F2026-02-16-elevenagents.md%0ACard%20ID%3A%20elevenlabs-2026-02-16-146497%0ASource%3A%20https%3A%2F%2Felevenlabs.io%2Fdocs%2Fchangelog%2F2026%2F2%2F16%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->