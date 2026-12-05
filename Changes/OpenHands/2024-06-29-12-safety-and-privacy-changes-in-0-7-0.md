---
card_id: openhands-2024-06-29-76d733
date: '2024-06-29'
description: 'OpenHands · 2024-06-29 · Safety and Privacy: 12 changes in 0.7.0 — Makefile
  setup-config to store the persist_sandbox boolean value by @mohammadkazem-sadoughi…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1432
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: ba38a221df07c5a8d0ef71b565dfe2a88af0711cb993663fb77549130ac07edd
product: openhands
product_name: OpenHands
record:
  card_id: openhands-2024-06-29-76d733
  comparison: ''
  date: '2024-06-29'
  description: 'OpenHands — 0.7.0: 12 Safety and Privacy changes'
  evidence:
  - quote: Makefile setup-config to store the persist_sandbox boolean value by @mohammadkazem-sadoughi
      in https://github.com/OpenDevin/OpenDevin/pull/2304
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Dockerfile for make plugins sandbox-agnostic by @yufansong in https://github.com/OpenDevin/OpenDevin/pull/2409
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Make plugins sandbox-agnostic by @Shimada666 in https://github.com/OpenDevin/OpenDevin/pull/2101
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Always pull sandbox image by @SmartManoj in https://github.com/OpenDevin/OpenDevin/pull/2538
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: 'Evaluation time travel: build sandbox on the fly by @li-boxuan in https://github.com/OpenDevin/OpenDevin/pull/2491'
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Enable test_agnostic_sandbox_jupyter_agentskills_fileop_pwd in CI by @li-boxuan
      in https://github.com/OpenDevin/OpenDevin/pull/2534
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Revert "Always pull sandbox image" by @Shimada666 in https://github.com/OpenDevin/OpenDevin/pull/2560
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Remove PERSIST_SANDBOX=true option by @mamoodi in https://github.com/OpenDevin/OpenDevin/pull/2591
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Default makefile for persist_sandbox to be false by @mamoodi in https://github.com/OpenDevin/OpenDevin/pull/2605
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: 'feat: allow SANDBOX_CONTAINER_IMAGEs built from opendevin/sandbox:main
      by @xverges in https://github.com/OpenDevin/OpenDevin/pull/2622'
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: Added Documentation for How To Run Custom Sandbox Image by @sheunaluko
      in https://github.com/OpenDevin/OpenDevin/pull/2637
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  - quote: 'docs: Update custom_sandbox_guide.md by @xingyaoww in https://github.com/OpenDevin/OpenDevin/pull/2650'
    source_release: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: openhands
  product_name: OpenHands
  slug: 12-safety-and-privacy-changes-in-0-7-0
  source_release: openhands-2024-06-29-0-7-0-github-163149742-cace6f1a
  source_type: github_releases
  theme: safety-privacy
  title: 12 Safety and Privacy changes in 0.7.0
  type: change
related_changes:
- '[[Changes/Runway/2024-06-14-creating-a-custom-voice-will-now-require-explicit-user-consent|Voice
  Verification]]'
- '[[Changes/Open WebUI/2024-06-27-2-safety-and-privacy-changes-in-v0-3-6|2 Safety
  and Privacy changes in v0.3.6]]'
- '[[Changes/Dify/2024-06-28-feat-permission-and-security-fixes-by-chazzhou-in-https-github-com-langgenius-di|feat:
  permission and security fixes]]'
source_release: '[[Releases/OpenHands/openhands-2024-06-29-0-7-0-github-163149742-cace6f1a|openhands-2024-06-29-0-7-0-github-163149742-cace6f1a]]'
source_type: github_releases
theme: safety-privacy
title: 12 Safety and Privacy changes in 0.7.0
type: change
---

<!-- chronolog:begin region="header" -->
# 12 Safety and Privacy changes in 0.7.0

**OpenHands** · 2024-06-29 · [[Themes/safety-privacy|Safety and Privacy]] · Digest · [Official source](https://github.com/OpenHands/OpenHands/releases/tag/0.7.0) · from [[Releases/OpenHands/openhands-2024-06-29-0-7-0-github-163149742-cace6f1a|0.7.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Makefile setup-config to store the persist_sandbox boolean value by @mohammadkazem-sadoughi in https://github.com/OpenDevin/OpenDevin/pull/2304

> Dockerfile for make plugins sandbox-agnostic by @yufansong in https://github.com/OpenDevin/OpenDevin/pull/2409

> Make plugins sandbox-agnostic by @Shimada666 in https://github.com/OpenDevin/OpenDevin/pull/2101

> Always pull sandbox image by @SmartManoj in https://github.com/OpenDevin/OpenDevin/pull/2538

> Evaluation time travel: build sandbox on the fly by @li-boxuan in https://github.com/OpenDevin/OpenDevin/pull/2491

> Enable test_agnostic_sandbox_jupyter_agentskills_fileop_pwd in CI by @li-boxuan in https://github.com/OpenDevin/OpenDevin/pull/2534

> Revert "Always pull sandbox image" by @Shimada666 in https://github.com/OpenDevin/OpenDevin/pull/2560

> Remove PERSIST_SANDBOX=true option by @mamoodi in https://github.com/OpenDevin/OpenDevin/pull/2591

> Default makefile for persist_sandbox to be false by @mamoodi in https://github.com/OpenDevin/OpenDevin/pull/2605

> feat: allow SANDBOX_CONTAINER_IMAGEs built from opendevin/sandbox:main by @xverges in https://github.com/OpenDevin/OpenDevin/pull/2622

> Added Documentation for How To Run Custom Sandbox Image by @sheunaluko in https://github.com/OpenDevin/OpenDevin/pull/2637

> docs: Update custom_sandbox_guide.md by @xingyaoww in https://github.com/OpenDevin/OpenDevin/pull/2650

Source: https://github.com/OpenHands/OpenHands/releases/tag/0.7.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/OpenHands/2024-06-29-10-apps-and-integrations-changes-in-0-7-0|10 Apps and Integrations changes in 0.7.0]] · Apps and Integrations
- [[Changes/OpenHands/2024-06-29-5-search-and-browsing-changes-in-0-7-0|5 Search and Browsing changes in 0.7.0]] · Search and Browsing
- [[Changes/OpenHands/2024-06-29-3-agent-mode-changes-in-0-7-0|3 Agent Mode changes in 0.7.0]] · Agent Mode
- [[Changes/OpenHands/2024-06-29-2-model-support-changes-in-0-7-0|2 Model Support changes in 0.7.0]] · Model Support
- [[Changes/OpenHands/2024-06-29-add-links-to-a-feedback-sharing-site-by-neubig-in-https-github-com-opendevin-ope|Add links to a feedback sharing site]] · Collaboration
- [[Changes/OpenHands/2024-06-29-3-editor-experience-changes-in-0-7-0|3 Editor Experience changes in 0.7.0]] · Editor Experience
- [[Changes/OpenHands/2024-06-29-2-files-and-data-changes-in-0-7-0|2 Files and Data changes in 0.7.0]] · Files and Data
- [[Changes/OpenHands/2024-06-29-4-developer-workflow-changes-in-0-7-0|4 Developer Workflow changes in 0.7.0]] · Developer Workflow
- [[Changes/OpenHands/2024-06-29-2-mobile-and-desktop-changes-in-0-7-0|2 Mobile and Desktop changes in 0.7.0]] · Mobile and Desktop
- [[Changes/OpenHands/2024-06-29-159-other-changes-in-0-7-0|159 other changes in 0.7.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2024-06-28 · Dify · [[Changes/Dify/2024-06-28-feat-permission-and-security-fixes-by-chazzhou-in-https-github-com-langgenius-di|feat: permission and security fixes]]
- Later: 2024-06-30 · Open WebUI · [[Changes/Open WebUI/2024-06-30-dependency-update-upgraded-authlib-from-version-1-3-0-to-1-3-1-to-ensure-better|📦 Dependency Update]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20openhands-2024-06-29-76d733&body=Card%3A%20Changes%2FOpenHands%2F2024-06-29-12-safety-and-privacy-changes-in-0-7-0.md%0ACard%20ID%3A%20openhands-2024-06-29-76d733%0ASource%3A%20https%3A%2F%2Fgithub.com%2FOpenHands%2FOpenHands%2Freleases%2Ftag%2F0.7.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->