---
card_id: cursor-2026-05-07-f1c72b
date: '2026-05-07'
description: 'Cursor · 2026-05-07 · Model Support: Added support for general model
  names for subagent configuration (i.e., set model: opus to have subagents always
  use the…'
diffusion:
  first_in_tracked: '[[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We
    made more improvements to the ChatGPT model!]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1214
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: model-support
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: significant
kind: change
machine_hash: 5e50eb3114324421c050184d1db780a567782e9f91d21b43352c4cfe56d28086
product: cursor
product_name: Cursor
record:
  ai_generated: true
  card_id: cursor-2026-05-07-f1c72b
  comparison: ''
  confidence: low
  date: '2026-05-07'
  description: 'Cursor — PR Review, Build Plan in Parallel, and Split PRs: Added support
    for general model names for subagent configuration (i.e., set model: opus to have
    subagents always use the newest Opus model).'
  evidence:
  - quote: 'Added support for general model names for subagent configuration (i.e.,
      set model: opus to have subagents always use the newest Opus model).'
    source_release: https://cursor.com/changelog/05-07-26
  extractor_version: fallback-v5
  impact: significant
  kind: change
  product: cursor
  product_name: Cursor
  slug: added-support-for-general-model-names-for-subagent-configuration-i-e-set-model-o
  source_release: cursor-2026-05-07-3-3-https-cursor-com-changelog-05-07-26-9d8a16d3
  source_type: cursor_changelog
  theme: model-support
  theme_matches:
  - matched_terms:
    - subagent
    - subagents
    score: 100
    theme: agent-mode
  - matched_terms:
    - model
    - opus
    score: 100
    theme: model-support
  theme_resolution: manual-semantic-rule-v2
  title: Added support for general model names for subagent configuration (i.e., set
    model
  type: change
related_changes:
- '[[Changes/Superwhisper/2026-05-05-add-support-for-azure-foundry-custom-model-endpoints|Add
  support for Azure Foundry custom model endpoints]]'
- '[[Changes/Claude Code/2026-05-06-2-model-support-changes-in-v2-1-129|2 Model Support
  changes in v2.1.129]]'
- '[[Changes/Codex CLI/2026-05-07-4-model-support-changes-in-rust-v0-129-0|4 Model
  Support changes in rust-v0.129.0]]'
source_release: '[[Releases/Cursor/cursor-2026-05-07-3-3-https-cursor-com-changelog-05-07-26-9d8a16d3|cursor-2026-05-07-3-3-https-cursor-com-changelog-05-07-26-9d8a16d3]]'
source_type: cursor_changelog
theme: model-support
title: Added support for general model names for subagent configuration (i.e., set
  model
type: change
---

<!-- chronolog:begin region="header" -->
# Added support for general model names for subagent configuration (i.e., set model

**Cursor** · 2026-05-07 · [[Themes/model-support|Model Support]] · [Official source](https://cursor.com/changelog/05-07-26) · from [[Releases/Cursor/cursor-2026-05-07-3-3-https-cursor-com-changelog-05-07-26-9d8a16d3|PR Review, Build Plan in Parallel, and Split PRs]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Added support for general model names for subagent configuration (i.e., set model: opus to have subagents always use the newest Opus model).
>
> Source: https://cursor.com/changelog/05-07-26
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Cursor/2026-05-07-pin-skills-as-quick-actions|Pin skills as quick actions]] · Reliability and Performance
- [[Changes/Cursor/2026-05-07-improved-prompt-input-undo-grouping-so-undo-redo-feels-more-natural-during-edits|Improved prompt input undo grouping, so undo/redo feels more natural during edits]] · Editor Experience
- [[Changes/Cursor/2026-05-07-made-mcp-connection-behavior-more-predictable-and-added-explicit-stale-token-cle|Made MCP connection behavior more predictable, and added explicit stale token…]] · Apps and Integrations
- [[Changes/Cursor/2026-05-07-added-the-ability-to-control-explore-subagent-behavior-from-settings-choose-a-sp|Added the ability to control Explore subagent behavior from settings]] · Agent Mode
- [[Changes/Cursor/2026-05-07-pr-review|PR review]] · Developer Workflow
- [[Changes/Cursor/2026-05-07-multitask-is-now-available-in-the-editor-for-running-async-subagents-to-parallel|/multitask is now available in the editor for running async subagents to parallelize…]] · Editor Experience
- [[Changes/Cursor/2026-05-07-build-in-parallel-from-plans|Build in parallel from plans]] · Reliability and Performance
- [[Changes/Cursor/2026-05-07-this-release-introduces-a-new-pr-review-experience-faster-execution-on-plans-thr|Cursor introduces a new PR review experience, faster execution on plans through…]] · Developer Workflow
- [[Changes/Cursor/2026-05-07-improved-long-chat-handling-and-reduced-jumpiness-and-other-surprising-behaviors|Improved long-chat handling and reduced jumpiness and other surprising behaviors]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Model Support

- Earlier: 2026-05-07 · Codex CLI · [[Changes/Codex CLI/2026-05-07-4-model-support-changes-in-rust-v0-129-0|4 Model Support changes in rust-v0.129.0]]
- Later: 2026-05-07 · OpenCode · [[Changes/OpenCode/2026-05-07-extensions-acp-clients-now-restore-the-last-model-mode-and-effort-when-loading-s|Extensions ACP clients now restore the last model, mode, and effort when loading…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-01-09 · ChatGPT · [[Changes/ChatGPT/2023-01-09-we-made-more-improvements-to-the-chatgpt-model-it-should-be-generally-better-acr|We made more improvements to the ChatGPT model!]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20cursor-2026-05-07-f1c72b&body=Card%3A%20Changes%2FCursor%2F2026-05-07-added-support-for-general-model-names-for-subagent-configuration-i-e-set-model-o.md%0ACard%20ID%3A%20cursor-2026-05-07-f1c72b%0ASource%3A%20https%3A%2F%2Fcursor.com%2Fchangelog%2F05-07-26%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->