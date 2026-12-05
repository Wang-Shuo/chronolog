---
card_id: elevenlabs-2025-06-08-ce4a03
date: '2025-06-08'
description: 'ElevenLabs · 2025-06-08 · Agent Mode: **Custom voice settings in multi-voice**:
  Added support for configuring individual [voice settings per supported…'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 703
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: launch
machine_hash: bede52e62443c59d42d82d0c59e87b6fecba987118df4e26c3b07c29f28eadb0
product: elevenlabs
product_name: ElevenLabs
record:
  ai_generated: true
  card_id: elevenlabs-2025-06-08-ce4a03
  comparison: ''
  confidence: low
  date: '2025-06-08'
  description: 'ElevenLabs — ElevenLabs updates — 2025-06-08: **Custom voice settings
    in multi-voice**: Added support for configuring individual [voice settings per
    supported voice](https://elevenlabs.io/docs/eleven-agents/customization/voice/multi-voice-support)
    in multi-voice agents, allowing fine-tuned control over stability, speed, similarity
    boost, and streaming latency for each voice.'
  evidence:
  - quote: '**Custom voice settings in multi-voice**: Added support for configuring
      individual [voice settings per supported voice](https://elevenlabs.io/docs/eleven-agents/customization/voice/multi-voice-support)
      in multi-voice agents, allowing fine-tuned control over stability, speed, similarity
      boost, and streaming latency for each voice.'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  - quote: '**Silent transfer to human in Twilio**: Added backend configuration support
      for silent (cold) [transfer to number](https://elevenlabs.io/docs/eleven-agents/customization/tools/system-tools/transfer-to-number)
      in the Twilio native integration, enabling seamless handoff without announcing
      the transfer to callers.'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  - quote: '**Batch calling retry and cancel**: Added support for retrying outbound
      calls to phone numbers that did not respond during a [batch call](https://elevenlabs.io/docs/eleven-agents/phone-numbers/batch-calls),
      along with the ability to cancel ongoing batch operations for better campaign
      management.'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  - quote: '**LLM pinning**: Added support for [versioned LLM models with explicit
      checkpoint identifiers](https://elevenlabs.io/docs/api-reference/agents/create#request.body.conversation_config.agent.prompt.llm)'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  - quote: '**Custom LLM headers**: Added support for passing [custom headers to custom
      LLMs](https://elevenlabs.io/docs/api-reference/agents/create#request.body.conversation_config.agent.prompt.custom_llm.request_headers)'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  - quote: '**Fixed issue in non-latin languages**: Fixed an issue causing some conversations
      in non latin alphabet languages to fail.'
    source_release: https://elevenlabs.io/docs/changelog/2025/6/8
  extractor_version: fallback-v5
  impact: significant
  kind: launch
  product: elevenlabs
  product_name: ElevenLabs
  slug: agents-platform
  source_release: elevenlabs-2025-06-08-2025-06-08-c2ca0bb8
  source_type: elevenlabs_changelog
  theme: agent-mode
  title: Agents Platform
  type: change
related_changes:
- '[[Changes/Cursor/2025-06-04-this-release-brings-bugbot-for-code-review-a-first-look-at-memories-one-click-mc|Cursor
  brings Bugbot for code review, a first look at memories, one-click MCP setup…]]'
- '[[Changes/Replit/2025-06-06-new-agent-entrypoints-in-workspace|New Agent entrypoints
  in workspace]]'
- '[[Changes/ElevenLabs/2025-06-08-agents-platform|Agents Platform]]'
source_release: '[[Releases/ElevenLabs/elevenlabs-2025-06-08-2025-06-08-c2ca0bb8|elevenlabs-2025-06-08-2025-06-08-c2ca0bb8]]'
source_type: elevenlabs_changelog
theme: agent-mode
title: Agents Platform
type: change
---

<!-- chronolog:begin region="header" -->
# Agents Platform

**ElevenLabs** · 2025-06-08 · [[Themes/agent-mode|Agent Mode]] · Launch · [Official source](https://elevenlabs.io/docs/changelog/2025/6/8) · from [[Releases/ElevenLabs/elevenlabs-2025-06-08-2025-06-08-c2ca0bb8|ElevenLabs updates — 2025-06-08]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> **Custom voice settings in multi-voice**: Added support for configuring individual [voice settings per supported voice](https://elevenlabs.io/docs/eleven-agents/customization/voice/multi-voice-support) in multi-voice agents, allowing fine-tuned control over stability, speed, similarity boost, and streaming latency for each voice.
>
> **Silent transfer to human in Twilio**: Added backend configuration support for silent (cold) [transfer to number](https://elevenlabs.io/docs/eleven-agents/customization/tools/system-tools/transfer-to-number) in the Twilio native integration, enabling seamless handoff without announcing the transfer to callers.
>
> **Batch calling retry and cancel**: Added support for retrying outbound calls to phone numbers that did not respond during a [batch call](https://elevenlabs.io/docs/eleven-agents/phone-numbers/batch-calls), along with the ability to cancel ongoing batch operations for better campaign management.
>
> **LLM pinning**: Added support for [versioned LLM models with explicit checkpoint identifiers](https://elevenlabs.io/docs/api-reference/agents/create#request.body.conversation_config.agent.prompt.llm)
>
> **Custom LLM headers**: Added support for passing [custom headers to custom LLMs](https://elevenlabs.io/docs/api-reference/agents/create#request.body.conversation_config.agent.prompt.custom_llm.request_headers)
>
> **Fixed issue in non-latin languages**: Fixed an issue causing some conversations in non latin alphabet languages to fail.
>
> Source: https://elevenlabs.io/docs/changelog/2025/6/8
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/ElevenLabs/2025-06-08-agents-platform|Agents Platform]] · Agent Mode
- [[Changes/ElevenLabs/2025-06-08-text-to-speech|Text to Speech]] · Model Support
- [[Changes/ElevenLabs/2025-06-08-sdks|SDKs]] · Apps and Integrations
- [[Changes/ElevenLabs/2025-06-08-agents-platform-5c0653|Agents Platform]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2025-06-06 · Replit · [[Changes/Replit/2025-06-06-new-agent-entrypoints-in-workspace|New Agent entrypoints in workspace]]
- Later: 2025-06-10 · AnythingLLM · [[Changes/AnythingLLM/2025-06-10-4-agent-mode-changes-in-v1-8-2|4 Agent Mode changes in v1.8.2]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20elevenlabs-2025-06-08-ce4a03&body=Card%3A%20Changes%2FElevenLabs%2F2025-06-08-agents-platform-ce4a03.md%0ACard%20ID%3A%20elevenlabs-2025-06-08-ce4a03%0ASource%3A%20https%3A%2F%2Felevenlabs.io%2Fdocs%2Fchangelog%2F2025%2F6%2F8%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->