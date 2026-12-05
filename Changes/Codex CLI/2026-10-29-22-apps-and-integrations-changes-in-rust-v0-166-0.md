---
card_id: codex-cli-2026-10-29-53761e
date: '2026-10-29'
description: 'Codex CLI · 2026-10-29 · Apps and Integrations: 22 changes in 0.166.0
  — #56483 Allow installed plugin metadata to skip display enrichment @bkotsopoulos'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If
    you have a recording with each speaker with a different microphone, or saved…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2876
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: apps-integrations
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 5c7be9c2557f5e97a4f7a90788058d25caef87253dcc83d0aad0555bd0962ac4
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-10-29-53761e
  comparison: ''
  date: '2026-10-29'
  description: 'Codex CLI — 0.166.0: 22 Apps and Integrations changes'
  evidence:
  - quote: '#56483 Allow installed plugin metadata to skip display enrichment @bkotsopoulos'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#56530 Record skill and plugin catalog sizes on publication @TAFOYA-OAI'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#56553 Include environment hooks in thread hook listings @andrewgu-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57174 Add scoped request-body secret substitution to MITM hooks @viyatb-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57196 Isolate MCP inputs and timeouts for callers sharing a connection
      @charliemarsh-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57198 Report the local command working directory in PreToolUse hooks
      @eternal-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57210 Add opt-in protocol discovery for local stdio MCP servers @charliemarsh-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57211 Share eligible local stdio MCP connections across chats @charliemarsh-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57228 Give remote control pairing a 35-second deadline @etraut-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57239 Make the MCP HTTP probe timeout test deterministic @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57249 Allow disabling plugin discovery prefetch at app-server startup
      @zamoshchin-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57257 Avoid unnecessary connector directory work for tool suggestions
      @charliemarsh-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57258 Reduce remote plugin catalog cache probing overhead @charliemarsh-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57280 Preserve full MCP results in rollout traces @cassirer-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57290 Add a plugin process host with bounded IPC and lifecycle management
      @joesavona'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57294 Extract plugin manager errors and box realtime handoff routing
      @TAFOYA-OAI'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57317 Add opt-in concise hints for explicitly selected plugins @adaley-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57508 Add a bounded V8 runtime for UI plugin processes @joesavona'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57572 Support Apps tool catalogs without shared snapshots @bkotsopoulos'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57742 Avoid recompiling Bazel integration tests for runtime fixture changes
      @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57743 Move Guardian MCP elicitation helpers into the reviewer crate @jif-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  - quote: '#57819 Load up to eight plugins concurrently @bc-openai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.166.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 22-apps-and-integrations-changes-in-rust-v0-166-0
  source_release: codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a
  source_type: github_releases
  theme: apps-integrations
  title: 22 Apps and Integrations changes in rust-v0.166.0
  type: change
related_changes:
- '[[Changes/Kimi Code/2026-10-28-reconnect-workspace-mcp-servers-automatically-with-backoff-when-the-initial-conn|Reconnect
  workspace MCP servers automatically with backoff when the initial…]]'
- '[[Changes/Suno/2026-10-28-connect-suno-to-claude-chatgpt-claude-code-and-other-mcp-clients-then-create-mus|Connect
  Suno to Claude, ChatGPT, Claude Code and other MCP clients, then create…]]'
- '[[Changes/Superwhisper/2026-10-28-muffle-now-works-alongside-finetune-and-soundsource-and-steps-aside-for-backgrou|Muffle
  now works alongside FineTune and SoundSource, and steps aside for Background Music]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a|codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a]]'
source_type: github_releases
theme: apps-integrations
title: 22 Apps and Integrations changes in rust-v0.166.0
type: change
---

<!-- chronolog:begin region="header" -->
# 22 Apps and Integrations changes in rust-v0.166.0

**Codex CLI** · 2026-10-29 · [[Themes/apps-integrations|Apps and Integrations]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.166.0) · from [[Releases/Codex CLI/codex-cli-2026-10-29-rust-v0-166-0-github-428320524-44f8c24a|0.166.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> #56483 Allow installed plugin metadata to skip display enrichment @bkotsopoulos

> #56530 Record skill and plugin catalog sizes on publication @TAFOYA-OAI

> #56553 Include environment hooks in thread hook listings @andrewgu-oai

> #57174 Add scoped request-body secret substitution to MITM hooks @viyatb-oai

> #57196 Isolate MCP inputs and timeouts for callers sharing a connection @charliemarsh-oai

> #57198 Report the local command working directory in PreToolUse hooks @eternal-openai

> #57210 Add opt-in protocol discovery for local stdio MCP servers @charliemarsh-oai

> #57211 Share eligible local stdio MCP connections across chats @charliemarsh-oai

> #57228 Give remote control pairing a 35-second deadline @etraut-openai

> #57239 Make the MCP HTTP probe timeout test deterministic @jif-oai

> #57249 Allow disabling plugin discovery prefetch at app-server startup @zamoshchin-openai

> #57257 Avoid unnecessary connector directory work for tool suggestions @charliemarsh-oai

> #57258 Reduce remote plugin catalog cache probing overhead @charliemarsh-oai

> #57280 Preserve full MCP results in rollout traces @cassirer-openai

> #57290 Add a plugin process host with bounded IPC and lifecycle management @joesavona

> #57294 Extract plugin manager errors and box realtime handoff routing @TAFOYA-OAI

> #57317 Add opt-in concise hints for explicitly selected plugins @adaley-openai

> #57508 Add a bounded V8 runtime for UI plugin processes @joesavona

> #57572 Support Apps tool catalogs without shared snapshots @bkotsopoulos

> #57742 Avoid recompiling Bazel integration tests for runtime fixture changes @jif-oai

> #57743 Move Guardian MCP elicitation helpers into the reviewer crate @jif-oai

> #57819 Load up to eight plugins concurrently @bc-openai

Source: https://github.com/openai/codex/releases/tag/rust-v0.166.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-10-29-57503-fix-macos-standalone-release-pruning-etraut-openai|♯57503 Fix macOS standalone release pruning @etraut-openai]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-10-29-3-image-generation-changes-in-rust-v0-166-0|3 Image Generation changes in rust-v0.166.0]] · Image Generation
- [[Changes/Codex CLI/2026-10-29-10-developer-workflow-changes-in-rust-v0-166-0|10 Developer Workflow changes in rust-v0.166.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-10-29-57342-separate-tui-session-resume-preparation-from-activation-bc-openai|♯57342 Separate TUI session resume preparation from activation @bc-openai]] · Projects and Workspaces
- [[Changes/Codex CLI/2026-10-29-12-interface-experience-changes-in-rust-v0-166-0|12 Interface Experience changes in rust-v0.166.0]] · Interface Experience
- [[Changes/Codex CLI/2026-10-29-3-editor-experience-changes-in-rust-v0-166-0|3 Editor Experience changes in rust-v0.166.0]] · Editor Experience
- [[Changes/Codex CLI/2026-10-29-10-model-support-changes-in-rust-v0-166-0|10 Model Support changes in rust-v0.166.0]] · Model Support
- [[Changes/Codex CLI/2026-10-29-57542-add-model-gated-literature-search-to-standalone-web-search-rhan-oai|♯57542 Add model-gated literature search to standalone web search @rhan-oai]] · Search and Browsing
- [[Changes/Codex CLI/2026-10-29-10-safety-and-privacy-changes-in-rust-v0-166-0|10 Safety and Privacy changes in rust-v0.166.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-10-29-57226-allow-nfs-database-migration-with-shared-file-permissions-dkovalenko-oai|♯57226 Allow NFS database migration with shared file permissions @dkovalenko-oai]] · Collaboration
- [[Changes/Codex CLI/2026-10-29-8-account-and-access-changes-in-rust-v0-166-0|8 Account and Access changes in rust-v0.166.0]] · Account and Access
- [[Changes/Codex CLI/2026-10-29-2-memory-and-personalization-changes-in-rust-v0-166-0|2 Memory and Personalization changes in rust-v0.166.0]] · Memory and Personalization
- [[Changes/Codex CLI/2026-10-29-7-agent-mode-changes-in-rust-v0-166-0|7 Agent Mode changes in rust-v0.166.0]] · Agent Mode
- [[Changes/Codex CLI/2026-10-29-13-context-window-changes-in-rust-v0-166-0|13 Context Window changes in rust-v0.166.0]] · Context Window
- [[Changes/Codex CLI/2026-10-29-173-other-changes-in-rust-v0-166-0|173 other changes in rust-v0.166.0]] · Other changes
- [[Changes/Codex CLI/2026-10-29-56495-add-paginated-channel-subscription-queries-to-the-local-message-board-feli|♯56495 Add paginated channel subscription queries to the local message board @felixxia-oai]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Apps and Integrations

- Earlier: 2026-10-28 · Superwhisper · [[Changes/Superwhisper/2026-10-28-muffle-now-works-alongside-finetune-and-soundsource-and-steps-aside-for-backgrou|Muffle now works alongside FineTune and SoundSource, and steps aside for Background Music]]
- Later: 2026-10-29 · Google Antigravity · [[Changes/Google Antigravity/2026-10-29-2-apps-and-integrations-changes-in-hub-v2-28-2-partner-plugins|2 Apps and Integrations changes in HUB v2.28.2 — Partner plugins…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-12-14 · Descript · [[Changes/Descript/2018-12-14-if-you-have-a-recording-with-each-speaker-with-a-different-microphone-or-saved-a|If you have a recording with each speaker with a different microphone, or saved…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-10-29-53761e&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-10-29-22-apps-and-integrations-changes-in-rust-v0-166-0.md%0ACard%20ID%3A%20codex-cli-2026-10-29-53761e%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.166.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->