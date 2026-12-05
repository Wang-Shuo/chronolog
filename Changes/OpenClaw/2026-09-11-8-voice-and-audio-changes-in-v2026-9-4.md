---
card_id: openclaw-2026-09-11-cf93d0
date: '2026-09-11'
description: 'OpenClaw · 2026-09-11 · Voice and Audio: 8 changes in v2026.9.4 — Linux
  users get fixes for restarts that stayed stuck and for conflicting settings that
  made…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support
    for Inline Notes]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2986
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: voice
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 74920c14cb06b58ae771e95a7efcef3db0166392f7395fd35571951b481fea5e
product: openclaw
product_name: OpenClaw
record:
  card_id: openclaw-2026-09-11-cf93d0
  comparison: ''
  date: '2026-09-11'
  description: 'OpenClaw — v2026.9.4: 8 Voice and Audio changes'
  evidence:
  - quote: Linux users get fixes for restarts that stayed stuck and for conflicting
      settings that made OpenClaw restart over and over. Those conflicts now leave
      an error to fix before starting again. Shutdown also gives plugins and voice
      connections time to finish their cleanup and final writes, though a stuck plugin
      can still delay it.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: In Discord channels where your Claw can already read messages without being
      mentioned, voice notes now keep their spoken words in the conversation. Attachment
      captions also keep repeated instructions, and progress updates remain visible
      if the final answer cannot be sent.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: Talk can keep listening while another agent works on your request, then
      bring the finished answer back to the same voice conversation as well as chat.
      This also works when the task needs more than one round of help. Keep that voice
      conversation open to receive the spoken result; ending it or restarting OpenClaw
      can leave the answer available only through chat.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: When you interrupt your Claw on a phone call, it now uses the phone service’s
      playback confirmation to avoid treating an answer you never heard as already
      spoken. GPT-Live calls through OpenClaw can also continue after an occasional
      recoverable audio error, though you may hear a brief gap. Repeated failures
      can still end the call; see the Voice Call guide for setup and troubleshooting.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: An explanation with a little code in it can now be read aloud instead of
      being skipped or replaced with a message to look at the screen. This applies
      to spoken replies and Talk when speech is enabled. Answers that are mostly code
      still follow the existing rules for keeping that content on screen.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: You have more choices for making images and transcribing voice notes, and
      choosing the model behind your Claw is easier too. Model menus are searchable,
      saved choices keep the right settings, and the controls stop offering options
      a model cannot use. For people working with Codex, Claude, or their own AI server,
      there are also fixes for missing instructions, interrupted work, and confusing
      sign-in failures.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: Image, music, and video jobs can finish and save their results even when
      the plugin setup that started them is replaced. Related fixes keep connections
      available for speech and document analysis and prevent the last part of streamed
      audio from being lost. Paid generation that has already started may continue
      after you cancel.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  - quote: Google Meet and voice sessions can now ask a separately configured agent
      for help even when the original conversation has a locked model choice. That
      agent uses its own conversation without copying your earlier chat, and its own
      model restrictions still apply. Failed Chrome meeting starts also try to stop
      the audio they opened and close only newly created tabs, leaving your existing
      tabs alone.
    source_release: https://docs.openclaw.ai/releases/2026.9.4
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: openclaw
  product_name: OpenClaw
  slug: 8-voice-and-audio-changes-in-v2026-9-4
  source_release: openclaw-2026-09-11-v2026-9-4-6cdeafb2
  source_type: openclaw_changelog
  theme: voice
  title: 8 Voice and Audio changes in v2026.9.4
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-09-09-20-voice-and-audio-changes-in-rust-v0-154-0|20 Voice
  and Audio changes in rust-v0.154.0]]'
- '[[Changes/Raycast/2026-09-10-dictation-improved-reliability-when-the-active-audio-device-changes|Dictation:
  Improved reliability when the active audio device changes]]'
- '[[Changes/OpenClaw/2026-09-11-you-can-now-choose-deepgram-flux-to-turn-incoming-voice-notes-into-text-your-cla|Choose
  Deepgram Flux to turn incoming voice notes into text your Claw can use…]]'
source_release: '[[Releases/OpenClaw/openclaw-2026-09-11-v2026-9-4-6cdeafb2|openclaw-2026-09-11-v2026-9-4-6cdeafb2]]'
source_type: openclaw_changelog
theme: voice
title: 8 Voice and Audio changes in v2026.9.4
type: change
---

<!-- chronolog:begin region="header" -->
# 8 Voice and Audio changes in v2026.9.4

**OpenClaw** · 2026-09-11 · [[Themes/voice|Voice and Audio]] · Digest · [Official source](https://docs.openclaw.ai/releases/2026.9.4) · from [[Releases/OpenClaw/openclaw-2026-09-11-v2026-9-4-6cdeafb2|v2026.9.4]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Linux users get fixes for restarts that stayed stuck and for conflicting settings that made OpenClaw restart over and over. Those conflicts now leave an error to fix before starting again. Shutdown also gives plugins and voice connections time to finish their cleanup and final writes, though a stuck plugin can still delay it.

> In Discord channels where your Claw can already read messages without being mentioned, voice notes now keep their spoken words in the conversation. Attachment captions also keep repeated instructions, and progress updates remain visible if the final answer cannot be sent.

> Talk can keep listening while another agent works on your request, then bring the finished answer back to the same voice conversation as well as chat. This also works when the task needs more than one round of help. Keep that voice conversation open to receive the spoken result; ending it or restarting OpenClaw can leave the answer available only through chat.

> When you interrupt your Claw on a phone call, it now uses the phone service’s playback confirmation to avoid treating an answer you never heard as already spoken. GPT-Live calls through OpenClaw can also continue after an occasional recoverable audio error, though you may hear a brief gap. Repeated failures can still end the call; see the Voice Call guide for setup and troubleshooting.

> An explanation with a little code in it can now be read aloud instead of being skipped or replaced with a message to look at the screen. This applies to spoken replies and Talk when speech is enabled. Answers that are mostly code still follow the existing rules for keeping that content on screen.

> You have more choices for making images and transcribing voice notes, and choosing the model behind your Claw is easier too. Model menus are searchable, saved choices keep the right settings, and the controls stop offering options a model cannot use. For people working with Codex, Claude, or their own AI server, there are also fixes for missing instructions, interrupted work, and confusing sign-in failures.

> Image, music, and video jobs can finish and save their results even when the plugin setup that started them is replaced. Related fixes keep connections available for speech and document analysis and prevent the last part of streamed audio from being lost. Paid generation that has already started may continue after you cancel.

> Google Meet and voice sessions can now ask a separately configured agent for help even when the original conversation has a locked model choice. That agent uses its own conversation without copying your earlier chat, and its own model restrictions still apply. Failed Chrome meeting starts also try to stop the audio they opened and close only newly created tabs, leaving your existing tabs alone.

Source: https://docs.openclaw.ai/releases/2026.9.4
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/OpenClaw/2026-09-11-messages-arriving-while-openclaw-is-paused-now-wait-until-it-is-ready-again-and|Messages arriving while OpenClaw is paused now wait until it is ready again…]] · Enterprise and Administration
- [[Changes/OpenClaw/2026-09-11-images-you-send-stay-visible-while-the-conversation-updates-and-scrolling-back-t|Images you send stay visible while the conversation updates, and scrolling back…]] · Files and Data
- [[Changes/OpenClaw/2026-09-11-7-automation-and-scheduling-changes-in-v2026-9-4|7 Automation and Scheduling changes in v2026.9.4]] · Automation and Scheduling
- [[Changes/OpenClaw/2026-09-11-with-diagnostic-recording-enabled-openrouter-can-return-finished-music-or-a-usag|With diagnostic recording enabled, OpenRouter can return finished music…]] · Music Generation
- [[Changes/OpenClaw/2026-09-11-18-developer-workflow-changes-in-v2026-9-4|18 Developer Workflow changes in v2026.9.4]] · Developer Workflow
- [[Changes/OpenClaw/2026-09-11-2-reliability-and-performance-changes-in-v2026-9-4|2 Reliability and Performance changes in v2026.9.4]] · Reliability and Performance
- [[Changes/OpenClaw/2026-09-11-16-mobile-and-desktop-changes-in-v2026-9-4|16 Mobile and Desktop changes in v2026.9.4]] · Mobile and Desktop
- [[Changes/OpenClaw/2026-09-11-the-bundled-video-frames-skill-and-its-helper-script-have-been-removed-if-you-us|The bundled video-frames skill and its helper script have been removed]] · Multimodal Input
- [[Changes/OpenClaw/2026-09-11-5-interface-experience-changes-in-v2026-9-4|5 Interface Experience changes in v2026.9.4]] · Interface Experience
- [[Changes/OpenClaw/2026-09-11-14-memory-and-personalization-changes-in-v2026-9-4|14 Memory and Personalization changes in v2026.9.4]] · Memory and Personalization
- [[Changes/OpenClaw/2026-09-11-you-can-now-answer-your-claw-s-questions-and-enter-secrets-from-the-terminal-wit|Answer your Claw’s questions and enter secrets from the terminal, with clearer…]] · Developer Workflow
- [[Changes/OpenClaw/2026-09-11-2-image-generation-changes-in-v2026-9-4|2 Image Generation changes in v2026.9.4]] · Image Generation
- [[Changes/OpenClaw/2026-09-11-3-pricing-model-changes-in-v2026-9-4|3 Pricing Model changes in v2026.9.4]] · Pricing Model
- [[Changes/OpenClaw/2026-09-11-you-can-now-reach-the-official-app-store-listing-straight-from-the-iphone-setup|Reach the official App Store listing straight from the iPhone setup guide]] · Mobile and Desktop
- [[Changes/OpenClaw/2026-09-11-5-editor-experience-changes-in-v2026-9-4|5 Editor Experience changes in v2026.9.4]] · Editor Experience
- [[Changes/OpenClaw/2026-09-11-you-can-now-choose-deepgram-flux-to-turn-incoming-voice-notes-into-text-your-cla|Choose Deepgram Flux to turn incoming voice notes into text your Claw can use…]] · Voice and Audio
- [[Changes/OpenClaw/2026-09-11-12-safety-and-privacy-changes-in-v2026-9-4|12 Safety and Privacy changes in v2026.9.4]] · Safety and Privacy
- [[Changes/OpenClaw/2026-09-11-22-apps-and-integrations-changes-in-v2026-9-4|22 Apps and Integrations changes in v2026.9.4]] · Apps and Integrations
- [[Changes/OpenClaw/2026-09-11-20-model-support-changes-in-v2026-9-4|20 Model Support changes in v2026.9.4]] · Model Support
- [[Changes/OpenClaw/2026-09-11-14-account-and-access-changes-in-v2026-9-4|14 Account and Access changes in v2026.9.4]] · Account and Access
- [[Changes/OpenClaw/2026-09-11-you-can-now-search-installed-and-available-plugins-together-browse-by-purpose-an|Search installed and available plugins together, browse by purpose, and keep…]] · Apps and Integrations
- [[Changes/OpenClaw/2026-09-11-3-search-and-browsing-changes-in-v2026-9-4|3 Search and Browsing changes in v2026.9.4]] · Search and Browsing
- [[Changes/OpenClaw/2026-09-11-you-can-now-enable-desktop-access-for-azure-cloud-workers-whether-openclaw-manag|Enable desktop access for Azure cloud workers , whether OpenClaw manages them…]] · Mobile and Desktop
- [[Changes/OpenClaw/2026-09-11-3-collaboration-changes-in-v2026-9-4|3 Collaboration changes in v2026.9.4]] · Collaboration
- [[Changes/OpenClaw/2026-09-11-25-agent-mode-changes-in-v2026-9-4|25 Agent Mode changes in v2026.9.4]] · Agent Mode
- [[Changes/OpenClaw/2026-09-11-2-context-window-changes-in-v2026-9-4|2 Context Window changes in v2026.9.4]] · Context Window
- [[Changes/OpenClaw/2026-09-11-56-other-changes-in-v2026-9-4|56 other changes in v2026.9.4]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Voice and Audio

- Earlier: 2026-09-10 · Raycast · [[Changes/Raycast/2026-09-10-dictation-improved-reliability-when-the-active-audio-device-changes|Dictation: Improved reliability when the active audio device changes]]
- Later: 2026-09-12 · Qoder · [[Changes/Qoder/2026-09-12-real-time-voice-improved-connection-stability-reducing-the-likelihood-of-unexpec|Real-time voice: Improved connection stability, reducing the likelihood…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-07-09 · Descript · [[Changes/Descript/2018-07-09-type-in-parentheses-to-add-notes-to-your-script-that-don-t-affect-the-audio-text|Support for Inline Notes]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20openclaw-2026-09-11-cf93d0&body=Card%3A%20Changes%2FOpenClaw%2F2026-09-11-8-voice-and-audio-changes-in-v2026-9-4.md%0ACard%20ID%3A%20openclaw-2026-09-11-cf93d0%0ASource%3A%20https%3A%2F%2Fdocs.openclaw.ai%2Freleases%2F2026.9.4%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->