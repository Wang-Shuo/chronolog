---
card_id: codex-cli-2026-01-27-9af12a
date: '2026-01-27'
description: 'Codex CLI · 2026-01-27 · Account and Access: 2 changes in 0.92.0 — MCP
  servers can now define OAuth scopes in `config.toml`, reducing the need to pass…'
diffusion:
  first_in_tracked: "[[Changes/Notion/2020-07-28-sign-into-notion-with-your-apple-id-the-perfect-combination-of-speedy-and-secure|Sign
    into Notion with your Apple ID \U0001F5DD️ The perfect combination of speedy and
    secure]]"
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2009
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: account-access
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 8e58bbdce1011aa99c311b5d1d6ffd7d4a6c518605d53b72881ddd539c9032ea
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-01-27-9af12a
  comparison: ''
  date: '2026-01-27'
  description: 'Codex CLI — 0.92.0: 2 Account and Access changes'
  evidence:
  - quote: MCP servers can now define OAuth scopes in `config.toml`, reducing the
      need to pass `--scopes` on each login. (#9647)
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.92.0
  - quote: '#9647 Add MCP server `scopes` config and use it as fallback for OAuth
      login @blevy-oai'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.92.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 2-account-and-access-changes-in-rust-v0-92-0
  source_release: codex-cli-2026-01-27-rust-v0-92-0-github-280265755-5634ff7c
  source_type: github_releases
  theme: account-access
  title: 2 Account and Access changes in rust-v0.92.0
  type: change
related_changes:
- '[[Changes/Cursor/2026-01-22-browser-can-now-request-local-network-permissions-fixing-authentication-flows-wi|Browser
  can now request local network permissions, fixing authentication flows…]]'
- '[[Changes/GitHub Copilot CLI/2026-01-22-mcp-servers-can-now-authenticate-using-oauth-2-0-with-automatic-token-management|MCP
  servers can now authenticate using OAuth 2.0 with automatic token management…]]'
- '[[Changes/OpenCode/2026-01-25-desktop-auto-open-oauth-links-for-codex-and-copilot|Desktop
  Auto-open OAuth links for Codex and Copilot]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-01-27-rust-v0-92-0-github-280265755-5634ff7c|codex-cli-2026-01-27-rust-v0-92-0-github-280265755-5634ff7c]]'
source_type: github_releases
theme: account-access
title: 2 Account and Access changes in rust-v0.92.0
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Account and Access changes in rust-v0.92.0

**Codex CLI** · 2026-01-27 · [[Themes/account-access|Account and Access]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.92.0) · from [[Releases/Codex CLI/codex-cli-2026-01-27-rust-v0-92-0-github-280265755-5634ff7c|0.92.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> MCP servers can now define OAuth scopes in `config.toml`, reducing the need to pass `--scopes` on each login. (#9647)

> #9647 Add MCP server `scopes` config and use it as fallback for OAuth login @blevy-oai

Source: https://github.com/openai/codex/releases/tag/rust-v0.92.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-01-27-5-search-and-browsing-changes-in-rust-v0-92-0|5 Search and Browsing changes in rust-v0.92.0]] · Search and Browsing
- [[Changes/Codex CLI/2026-01-27-9818-feat-rebase-multi-agent-tui-on-config-snapshot-jif-oai|♯9818 feat: rebase multi-agent tui on config_snapshot @jif-oai]] · Agent Mode
- [[Changes/Codex CLI/2026-01-27-refreshed-protocol-mcp-docs-to-reflect-thread-unarchive-and-the-updated-request|Refreshed protocol/MCP docs to reflect thread/unarchive and the updated…]] · Apps and Integrations
- [[Changes/Codex CLI/2026-01-27-3-interface-experience-changes-in-rust-v0-92-0|3 Interface Experience changes in rust-v0.92.0]] · Interface Experience
- [[Changes/Codex CLI/2026-01-27-2-developer-workflow-changes-in-rust-v0-92-0|2 Developer Workflow changes in rust-v0.92.0]] · Developer Workflow
- [[Changes/Codex CLI/2026-01-27-2-safety-and-privacy-changes-in-rust-v0-92-0|2 Safety and Privacy changes in rust-v0.92.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-01-27-2-collaboration-changes-in-rust-v0-92-0|2 Collaboration changes in rust-v0.92.0]] · Collaboration
- [[Changes/Codex CLI/2026-01-27-9718-feat-tui-personality-dylan-hurd-oai|♯9718 feat(tui) /personality @dylan-hurd-oai]] · Memory and Personalization
- [[Changes/Codex CLI/2026-01-27-2-model-support-changes-in-rust-v0-92-0|2 Model Support changes in rust-v0.92.0]] · Model Support
- [[Changes/Codex CLI/2026-01-27-48-other-changes-in-rust-v0-92-0|48 other changes in rust-v0.92.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Account and Access

- Earlier: 2026-01-25 · OpenCode · [[Changes/OpenCode/2026-01-25-desktop-auto-open-oauth-links-for-codex-and-copilot|Desktop Auto-open OAuth links for Codex and Copilot]]
- Later: 2026-01-27 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-01-27-error-messages-consistently-reference-login-and-logout-commands|Error messages consistently reference /login and /logout commands]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Notion · [[Changes/Notion/2020-07-28-sign-into-notion-with-your-apple-id-the-perfect-combination-of-speedy-and-secure|Sign into Notion with your Apple ID 🗝️ The perfect combination of speedy and secure]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-01-27-9af12a&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-01-27-2-account-and-access-changes-in-rust-v0-92-0.md%0ACard%20ID%3A%20codex-cli-2026-01-27-9af12a%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.92.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->