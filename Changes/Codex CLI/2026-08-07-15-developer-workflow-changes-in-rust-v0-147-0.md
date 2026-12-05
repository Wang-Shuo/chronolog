---
card_id: codex-cli-2026-08-07-42bb03
date: '2026-08-07'
description: 'Codex CLI · 2026-08-07 · Developer Workflow: 15 changes in 0.147.0 —
  #35649 Preserve TUI input when terminal focus returns @copyberry'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter
    Colors]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2887
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: developer-workflow
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 41e9f194d3a919c298cb51d104c1f3dc0f289d816e9e02269e712f0f1b91b3d0
product: codex-cli
product_name: Codex CLI
record:
  card_id: codex-cli-2026-08-07-42bb03
  comparison: ''
  date: '2026-08-07'
  description: 'Codex CLI — 0.147.0: 15 Developer Workflow changes'
  evidence:
  - quote: '#35649 Preserve TUI input when terminal focus returns @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#35850 Preserve foreign paths in background terminal listings @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#35960 Preserve hyperlink cell widths during terminal diffing @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36223 Preserve executor paths in read command actions @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36311 Include skills in debug prompt input output @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36411 Use Git repositories as pre-tool hook test markers @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36482 Avoid querying terminal size on every TUI redraw @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36757 Wait for patch events before reading shell snapshots @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36793 Terminate timed-out Git process trees @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36800 Avoid reinjecting permissions after command approvals @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36811 Honor per-environment login shell policy @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36893 Redact secrets from app-server command execution items @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36924 Reject implicitly discovered bare Git repositories @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#36963 Link Codex attribution in pull request bodies @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  - quote: '#37151 Coalesce concurrent Git status scans @copyberry'
    source_release: https://github.com/openai/codex/releases/tag/rust-v0.147.0
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: codex-cli
  product_name: Codex CLI
  slug: 15-developer-workflow-changes-in-rust-v0-147-0
  source_release: codex-cli-2026-08-07-rust-v0-147-0-github-366471016-f6cfdee2
  source_type: github_releases
  theme: developer-workflow
  title: 15 Developer Workflow changes in rust-v0.147.0
  type: change
related_changes:
- '[[Changes/Claude Code/2026-08-06-2-developer-workflow-changes-in-v2-1-223|2 Developer
  Workflow changes in v2.1.223]]'
- '[[Changes/Claude Code/2026-08-07-added-a-cancel-and-confirm-step-when-removing-an-unavailable-paste-changes-a-com|Added
  a cancel-and-confirm step when removing an unavailable paste changes…]]'
- '[[Changes/Claude Code/2026-08-07-changed-the-bash-tool-description-to-always-note-that-command-output-is-displaye|Changed
  the Bash tool description to always note that command output is displayed…]]'
source_release: '[[Releases/Codex CLI/codex-cli-2026-08-07-rust-v0-147-0-github-366471016-f6cfdee2|codex-cli-2026-08-07-rust-v0-147-0-github-366471016-f6cfdee2]]'
source_type: github_releases
theme: developer-workflow
title: 15 Developer Workflow changes in rust-v0.147.0
type: change
---

<!-- chronolog:begin region="header" -->
# 15 Developer Workflow changes in rust-v0.147.0

**Codex CLI** · 2026-08-07 · [[Themes/developer-workflow|Developer Workflow]] · Digest · [Official source](https://github.com/openai/codex/releases/tag/rust-v0.147.0) · from [[Releases/Codex CLI/codex-cli-2026-08-07-rust-v0-147-0-github-366471016-f6cfdee2|0.147.0]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> #35649 Preserve TUI input when terminal focus returns @copyberry

> #35850 Preserve foreign paths in background terminal listings @copyberry

> #35960 Preserve hyperlink cell widths during terminal diffing @copyberry

> #36223 Preserve executor paths in read command actions @copyberry

> #36311 Include skills in debug prompt input output @copyberry

> #36411 Use Git repositories as pre-tool hook test markers @copyberry

> #36482 Avoid querying terminal size on every TUI redraw @copyberry

> #36757 Wait for patch events before reading shell snapshots @copyberry

> #36793 Terminate timed-out Git process trees @copyberry

> #36800 Avoid reinjecting permissions after command approvals @copyberry

> #36811 Honor per-environment login shell policy @copyberry

> #36893 Redact secrets from app-server command execution items @copyberry

> #36924 Reject implicitly discovered bare Git repositories @copyberry

> #36963 Link Codex attribution in pull request bodies @copyberry

> #37151 Coalesce concurrent Git status scans @copyberry

Source: https://github.com/openai/codex/releases/tag/rust-v0.147.0
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Codex CLI/2026-08-07-10-collaboration-changes-in-rust-v0-147-0|10 Collaboration changes in rust-v0.147.0]] · Collaboration
- [[Changes/Codex CLI/2026-08-07-8-account-and-access-changes-in-rust-v0-147-0|8 Account and Access changes in rust-v0.147.0]] · Account and Access
- [[Changes/Codex CLI/2026-08-07-36140-wait-for-memory-consolidation-shutdown-before-finishing-jobs-copyberry|♯36140 Wait for memory consolidation shutdown before finishing jobs @copyberry]] · Memory and Personalization
- [[Changes/Codex CLI/2026-08-07-65-apps-and-integrations-changes-in-rust-v0-147-0|65 Apps and Integrations changes in rust-v0.147.0]] · Apps and Integrations
- [[Changes/Codex CLI/2026-08-07-36043-document-the-responses-api-proxy-reqwest-exception-copyberry|♯36043 Document the Responses API proxy reqwest exception @copyberry]] · Files and Data
- [[Changes/Codex CLI/2026-08-07-36228-support-enterprise-automation-account-plans-copyberry|♯36228 Support Enterprise automation account plans @copyberry]] · Automation and Scheduling
- [[Changes/Codex CLI/2026-08-07-3-search-and-browsing-changes-in-rust-v0-147-0|3 Search and Browsing changes in rust-v0.147.0]] · Search and Browsing
- [[Changes/Codex CLI/2026-08-07-17-agent-mode-changes-in-rust-v0-147-0|17 Agent Mode changes in rust-v0.147.0]] · Agent Mode
- [[Changes/Codex CLI/2026-08-07-13-model-support-changes-in-rust-v0-147-0|13 Model Support changes in rust-v0.147.0]] · Model Support
- [[Changes/Codex CLI/2026-08-07-36807-extract-audio-preparation-into-a-utility-crate-copyberry|♯36807 Extract audio preparation into a utility crate @copyberry]] · Voice and Audio
- [[Changes/Codex CLI/2026-08-07-4-mobile-and-desktop-changes-in-rust-v0-147-0|4 Mobile and Desktop changes in rust-v0.147.0]] · Mobile and Desktop
- [[Changes/Codex CLI/2026-08-07-9-safety-and-privacy-changes-in-rust-v0-147-0|9 Safety and Privacy changes in rust-v0.147.0]] · Safety and Privacy
- [[Changes/Codex CLI/2026-08-07-10-context-window-changes-in-rust-v0-147-0|10 Context Window changes in rust-v0.147.0]] · Context Window
- [[Changes/Codex CLI/2026-08-07-6-interface-experience-changes-in-rust-v0-147-0|6 Interface Experience changes in rust-v0.147.0]] · Interface Experience
- [[Changes/Codex CLI/2026-08-07-196-other-changes-in-rust-v0-147-0|196 other changes in rust-v0.147.0]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Developer Workflow

- Earlier: 2026-08-07 · Claude Code · [[Changes/Claude Code/2026-08-07-changed-the-bash-tool-description-to-always-note-that-command-output-is-displaye|Changed the Bash tool description to always note that command output is displayed…]]
- Later: 2026-08-09 · Cline · [[Changes/Cline/2026-08-09-include-files-that-were-untracked-when-a-snapshot-was-taken-in-checkpoint-diffs|Include files that were untracked when a snapshot was taken in checkpoint diffs…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-09-11 · Descript · [[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter Colors]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20codex-cli-2026-08-07-42bb03&body=Card%3A%20Changes%2FCodex%20CLI%2F2026-08-07-15-developer-workflow-changes-in-rust-v0-147-0.md%0ACard%20ID%3A%20codex-cli-2026-08-07-42bb03%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fopenai%2Fcodex%2Freleases%2Ftag%2Frust-v0.147.0%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->