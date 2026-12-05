---
card_id: elevenlabs-2025-11-27-ae0607
date: '2025-11-27'
description: 'ElevenLabs · 2025-11-27 · Agent Mode: [Get conversations](https://elevenlabs.io/docs/api-reference/conversations/list)'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 875
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: launch
machine_hash: ed7306cf0e2abd0e43665e1c499d35f288927dadab4fbf6c8e8d1f03db321075
product: elevenlabs
product_name: ElevenLabs
record:
  card_id: elevenlabs-2025-11-27-ae0607
  comparison: ''
  date: '2025-11-27'
  description: 'ElevenLabs — ElevenLabs updates — 2025-11-27: [Get conversations](https://elevenlabs.io/docs/api-reference/conversations/list)'
  evidence:
  - quote: '[Get conversations](https://elevenlabs.io/docs/api-reference/conversations/list)'
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Added `rating_max` query parameter (integer) for filtering conversations
      by maximum feedback rating
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Added `rating_min` query parameter (integer) for filtering conversations
      by minimum feedback rating
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Added `has_feedback_comment` query parameter (boolean) for filtering conversations
      that have feedback comments
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: '[Submit batch calling](https://elevenlabs.io/docs/api-reference/batch-calling/create)'
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Made `agent_phone_number_id` nullable and optional
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Made `phone_number` nullable and optional in recipient models
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: '[Create agent](https://elevenlabs.io/docs/api-reference/agents/create),
      [Update agent](https://elevenlabs.io/docs/api-reference/agents/update), [Get
      agent](https://elevenlabs.io/docs/api-reference/agents/get)'
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Added `suggested_audio_tags` array (up to 20 items) to agent voice configurations
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Added `use_out_of_band_dtmf` flag to DTMF tool configuration
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Agent Testing
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Reduced `maxItems` from 200 to 100 for `test_run_ids` in resubmit tests
      requests
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  - quote: Reduced `maxItems` from 200 to 100 for `tests` array in run agent tests
      requests
    source_release: https://elevenlabs.io/docs/changelog/2025/11/27
  extractor_version: fallback-v5
  impact: incremental
  kind: launch
  product: elevenlabs
  product_name: ElevenLabs
  slug: agents-platform
  source_release: elevenlabs-2025-11-27-2025-11-27-698fd842
  source_type: elevenlabs_changelog
  theme: agent-mode
  title: Agents Platform
  type: change
related_changes:
- '[[Changes/Cursor/2025-11-21-2-agent-mode-changes-in-2-1|2 Agent Mode changes in
  2.1]]'
- '[[Changes/ElevenLabs/2025-11-21-agents-platform|Agents Platform]]'
- '[[Changes/ElevenLabs/2025-11-21-agents-platform-bffd62|Agents Platform]]'
source_release: '[[Releases/ElevenLabs/elevenlabs-2025-11-27-2025-11-27-698fd842|elevenlabs-2025-11-27-2025-11-27-698fd842]]'
source_type: elevenlabs_changelog
theme: agent-mode
title: Agents Platform
type: change
---

<!-- chronolog:begin region="header" -->
# Agents Platform

**ElevenLabs** · 2025-11-27 · [[Themes/agent-mode|Agent Mode]] · Launch · [Official source](https://elevenlabs.io/docs/changelog/2025/11/27) · from [[Releases/ElevenLabs/elevenlabs-2025-11-27-2025-11-27-698fd842|ElevenLabs updates — 2025-11-27]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> [Get conversations](https://elevenlabs.io/docs/api-reference/conversations/list)
>
> Added `rating_max` query parameter (integer) for filtering conversations by maximum feedback rating
>
> Added `rating_min` query parameter (integer) for filtering conversations by minimum feedback rating
>
> Added `has_feedback_comment` query parameter (boolean) for filtering conversations that have feedback comments
>
> [Submit batch calling](https://elevenlabs.io/docs/api-reference/batch-calling/create)
>
> Made `agent_phone_number_id` nullable and optional
>
> Made `phone_number` nullable and optional in recipient models
>
> [Create agent](https://elevenlabs.io/docs/api-reference/agents/create), [Update agent](https://elevenlabs.io/docs/api-reference/agents/update), [Get agent](https://elevenlabs.io/docs/api-reference/agents/get)
>
> Added `suggested_audio_tags` array (up to 20 items) to agent voice configurations
>
> Added `use_out_of_band_dtmf` flag to DTMF tool configuration
>
> Agent Testing
>
> Reduced `maxItems` from 200 to 100 for `test_run_ids` in resubmit tests requests
>
> Reduced `maxItems` from 200 to 100 for `tests` array in run agent tests requests
>
> Source: https://elevenlabs.io/docs/changelog/2025/11/27
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/ElevenLabs/2025-11-27-4-model-support-changes-in-elevenlabs-updates-2025-11-27|4 Model Support changes in ElevenLabs updates — 2025-11-27]] · Model Support
- [[Changes/ElevenLabs/2025-11-27-client|Client]] · Mobile and Desktop
- [[Changes/ElevenLabs/2025-11-27-swift-sdk|Swift SDK]] · Voice and Audio
- [[Changes/ElevenLabs/2025-11-27-workspaces|Workspaces]] · Pricing Model
- [[Changes/ElevenLabs/2025-11-27-workspaces-88d227|Workspaces]] · Apps and Integrations
- [[Changes/ElevenLabs/2025-11-27-react|React]] · Mobile and Desktop
- [[Changes/ElevenLabs/2025-11-27-agents-platform-d37ef7|Agents Platform]] · Agent Mode
- [[Changes/ElevenLabs/2025-11-27-javascript-sdk|JavaScript SDK]] · Apps and Integrations
- [[Changes/ElevenLabs/2025-11-27-types|Types]] · Voice and Audio
- [[Changes/ElevenLabs/2025-11-27-python-sdk|Python SDK]] · Agent Mode
- [[Changes/ElevenLabs/2025-11-27-2-other-changes-in-elevenlabs-updates-2025-11-27|2 other changes in ElevenLabs updates — 2025-11-27]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2025-11-21 · ElevenLabs · [[Changes/ElevenLabs/2025-11-21-agents-platform-bffd62|Agents Platform]]
- Later: 2025-12-02 · Codex CLI · [[Changes/Codex CLI/2025-12-02-powershell-apply-patch-parsing-is-corrected-and-apply-patch-tests-now-cover-shel|PowerShell apply_patch parsing is corrected, and apply_patch tests now cover…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20elevenlabs-2025-11-27-ae0607&body=Card%3A%20Changes%2FElevenLabs%2F2025-11-27-agents-platform.md%0ACard%20ID%3A%20elevenlabs-2025-11-27-ae0607%0ASource%3A%20https%3A%2F%2Felevenlabs.io%2Fdocs%2Fchangelog%2F2025%2F11%2F27%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->