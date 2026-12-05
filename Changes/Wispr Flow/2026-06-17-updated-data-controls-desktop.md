---
card_id: wispr-flow-2026-06-17-2c8d3a
date: '2026-06-17'
description: 'Wispr Flow · 2026-06-17 · Safety and Privacy: We''re introducing Cloud
  Sync , a new setting alongside Privacy Mode that gives you more granular control
  over how…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2150
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: change
machine_hash: 5a5367515be0c24039b7a7fd27b35bd1811cf1968bea324bc6a34367dc5a4a41
product: wispr-flow
product_name: Wispr Flow
record:
  ai_generated: true
  card_id: wispr-flow-2026-06-17-2c8d3a
  comparison: ''
  confidence: low
  date: '2026-06-17'
  description: 'Wispr Flow — Wispr Flow updates — 2026-06-17: We''re introducing Cloud
    Sync , a new setting alongside Privacy Mode that gives you more granular control
    over how Flow handles your data.'
  evidence:
  - quote: We're introducing Cloud Sync , a new setting alongside Privacy Mode that
      gives you more granular control over how Flow handles your data.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: 'Why we''re making this change: To support upcoming features like personalized
      speech models, Flow needs to store your transcription data on our servers. Until
      now, Privacy Mode meant zero data retention: nothing stored, nothing trained
      on. That was the right default when Flow was purely a dictation tool, but it
      also meant we couldn''t build features that depend on your history, like syncing
      notes across devices or learning how you speak to improve accuracy over time.'
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: 'Rather than weaken Privacy Mode, we split it into two independent controls:'
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: Privacy Mode controls whether your data can be used for model training.
      This hasn't changed. With Privacy Mode on, none of your data is used to train
      or improve AI models, by us or any third party.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: Cloud Sync controls whether your transcription data (transcripts, audio,
      and dictation history) is stored on Wispr's servers. Turning Cloud Sync on unlocks
      cross-device sync for Wispr Scratchpad and enables future features.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: 'What this means for existing users:'
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: If you had Privacy Mode on, nothing changes automatically. Privacy Mode
      remains on, and Cloud Sync stays off. This is identical to the previous level
      of privacy → zero data retention for all audio and transcript data.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: 'If you had Privacy Mode off: Nothing changes. Your settings carry forward
      as-is.'
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: When you're ready to try features that require Cloud Sync, or want to enable
      cross-device sync, Wispr will prompt you to turn it on. You're always in control.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: Your dictionary, snippets, and custom prompts continue to sync across devices,
      regardless of your Cloud Sync setting. Wispr Scratchpad requires Cloud Sync
      to be enabled for cross-device sync.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  - quote: For the full breakdown, see our updated Data Controls page.
    source_release: https://wisprflow.ai/whats-new#june-17-2026
  extractor_version: fallback-v5
  impact: significant
  kind: change
  product: wispr-flow
  product_name: Wispr Flow
  slug: updated-data-controls-desktop
  source_release: wispr-flow-2026-06-17-2026-06-17-95ed7bc8
  source_type: wispr_flow_changelog
  theme: safety-privacy
  theme_resolution: semantic-boundary-review-v1
  title: Updated data controls (Desktop)
  type: change
related_changes:
- '[[Changes/Codex CLI/2026-06-15-27490-remove-tui-legacy-windows-sandbox-dependency-etraut-openai|♯27490
  Remove TUI legacy Windows sandbox dependency @etraut-openai]]'
- '[[Changes/Claude Code/2026-06-17-added-sandbox-allowappleevents-opt-in-setting-that-lets-sandboxed-commands-send|Added
  sandbox.allowAppleEvents opt-in setting that lets sandboxed commands send…]]'
- '[[Changes/Devin/2026-06-17-devin-review-security-findings|Devin Review: Security
  Findings]]'
source_release: '[[Releases/Wispr Flow/wispr-flow-2026-06-17-2026-06-17-95ed7bc8|wispr-flow-2026-06-17-2026-06-17-95ed7bc8]]'
source_type: wispr_flow_changelog
theme: safety-privacy
title: Updated data controls (Desktop)
type: change
---

<!-- chronolog:begin region="header" -->
# Updated data controls (Desktop)

**Wispr Flow** · 2026-06-17 · [[Themes/safety-privacy|Safety and Privacy]] · [Official source](https://wisprflow.ai/whats-new#june-17-2026) · from [[Releases/Wispr Flow/wispr-flow-2026-06-17-2026-06-17-95ed7bc8|Wispr Flow updates — 2026-06-17]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> We're introducing Cloud Sync , a new setting alongside Privacy Mode that gives you more granular control over how Flow handles your data.
>
> Why we're making this change: To support upcoming features like personalized speech models, Flow needs to store your transcription data on our servers. Until now, Privacy Mode meant zero data retention: nothing stored, nothing trained on. That was the right default when Flow was purely a dictation tool, but it also meant we couldn't build features that depend on your history, like syncing notes across devices or learning how you speak to improve accuracy over time.
>
> Rather than weaken Privacy Mode, we split it into two independent controls:
>
> Privacy Mode controls whether your data can be used for model training. This hasn't changed. With Privacy Mode on, none of your data is used to train or improve AI models, by us or any third party.
>
> Cloud Sync controls whether your transcription data (transcripts, audio, and dictation history) is stored on Wispr's servers. Turning Cloud Sync on unlocks cross-device sync for Wispr Scratchpad and enables future features.
>
> What this means for existing users:
>
> If you had Privacy Mode on, nothing changes automatically. Privacy Mode remains on, and Cloud Sync stays off. This is identical to the previous level of privacy → zero data retention for all audio and transcript data.
>
> If you had Privacy Mode off: Nothing changes. Your settings carry forward as-is.
>
> When you're ready to try features that require Cloud Sync, or want to enable cross-device sync, Wispr will prompt you to turn it on. You're always in control.
>
> Your dictionary, snippets, and custom prompts continue to sync across devices, regardless of your Cloud Sync setting. Wispr Scratchpad requires Cloud Sync to be enabled for cross-device sync.
>
> For the full breakdown, see our updated Data Controls page.
>
> Source: https://wisprflow.ai/whats-new#june-17-2026
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Wispr Flow/2026-06-17-a-more-reliable-wispr-flow-desktop|A more reliable Wispr Flow (Desktop)]] · Voice and Audio
- [[Changes/Wispr Flow/2026-06-17-smarter-faster-backspace-ios|Smarter, Faster Backspace (iOS)]] · Reliability and Performance
- [[Changes/Wispr Flow/2026-06-17-one-tap-retry-for-failed-transcripts-ios|One-Tap Retry for Failed Transcripts (iOS)]] · Mobile and Desktop
- [[Changes/Wispr Flow/2026-06-17-always-on-live-dictation-timer-ios|Always-On Live Dictation Timer (iOS)]] · Interface Experience
- [[Changes/Wispr Flow/2026-06-17-never-lose-a-dictation-again-ios|Never Lose a Dictation Again (iOS)]] · Voice and Audio
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2026-06-17 · Devin · [[Changes/Devin/2026-06-17-devin-review-security-findings|Devin Review: Security Findings]]
- Later: 2026-06-18 · ChatGPT · [[Changes/ChatGPT/2026-06-18-app-permission-controls-you-can-now-choose-when-chatgpt-asks-before-using-connec|App permission controls: You can now choose when ChatGPT asks before using connected apps]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20wispr-flow-2026-06-17-2c8d3a&body=Card%3A%20Changes%2FWispr%20Flow%2F2026-06-17-updated-data-controls-desktop.md%0ACard%20ID%3A%20wispr-flow-2026-06-17-2c8d3a%0ASource%3A%20https%3A%2F%2Fwisprflow.ai%2Fwhats-new%23june-17-2026%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->