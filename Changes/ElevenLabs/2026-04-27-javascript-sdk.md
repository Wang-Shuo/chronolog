---
card_id: elevenlabs-2026-04-27-fa8c71
date: '2026-04-27'
description: 'ElevenLabs · 2026-04-27 · Voice and Audio: [v2.45.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.45.0)
  - Added `keyterms` (string array, max 50…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support
    for Inline Notes]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2849
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: voice
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: launch
machine_hash: 7ec15580bd7dacbf3063b53f0fd81cf075baebdf27a68305ec93dd5556a75f9f
product: elevenlabs
product_name: ElevenLabs
record:
  card_id: elevenlabs-2026-04-27-fa8c71
  comparison: ''
  date: '2026-04-27'
  description: 'ElevenLabs — ElevenLabs updates — 2026-04-27: [v2.45.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.45.0)
    - Added `keyterms` (string array, max 50 keyterms of up to 20 chars each) and
    `noVerbatim` (boolean) options on the Scribe realtime client. `keyterms` are sent
    as repeated query parameters on the WebSocket URL to bias transcription, and `noVerbatim`
    removes filler words and disfluencies. Both fields are also added to the typed
    `Config` interface for the `session_started` echo. Also includes the April 27,
    2026 Fern regeneration ([#376](https://github.com/elevenlabs/elevenlabs-js/pull/376)).'
  evidence:
  - quote: '[v2.45.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.45.0)
      - Added `keyterms` (string array, max 50 keyterms of up to 20 chars each) and
      `noVerbatim` (boolean) options on the Scribe realtime client. `keyterms` are
      sent as repeated query parameters on the WebSocket URL to bias transcription,
      and `noVerbatim` removes filler words and disfluencies. Both fields are also
      added to the typed `Config` interface for the `session_started` echo. Also includes
      the April 27, 2026 Fern regeneration ([#376](https://github.com/elevenlabs/elevenlabs-js/pull/376)).'
    source_release: https://elevenlabs.io/docs/changelog/2026/4/27
  - quote: '[v2.44.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.44.0)
      - Fern regeneration for the April 21, 2026 API schema, picking up the `trust_context`
      field, `pre_tool_speech` mode, and MCP response timeout configuration.'
    source_release: https://elevenlabs.io/docs/changelog/2026/4/27
  extractor_version: fallback-v5
  impact: incremental
  kind: launch
  product: elevenlabs
  product_name: ElevenLabs
  slug: javascript-sdk
  source_release: elevenlabs-2026-04-27-2026-04-27-7b6333fc
  source_type: elevenlabs_changelog
  theme: voice
  title: JavaScript SDK
  type: change
related_changes:
- '[[Changes/ElevenLabs/2026-04-27-audio-isolation|Audio Isolation]]'
- '[[Changes/ElevenLabs/2026-04-27-new-endpoints|New Endpoints]]'
- '[[Changes/ElevenLabs/2026-04-27-elevenagents|ElevenAgents]]'
source_release: '[[Releases/ElevenLabs/elevenlabs-2026-04-27-2026-04-27-7b6333fc|elevenlabs-2026-04-27-2026-04-27-7b6333fc]]'
source_type: elevenlabs_changelog
theme: voice
title: JavaScript SDK
type: change
---

<!-- chronolog:begin region="header" -->
# JavaScript SDK

**ElevenLabs** · 2026-04-27 · [[Themes/voice|Voice and Audio]] · Launch · [Official source](https://elevenlabs.io/docs/changelog/2026/4/27) · from [[Releases/ElevenLabs/elevenlabs-2026-04-27-2026-04-27-7b6333fc|ElevenLabs updates — 2026-04-27]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> [v2.45.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.45.0) - Added `keyterms` (string array, max 50 keyterms of up to 20 chars each) and `noVerbatim` (boolean) options on the Scribe realtime client. `keyterms` are sent as repeated query parameters on the WebSocket URL to bias transcription, and `noVerbatim` removes filler words and disfluencies. Both fields are also added to the typed `Config` interface for the `session_started` echo. Also includes the April 27, 2026 Fern regeneration ([#376](https://github.com/elevenlabs/elevenlabs-js/pull/376)).
>
> [v2.44.0](https://github.com/elevenlabs/elevenlabs-js/releases/tag/v2.44.0) - Fern regeneration for the April 21, 2026 API schema, picking up the `trust_context` field, `pre_tool_speech` mode, and MCP response timeout configuration.
>
> Source: https://elevenlabs.io/docs/changelog/2026/4/27
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/ElevenLabs/2026-04-27-python-sdk|Python SDK]] · Voice and Audio
- [[Changes/ElevenLabs/2026-04-27-audio-isolation|Audio Isolation]] · Voice and Audio
- [[Changes/ElevenLabs/2026-04-27-other|Other]] · Collaboration
- [[Changes/ElevenLabs/2026-04-27-swift-sdk|Swift SDK]] · Agent Mode
- [[Changes/ElevenLabs/2026-04-27-new-endpoints|New Endpoints]] · Voice and Audio
- [[Changes/ElevenLabs/2026-04-27-packages|Packages]] · Agent Mode
- [[Changes/ElevenLabs/2026-04-27-elevenagents|ElevenAgents]] · Voice and Audio
- [[Changes/ElevenLabs/2026-04-27-speech-to-text|Speech to Text]] · Model Support
- [[Changes/ElevenLabs/2026-04-27-elevenagents-e7cc6e|ElevenAgents]] · Agent Mode
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Voice and Audio

- Earlier: 2026-04-24 · Wispr Flow · [[Changes/Wispr Flow/2026-04-24-auto-cleanup-choose-how-much-flow-edits-for-you-desktop|Auto Cleanup: choose how much Flow edits for you (Desktop)]]
- Later: 2026-04-28 · Claude Code · [[Changes/Claude Code/2026-04-28-vscode-voice-dictation-now-respects-the-accessibility-voice-speechlanguage-setti|VSCode Voice dictation now respects the accessibility.voice.speechLanguage…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-07-09 · Descript · [[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support for Inline Notes]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20elevenlabs-2026-04-27-fa8c71&body=Card%3A%20Changes%2FElevenLabs%2F2026-04-27-javascript-sdk.md%0ACard%20ID%3A%20elevenlabs-2026-04-27-fa8c71%0ASource%3A%20https%3A%2F%2Felevenlabs.io%2Fdocs%2Fchangelog%2F2026%2F4%2F27%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->