---
card_id: elevenlabs-2026-10-26-2d5e2a
date: '2026-10-26'
description: 'ElevenLabs · 2026-10-26 · Voice and Audio: **Text to Speech** and Text
  to Dialogue requests now accept `clone_strength`, a value from 0 to 1 that controls
  how…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support
    for Inline Notes]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 3031
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: voice
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: launch
machine_hash: 0254d40648ce16adfdfd3e772cf8b784dd695b7fba4147e93d31b2713203dce3
product: elevenlabs
product_name: ElevenLabs
record:
  ai_generated: true
  card_id: elevenlabs-2026-10-26-2d5e2a
  comparison: ''
  confidence: low
  date: '2026-10-26'
  description: 'ElevenLabs — ElevenLabs updates — 2026-10-26: **Text to Speech** and
    Text to Dialogue requests now accept `clone_strength`, a value from 0 to 1 that
    controls how closely a Professional Voice Clone fine-tuned for a v4 model follows
    its training samples. Set it in `voice_settings` on [Create speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert)
    or in `settings` on [Create dialogue](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert).
    The recommended value for most use cases is 0. On the Text to Dialogue endpoints,
    `clone_strength` now decides whether a v4 PVC runs as a PVC or an IVC, and `use_pvc_as_ivc`
    is deprecated.'
  evidence:
  - quote: '**Text to Speech** and Text to Dialogue requests now accept `clone_strength`,
      a value from 0 to 1 that controls how closely a Professional Voice Clone fine-tuned
      for a v4 model follows its training samples. Set it in `voice_settings` on [Create
      speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) or
      in `settings` on [Create dialogue](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert).
      The recommended value for most use cases is 0. On the Text to Dialogue endpoints,
      `clone_strength` now decides whether a v4 PVC runs as a PVC or an IVC, and `use_pvc_as_ivc`
      is deprecated.'
    source_release: https://elevenlabs.io/docs/changelog/2026/10/26
  extractor_version: fallback-v5
  impact: significant
  kind: launch
  product: elevenlabs
  product_name: ElevenLabs
  slug: clone-strength-for-v4-voices
  source_release: elevenlabs-2026-10-26-2026-10-26-ca7c552d
  source_type: elevenlabs_changelog
  theme: voice
  theme_matches:
  - matched_terms:
    - voice
    score: 110
    theme: voice
  - matched_terms:
    - model
    score: 50
    theme: model-support
  title: Clone strength for v4 voices
  type: change
related_changes:
- '[[Changes/Open WebUI/2026-10-25-4-voice-and-audio-changes-in-v0-12-4|4 Voice and
  Audio changes in v0.12.4]]'
- '[[Changes/AnythingLLM/2026-10-26-support-mov-files-for-transcription-by-shatfield4-in-https-github-com-mintplex-l|Support
  .mov files for transcription]]'
- '[[Changes/ElevenLabs/2026-10-26-python-sdk|Python SDK]]'
source_release: '[[Releases/ElevenLabs/elevenlabs-2026-10-26-2026-10-26-ca7c552d|elevenlabs-2026-10-26-2026-10-26-ca7c552d]]'
source_type: elevenlabs_changelog
theme: voice
title: Clone strength for v4 voices
type: change
---

<!-- chronolog:begin region="header" -->
# Clone strength for v4 voices

**ElevenLabs** · 2026-10-26 · [[Themes/voice|Voice and Audio]] · Launch · [Official source](https://elevenlabs.io/docs/changelog/2026/10/26) · from [[Releases/ElevenLabs/elevenlabs-2026-10-26-2026-10-26-ca7c552d|ElevenLabs updates — 2026-10-26]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> **Text to Speech** and Text to Dialogue requests now accept `clone_strength`, a value from 0 to 1 that controls how closely a Professional Voice Clone fine-tuned for a v4 model follows its training samples. Set it in `voice_settings` on [Create speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) or in `settings` on [Create dialogue](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert). The recommended value for most use cases is 0. On the Text to Dialogue endpoints, `clone_strength` now decides whether a v4 PVC runs as a PVC or an IVC, and `use_pvc_as_ivc` is deprecated.
>
> Source: https://elevenlabs.io/docs/changelog/2026/10/26
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/ElevenLabs/2026-10-26-2-apps-and-integrations-changes-in-elevenlabs-updates-2026-10-26|2 Apps and Integrations changes in ElevenLabs updates — 2026-10-26]] · Apps and Integrations
- [[Changes/ElevenLabs/2026-10-26-python-sdk|Python SDK]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-elevenagents|ElevenAgents]] · Agent Mode
- [[Changes/ElevenLabs/2026-10-26-android-sdk|Android SDK]] · Agent Mode
- [[Changes/ElevenLabs/2026-10-26-2-pricing-model-changes-in-elevenlabs-updates-2026-10-26|2 Pricing Model changes in ElevenLabs updates — 2026-10-26]] · Pricing Model
- [[Changes/ElevenLabs/2026-10-26-transcript-downloads-the-dubbing-project-menu-can-download-target-language-trans|Transcript downloads: The dubbing project menu can download target language…]] · Interface Experience
- [[Changes/ElevenLabs/2026-10-26-video-to-music-studio-s-video-to-music-workflow-uses-music-v2-5-by-default|Video to music: Studio's video to music workflow uses Music v2.5 by default]] · Multimodal Input
- [[Changes/ElevenLabs/2026-10-26-2-editor-experience-changes-in-elevenlabs-updates-2026-10-26|2 Editor Experience changes in ElevenLabs updates — 2026-10-26]] · Editor Experience
- [[Changes/ElevenLabs/2026-10-26-dubbing|Dubbing]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-voice-changer|Voice Changer]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-2-mobile-and-desktop-changes-in-elevenlabs-updates-2026-10-26|2 Mobile and Desktop changes in ElevenLabs updates — 2026-10-26]] · Mobile and Desktop
- [[Changes/ElevenLabs/2026-10-26-packages|Packages]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-14-voice-and-audio-changes-in-elevenlabs-updates-2026-10-26|14 Voice and Audio changes in ElevenLabs updates — 2026-10-26]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-javascript-sdk|JavaScript SDK]] · Voice and Audio
- [[Changes/ElevenLabs/2026-10-26-voice-cloning-permissions-members-without-the-create-instant-voice-clone-or-crea|Voice cloning permissions]] · Safety and Privacy
- [[Changes/ElevenLabs/2026-10-26-9-agent-mode-changes-in-elevenlabs-updates-2026-10-26|9 Agent Mode changes in ElevenLabs updates — 2026-10-26]] · Agent Mode
- [[Changes/ElevenLabs/2026-10-26-fast-llm-service-tier|Fast LLM service tier]] · Model Support
- [[Changes/ElevenLabs/2026-10-26-3-model-support-changes-in-elevenlabs-updates-2026-10-26|3 Model Support changes in ElevenLabs updates — 2026-10-26]] · Model Support
- [[Changes/ElevenLabs/2026-10-26-elevenlabs-cli|ElevenLabs CLI]] · Account and Access
- [[Changes/ElevenLabs/2026-10-26-oauth-scope-oauth-clients-can-request-the-realtime-translation-scope|OAuth scope: OAuth clients can request the realtime_translation scope]] · Account and Access
- [[Changes/ElevenLabs/2026-10-26-knowledge-base-crawl-exclusions|Knowledge base crawl exclusions]] · Other changes
- [[Changes/ElevenLabs/2026-10-26-9-other-changes-in-elevenlabs-updates-2026-10-26|9 other changes in ElevenLabs updates — 2026-10-26]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Voice and Audio

- Earlier: 2026-10-26 · AnythingLLM · [[Changes/AnythingLLM/2026-10-26-support-mov-files-for-transcription-by-shatfield4-in-https-github-com-mintplex-l|Support .mov files for transcription]]
- Later: 2026-10-26 · Superwhisper · [[Changes/Superwhisper/2026-10-26-resolve-spoken-self-corrections-in-message-preset|Resolve spoken self-corrections in Message preset]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-07-09 · Descript · [[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support for Inline Notes]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20elevenlabs-2026-10-26-2d5e2a&body=Card%3A%20Changes%2FElevenLabs%2F2026-10-26-clone-strength-for-v4-voices.md%0ACard%20ID%3A%20elevenlabs-2026-10-26-2d5e2a%0ASource%3A%20https%3A%2F%2Felevenlabs.io%2Fdocs%2Fchangelog%2F2026%2F10%2F26%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->