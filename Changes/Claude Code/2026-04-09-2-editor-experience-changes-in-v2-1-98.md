---
card_id: claude-code-2026-04-09-4cb6c4
date: '2026-04-09'
description: 'Claude Code · 2026-04-09 · Editor Experience: 2 changes in v2.1.98 —
  Added `CLAUDE_CODE_PERFORCE_MODE` env var: when set, Edit/Write/NotebookEdit fail
  on…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-11-11-tab-to-play-pause|TAB to play/pause]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2706
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: editor-experience
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: e3478957a674b5066f0c19601a237323807b5eee13770f8666974bae3866b08e
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-04-09-4cb6c4
  comparison: ''
  date: '2026-04-09'
  description: 'Claude Code — v2.1.98: 2 Editor Experience changes'
  evidence:
  - quote: 'Added `CLAUDE_CODE_PERFORCE_MODE` env var: when set, Edit/Write/NotebookEdit
      fail on read-only files with a `p4 edit` hint instead of silently overwriting
      them'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.98
  - quote: Improved Accept Edits mode to auto-approve filesystem commands prefixed
      with safe env vars or process wrappers
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.98
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-editor-experience-changes-in-v2-1-98
  source_release: claude-code-2026-04-09-v2-1-98-github-307232194-a0774436
  source_type: github_releases
  theme: editor-experience
  title: 2 Editor Experience changes in v2.1.98
  type: change
related_changes:
- '[[Changes/Claude Code/2026-04-08-4-editor-experience-changes-in-v2-1-97|4 Editor
  Experience changes in v2.1.97]]'
- '[[Changes/Gemini CLI/2026-04-08-feat-cli-support-tab-to-queue-for-messages-while-generating-by-gundermanc-in-htt|feat(cli):
  support ''tab to queue'' for messages while generating]]'
- '[[Changes/OpenCode/2026-04-08-core-aligned-github-copilot-anthropic-reasoning-levels-and-removed-incorrect-qwe|Core
  Aligned GitHub Copilot Anthropic reasoning levels and removed incorrect Qwen variants]]'
source_release: '[[Releases/Claude Code/claude-code-2026-04-09-v2-1-98-github-307232194-a0774436|claude-code-2026-04-09-v2-1-98-github-307232194-a0774436]]'
source_type: github_releases
theme: editor-experience
title: 2 Editor Experience changes in v2.1.98
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Editor Experience changes in v2.1.98

**Claude Code** · 2026-04-09 · [[Themes/editor-experience|Editor Experience]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.98) · from [[Releases/Claude Code/claude-code-2026-04-09-v2-1-98-github-307232194-a0774436|v2.1.98]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> Added `CLAUDE_CODE_PERFORCE_MODE` env var: when set, Edit/Write/NotebookEdit fail on read-only files with a `p4 edit` hint instead of silently overwriting them

> Improved Accept Edits mode to auto-approve filesystem commands prefixed with safe env vars or process wrappers

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.98
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-04-09-7-safety-and-privacy-changes-in-v2-1-98|7 Safety and Privacy changes in v2.1.98]] · Safety and Privacy
- [[Changes/Claude Code/2026-04-09-fixed-a-memory-leak-where-remote-control-permission-handler-entries-were-retaine|Fixed a memory leak where Remote Control permission handler entries were retained…]] · Reliability and Performance
- [[Changes/Claude Code/2026-04-09-6-developer-workflow-changes-in-v2-1-98|6 Developer Workflow changes in v2.1.98]] · Developer Workflow
- [[Changes/Claude Code/2026-04-09-added-interactive-google-vertex-ai-setup-wizard-accessible-from-the-login-screen|Added interactive Google Vertex AI setup wizard accessible from the login screen…]] · Account and Access
- [[Changes/Claude Code/2026-04-09-3-agent-mode-changes-in-v2-1-98|3 Agent Mode changes in v2.1.98]] · Agent Mode
- [[Changes/Claude Code/2026-04-09-2-apps-and-integrations-changes-in-v2-1-98|2 Apps and Integrations changes in v2.1.98]] · Apps and Integrations
- [[Changes/Claude Code/2026-04-09-added-exclude-dynamic-system-prompt-sections-flag-to-print-mode-for-improved-cro|Added --exclude-dynamic-system-prompt-sections flag to print mode for improved…]] · Context Window
- [[Changes/Claude Code/2026-04-09-3-other-changes-in-v2-1-98|3 other changes in v2.1.98]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Editor Experience

- Earlier: 2026-04-08 · OpenCode · [[Changes/OpenCode/2026-04-08-core-aligned-github-copilot-anthropic-reasoning-levels-and-removed-incorrect-qwe|Core Aligned GitHub Copilot Anthropic reasoning levels and removed incorrect Qwen variants]]
- Later: 2026-04-10 · Codex CLI · [[Changes/Codex CLI/2026-04-10-16202-fix-paste-driven-bottom-pane-completion-teardown-etraut-openai|♯16202 Fix paste-driven bottom pane completion teardown @etraut-openai]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-11-11 · Descript · [[Changes/Descript/2018-11-11-tab-to-play-pause|TAB to play/pause]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-04-09-4cb6c4&body=Card%3A%20Changes%2FClaude%20Code%2F2026-04-09-2-editor-experience-changes-in-v2-1-98.md%0ACard%20ID%3A%20claude-code-2026-04-09-4cb6c4%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.98%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->