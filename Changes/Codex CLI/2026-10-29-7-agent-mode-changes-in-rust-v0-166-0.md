---
card_id: codex-cli-2026-10-29-fc5522
date: '2026-10-29'
description: 'Codex CLI · 2026-10-29 · Agent Mode: 7 changes in 0.166.0 — #57278 Refactor
  agent spawning, startup, and communication helpers @rhan-oai'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1211
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: e658099e3bdf22be0a25be9f790bf5c4b40de0ab0a5be603f81c58a23a8bbbb8
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-10-29-fc5522
  comparison: ''
  date: '2026-10-29'
  description: 'Codex CLI — 0.166.0: 7 Agent Mode changes'
  evidence:
  - quote: '#57278 Refactor agent spawning, startup, and communication helpers @rhan-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57315 Keep failed subagents from marking tasks as needing attention @bc-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57441 Add Guardian native multi-agent history feature flag @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57448 Preserve native multi-agent calls in Guardian review history @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57451 Route state-changing multi-agent calls through Guardian review
      @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57455 Centralize Guardian classification of multi-agent tool calls @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57615 Preserve rollout tracing across sub-agent reloads @cassirer-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 7-agent-mode-changes-in-rust-v0-166-0
  source_release: codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a
  source_type: github_releases
  theme: agent-mode
  title: 7 Agent Mode changes in rust-v0.166.0
  type: change
related_changes:
- '[[Changes/OpenCode/2026-10-27-2-agent-mode-changes-in-v2-2-0|2 Agent Mode changes
  in v2.2.0]]'
- '[[Changes/OpenHands/2026-10-27-feat-verify-stand-in-for-digitalocean-so-managed-agents-can-be-verified-by-enyst|feat(verify):
  stand in for DigitalOcean so Managed Agents can be verified]]'
- '[[Changes/Kimi Code/2026-10-28-2-agent-mode-changes-in-kimi-code-2-4-0|2 Agent
  Mode changes in Kimi Code 2.4.0]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a|codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a]]'
source_type: github_releases
theme: agent-mode
title: 7 Agent Mode changes in rust-v0.166.0
type: change
---

<!-- chronolog:begin region="header" -->
# 7 Agent Mode changes in rust-v0.166.0

**Codex CLI** · 2026-10-29 · [[Themes/agent-mode|Agent Mode]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.166.0) · from [[Releases/Codex CLI/codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a|0.166.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> #57278 Refactor agent spawning, startup, and communication helpers @rhan-oai

> #57315 Keep failed subagents from marking tasks as needing attention @bc-openai

> #57441 Add Guardian native multi-agent history feature flag @jif-oai

> #57448 Preserve native multi-agent calls in Guardian review history @jif-oai

> #57451 Route state-changing multi-agent calls through Guardian review @jif-oai

> #57455 Centralize Guardian classification of multi-agent tool calls @jif-oai

> #57615 Preserve rollout tracing across sub-agent reloads @cassirer-openai

Source: https://github.com/openai/codex/releases/tag/rust-v0.166.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-10-29-57503-fix-macos-standalone-release-pruning-etraut-openai|♯57503 Fix macOS standalone release pruning @etraut-openai]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-10-29-3-image-generation-changes-in-rust-v0-166-0|3 Image Generation changes in rust-v0.166.0]] · Image Generation
- [[Changes/Codex CLI/2026-10-29-10-developer-workflow-changes-in-rust-v0-166-0|10 Developer Workflow changes in rust-v0.166.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-10-29-22-apps-and-integrations-changes-in-rust-v0-166-0|22 Apps and Integrations changes in rust-v0.166.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-10-29-57342-separate-tui-session-resume-preparation-from-activation-bc-openai|♯57342 Separate TUI session resume preparation from activation @bc-openai]] · Projects and Workspaces
- [[Changes/Codex CLI/2026-10-29-12-interface-experience-changes-in-rust-v0-166-0|12 Interface Experience changes in rust-v0.166.0]] · Interface Experience
- [[Changes/Codex CLI/2026-10-29-3-editor-experience-changes-in-rust-v0-166-0|3 Editor Experience changes in rust-v0.166.0]] · Editor Experience
- [[Changes/Codex CLI/2026-10-29-10-model-support-changes-in-rust-v0-166-0|10 Model Support changes in rust-v0.166.0]] · Model Support
- [[Changes/Codex CLI/2026-10-29-57542-add-model-gated-literature-search-to-standalone-web-search-rhan-oai|♯57542 Add model-gated literature search to standalone web search @rhan-oai]] · Search and Browsing
- [[Changes/Codex CLI/2026-10-29-10-safety-and-privacy-changes-in-rust-v0-166-0|10 Safety and Privacy changes in rust-v0.166.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-10-29-57226-allow-nfs-database-migration-with-shared-file-permissions-dkovalenko-oai|♯57226 Allow NFS database migration with shared file permissions @dkovalenko-oai]] · Collaboration
- [[Changes/Codex CLI/2026-10-29-8-account-and-access-changes-in-rust-v0-166-0|8 Account and Access changes in rust-v0.166.0]] · Account and Access
- [[Changes/Codex CLI/2026-10-29-2-memory-and-personalization-changes-in-rust-v0-166-0|2 Memory and Personalization changes in rust-v0.166.0]] · Memory and Personalization
- [[Changes/Codex CLI/2026-10-29-13-context-window-changes-in-rust-v0-166-0|13 Context Window changes in rust-v0.166.0]] · Context Window
- [[Changes/Codex CLI/2026-10-29-173-other-changes-in-rust-v0-166-0|173 other changes in rust-v0.166.0]] · Other changes
- [[Changes/Codex CLI/2026-10-29-56495-add-paginated-channel-subscription-queries-to-the-local-message-board-feli|♯56495 Add paginated channel subscription queries to the local message board @felixxia-oai]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-10-28 · Kimi Code · [[Changes/Kimi Code/2026-10-28-2-agent-mode-changes-in-kimi-code-2-4-0|2 Agent Mode changes in Kimi Code 2.4.0]]
- Later: 2026-10-29 · Open WebUI · [[Changes/Open WebUI/2026-10-29-photos-for-sub-agents-models-can-now-hand-a-photo-attached-in-the-chat-to-a-sub|🤖 Photos for sub-agents. Models can now hand a photo attached in the chat…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-10-29-fc5522&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-10-29-7-agent-mode-changes-in-rust-v0-166-0.md%0ACard%20ID%3A%20codex-cli-2026-10-29-fc5522%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.166.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->