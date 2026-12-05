---
card_id: claude-code-2026-02-24-30f423
date: '2026-02-24'
description: 'Claude Code · 2026-02-24 · Developer Workflow: BashTool now skips login
  shell (`-l` flag) by default when a shell snapshot is available, improving command…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter
    Colors]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2723
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: developer-workflow
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: d07e01b9b75d3cac8fb9d36f8fea23e8de029ed41cd24c5f102eb8f60336ad9e
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-02-24-30f423
  comparison: ''
  date: '2026-02-24'
  description: 'Claude Code — v2.1.51: BashTool now skips login shell (`-l` flag)
    by default when a shell snapshot is available, improving command execution performance.
    Previously this required setting `CLAUDE_BASH_NO_LOGIN=true`.'
  evidence:
  - quote: BashTool now skips login shell (`-l` flag) by default when a shell snapshot
      is available, improving command execution performance. Previously this required
      setting `CLAUDE_BASH_NO_LOGIN=true`.
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.51
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: bashtool-now-skips-login-shell-l-flag-by-default-when-a-shell-snapshot-is-availa
  source_release: claude-code-2026-02-24-v2-1-51-github-289665343-b4bbdd9c
  source_type: github_releases
  theme: developer-workflow
  theme_matches:
  - matched_terms:
    - login
    score: 50
    theme: account-access
  - matched_terms:
    - performance
    score: 50
    theme: reliability-performance
  theme_resolution: manual-backfill-review-v1
  title: BashTool now skips login shell (`-l` flag) by default when a shell snapshot…
  type: change
related_changes:
- '[[Changes/GitHub Copilot CLI/2026-02-20-increase-lsp-request-timeout-from-30s-to-90s-to-reduce-timeout-failures|Increase
  LSP request timeout from 30s to 90s to reduce timeout failures]]'
- '[[Changes/OpenCode/2026-02-20-terminal-use-structuredclone-instead-of-remeda-s-clone-for-better-performance-an|Terminal
  Use structuredClone instead of remeda''s clone for better performance…]]'
- '[[Changes/Open WebUI/2026-02-23-12-developer-workflow-changes-in-v0-8-4|12 Developer
  Workflow changes in v0.8.4]]'
source_release: '[[Releases/Claude Code/claude-code-2026-02-24-v2-1-51-github-289665343-b4bbdd9c|claude-code-2026-02-24-v2-1-51-github-289665343-b4bbdd9c]]'
source_type: github_releases
theme: developer-workflow
title: BashTool now skips login shell (-l flag) by default when a shell snapshot…
type: change
---

<!-- chronolog:begin region="header" -->
# BashTool now skips login shell (`-l` flag) by default when a shell snapshot…

**Claude Code** · 2026-02-24 · [[Themes/developer-workflow|Developer Workflow]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.51) · from [[Releases/Claude Code/claude-code-2026-02-24-v2-1-51-github-289665343-b4bbdd9c|v2.1.51]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> BashTool now skips login shell (`-l` flag) by default when a shell snapshot is available, improving command execution performance. Previously this required setting `CLAUDE_BASH_NO_LOGIN=true`.
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.51
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-02-24-3-safety-and-privacy-changes-in-v2-1-51|3 Safety and Privacy changes in v2.1.51]] · Safety and Privacy
- [[Changes/Claude Code/2026-02-24-4-apps-and-integrations-changes-in-v2-1-51|4 Apps and Integrations changes in v2.1.51]] · Apps and Integrations
- [[Changes/Claude Code/2026-02-24-tool-results-larger-than-50k-characters-are-now-persisted-to-disk-previously-100|Tool results larger than 50K characters are now persisted to disk (previously 100K)]] · Context Window
- [[Changes/Claude Code/2026-02-24-the-model-picker-now-shows-human-readable-labels-e-g-sonnet-4-5-instead-of-raw-m|The /model picker now shows human-readable labels (e.g., "Sonnet 4.5") instead…]] · Model Support
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Developer Workflow

- Earlier: 2026-02-23 · Open WebUI · [[Changes/Open WebUI/2026-02-23-12-developer-workflow-changes-in-v0-8-4|12 Developer Workflow changes in v0.8.4]]
- Later: 2026-02-24 · Cline · [[Changes/Cline/2026-02-24-add-q-command-to-quit-cli|Add /q command to quit CLI]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-09-11 · Descript · [[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter Colors]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-02-24-30f423&body=Card%3A%20Changes%2FClaude%20Code%2F2026-02-24-bashtool-now-skips-login-shell-l-flag-by-default-when-a-shell-snapshot-is-availa.md%0ACard%20ID%3A%20claude-code-2026-02-24-30f423%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.51%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->