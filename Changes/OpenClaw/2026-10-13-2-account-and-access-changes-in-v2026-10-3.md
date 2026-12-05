---
card_id: openclaw-2026-10-13-0d4ccb
date: '2026-10-13'
description: 'OpenClaw · 2026-10-13 · Account and Access: 2 changes in v2026.10.3
  — MiniMax sign-in renewal. Global and CN OAuth sign-ins renew expired tokens at
  their…'
diffusion:
  first_in_tracked: "[[Changes/Notion/2020-07-28-sign-into-notion-with-your-apple-id-the-perfect-combination-of-speedy-and-secure|Sign
    into Notion with your Apple ID \U0001F5DD️ The perfect combination of speedy and
    secure]]"
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2268
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: account-access
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 0f6e3085fa52a10828d0882c95f45bdfc819238c4fc10d30167e24964eaddbf6
product: openclaw
product_name: OpenClaw
record:
  card_id: openclaw-2026-10-13-0d4ccb
  comparison: ''
  date: '2026-10-13'
  description: 'OpenClaw — v2026.10.3: 2 Account and Access changes'
  evidence:
  - quote: 'MiniMax sign-in renewal. Global and CN OAuth sign-ins renew expired tokens
      at their issuing regional account endpoint. Older saved sign-ins and region
      changes require one new login with openclaw models auth login --provider minimax-portal
      . See the MiniMax guide . #160459 , thanks to @masatohoshino , @RomneyDa , @rongtianhua
      and @mychataa .'
    source_release: https://docs.openclaw.ai/releases/2026.10.3
  - quote: 'Saved sign-ins during Doctor repairs. An unreadable legacy auth file no
      longer causes the affected cleanup to discard saved OAuth profiles. Doctor identifies
      the file to inspect or restore before retrying, while unrelated repairs can
      continue. Previously deleted profiles and retired credential imports are not
      restored. See Doctor state recovery guidance . #170256 , thanks to @steipete
      and @nosmile99 .'
    source_release: https://docs.openclaw.ai/releases/2026.10.3
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: openclaw
  product_name: OpenClaw
  slug: 2-account-and-access-changes-in-v2026-10-3
  source_release: openclaw-2026-10-13-v2026-10-3-54cedb60
  source_type: openclaw_changelog
  theme: account-access
  title: 2 Account and Access changes in v2026.10.3
  type: change
related_changes:
- '[[Changes/Google Antigravity/2026-10-12-onboarding-now-shows-what-antigravity-can-do-between-signing-in-and-accepting-th|Onboarding
  now shows what Antigravity can do between signing in and accepting…]]'
- '[[Changes/Cline/2026-10-13-2-account-and-access-changes-in-v4-1-24|2 Account and
  Access changes in v4.1.24]]'
- '[[Changes/GitHub Copilot CLI/2026-10-13-power-bi-and-bluebird-mcp-servers-accept-their-published-resource-scopes-during|Power
  BI and Bluebird MCP servers accept their published resource scopes during sign-in]]'
source_release: '[[Releases/OpenClaw/openclaw-2026-10-13-v2026-10-3-54cedb60|openclaw-2026-10-13-v2026-10-3-54cedb60]]'
source_type: openclaw_changelog
theme: account-access
title: 2 Account and Access changes in v2026.10.3
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Account and Access changes in v2026.10.3

**OpenClaw** · 2026-10-13 · [[Themes/account-access|Account and Access]] · Digest · [Official source](https://docs.openclaw.ai/releases/2026.10.3) · from [[Releases/OpenClaw/openclaw-2026-10-13-v2026-10-3-54cedb60|v2026.10.3]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> MiniMax sign-in renewal. Global and CN OAuth sign-ins renew expired tokens at their issuing regional account endpoint. Older saved sign-ins and region changes require one new login with openclaw models auth login --provider minimax-portal . See the MiniMax guide . #160459 , thanks to @masatohoshino , @RomneyDa , @rongtianhua and @mychataa .

> Saved sign-ins during Doctor repairs. An unreadable legacy auth file no longer causes the affected cleanup to discard saved OAuth profiles. Doctor identifies the file to inspect or restore before retrying, while unrelated repairs can continue. Previously deleted profiles and retired credential imports are not restored. See Doctor state recovery guidance . #170256 , thanks to @steipete and @nosmile99 .

Source: https://docs.openclaw.ai/releases/2026.10.3
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/OpenClaw/2026-10-13-replies-after-native-compaction-the-next-message-waits-for-saved-conversation-hi|Replies after native compaction]] · Context Window
- [[Changes/OpenClaw/2026-10-13-5-memory-and-personalization-changes-in-v2026-10-3|5 Memory and Personalization changes in v2026.10.3]] · Memory and Personalization
- [[Changes/OpenClaw/2026-10-13-claude-cli-session-tools-later-turns-keep-their-authorized-session-history-and-a|Claude CLI session tools]] · Projects and Workspaces
- [[Changes/OpenClaw/2026-10-13-7-apps-and-integrations-changes-in-v2026-10-3|7 Apps and Integrations changes in v2026.10.3]] · Apps and Integrations
- [[Changes/OpenClaw/2026-10-13-muse-wonder-meta-users-can-select-muse-wonder-with-text-and-image-input-and-max|Muse Wonder. Meta users can select Muse Wonder with text and image input and max thinking]] · Model Support
- [[Changes/OpenClaw/2026-10-13-5-developer-workflow-changes-in-v2026-10-3|5 Developer Workflow changes in v2026.10.3]] · Developer Workflow
- [[Changes/OpenClaw/2026-10-13-windows-service-accounts-updates-recognize-different-task-scheduler-names-for-th|Windows service accounts]] · Automation and Scheduling
- [[Changes/OpenClaw/2026-10-13-3-safety-and-privacy-changes-in-v2026-10-3|3 Safety and Privacy changes in v2026.10.3]] · Safety and Privacy
- [[Changes/OpenClaw/2026-10-13-3-model-support-changes-in-v2026-10-3|3 Model Support changes in v2026.10.3]] · Model Support
- [[Changes/OpenClaw/2026-10-13-24-other-changes-in-v2026-10-3|24 other changes in v2026.10.3]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Account and Access

- Earlier: 2026-10-13 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-10-13-power-bi-and-bluebird-mcp-servers-accept-their-published-resource-scopes-during|Power BI and Bluebird MCP servers accept their published resource scopes during sign-in]]
- Later: 2026-10-14 · Claude Code · [[Changes/Claude Code/2026-10-14-improved-the-error-shown-when-a-cloud-session-is-refused-because-your-claude-ai|Improved the error shown when a cloud session is refused because your claude.ai…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Notion · [[Changes/Notion/2020-07-28-sign-into-notion-with-your-apple-id-the-perfect-combination-of-speedy-and-secure|Sign into Notion with your Apple ID 🗝️ The perfect combination of speedy and secure]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20openclaw-2026-10-13-0d4ccb&body=Card%3A%20Changes%2FOpenClaw%2F2026-10-13-2-account-and-access-changes-in-v2026-10-3.md%0ACard%20ID%3A%20openclaw-2026-10-13-0d4ccb%0ASource%3A%20https%3A%2F%2Fdocs.openclaw.ai%2Freleases%2F2026.10.3%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->