---
card_id: claude-code-2026-03-27-dcb91e
date: '2026-03-27'
description: 'Claude Code · 2026-03-27 · Reliability and Performance: Reduced startup
  event-loop stalls when many claude.ai MCP connectors are configured (macOS keychain…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-11-19-opening-projects-is-now-much-faster|Opening
    Projects is now much faster]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2685
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: reliability-performance
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: 655ac8d0df83b357bfaa86580ce0b1cef4f3976434d827c77391341f94555023
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-03-27-dcb91e
  comparison: ''
  date: '2026-03-27'
  description: 'Claude Code — v2.1.86: Reduced startup event-loop stalls when many
    claude.ai MCP connectors are configured (macOS keychain cache extended from 5s
    to 30s)'
  evidence:
  - quote: Reduced startup event-loop stalls when many claude.ai MCP connectors are
      configured (macOS keychain cache extended from 5s to 30s)
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.86
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: reduced-startup-event-loop-stalls-when-many-claude-ai-mcp-connectors-are-configu
  source_release: claude-code-2026-03-27-v2-1-86-github-302569462-d6b30859
  source_type: github_releases
  theme: reliability-performance
  theme_resolution: semantic-boundary-review-v1
  theme_review:
    rationale: Startup event-loop stalls are the behavior being improved.
    reviewed_on: '2026-11-10'
    reviewer: Codex · archived-evidence semantic review
    source_sha256: 86e9ffb875204eb56d18d22e4dd6ab8b18ca0ac710464da5cf6e1dd54bbc9aa5
    theme: reliability-performance
  title: Reduced startup event-loop stalls when many claude.ai MCP connectors are
    configured…
  type: change
related_changes:
- '[[Changes/OpenCode/2026-03-26-core-skip-snapshotting-files-larger-than-2mb-to-improve-performance|Core
  Skip snapshotting files larger than 2MB to improve performance]]'
- '[[Changes/OpenCode/2026-03-26-bypass-local-sse-event-streaming-in-worker-for-improved-performance|Bypass
  local SSE event streaming in worker for improved performance]]'
- '[[Changes/Superwhisper/2026-03-26-4-reliability-and-performance-changes-in-superwhisper-windows-1-3-4|4
  Reliability and Performance changes in Superwhisper Windows 1.3.4]]'
source_release: '[[Releases/Claude Code/claude-code-2026-03-27-v2-1-86-github-302569462-d6b30859|claude-code-2026-03-27-v2-1-86-github-302569462-d6b30859]]'
source_type: github_releases
theme: reliability-performance
title: Reduced startup event-loop stalls when many claude.ai MCP connectors are configured…
type: change
---

<!-- chronolog:begin region="header" -->
# Reduced startup event-loop stalls when many claude.ai MCP connectors are configured…

**Claude Code** · 2026-03-27 · [[Themes/reliability-performance|Reliability and Performance]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.86) · from [[Releases/Claude Code/claude-code-2026-03-27-v2-1-86-github-302569462-d6b30859|v2.1.86]]

Theme classification reviewed: 2026-11-10 · Codex · archived-evidence semantic review. This is not a capability launch-date review.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Reduced startup event-loop stalls when many claude.ai MCP connectors are configured (macOS keychain cache extended from 5s to 30s)
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.86
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-03-27-added-x-claude-code-session-id-header-to-api-requests-so-proxies-can-aggregate-r|Added X-Claude-Code-Session-Id header to API requests so proxies can aggregate…]] · Developer Workflow
- [[Changes/Claude Code/2026-03-27-fixed-official-marketplace-plugin-scripts-failing-with-permission-denied-on-maco|Fixed official marketplace plugin scripts failing…]] · Safety and Privacy
- [[Changes/Claude Code/2026-03-27-added-jj-and-sl-to-vcs-directory-exclusion-lists-so-grep-and-file-autocomplete-d|Added .jj and .sl to VCS directory exclusion lists so Grep and file autocomplete…]] · Editor Experience
- [[Changes/Claude Code/2026-03-27-memory-filenames-in-the-saved-n-memories-notice-now-highlight-on-hover-and-open|Memory filenames in the "Saved N memories" notice now highlight on hover and open on click]] · Memory and Personalization
- [[Changes/Claude Code/2026-03-27-auto-mode-now-shows-unavailable-for-your-plan-when-disabled-by-plan-restrictions|Auto mode now shows "unavailable for your plan" when disabled by plan restrictions…]] · Agent Mode
- [[Changes/Claude Code/2026-03-27-changed-skills-menu-to-sort-alphabetically-for-easier-scanning|Changed /skills menu to sort alphabetically for easier scanning]] · Interface Experience
- [[Changes/Claude Code/2026-03-27-3-context-window-changes-in-v2-1-86|3 Context Window changes in v2.1.86]] · Context Window
- [[Changes/Claude Code/2026-03-27-read-tool-now-uses-compact-line-number-format-and-deduplicates-unchanged-re-read|Read tool now uses compact line-number format and deduplicates unchanged re-reads…]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Reliability and Performance

- Earlier: 2026-03-26 · Superwhisper · [[Changes/Superwhisper/2026-03-26-4-reliability-and-performance-changes-in-superwhisper-windows-1-3-4|4 Reliability and Performance changes in Superwhisper Windows 1.3.4]]
- Later: 2026-03-27 · Devin · [[Changes/Devin/2026-03-27-various-bug-fixes-and-performance-improvements-across-the-platform|Various bug fixes and performance improvements across the platform]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-11-19 · Descript · [[Changes/Descript/2018-11-19-opening-projects-is-now-much-faster|Opening Projects is now much faster]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-03-27-dcb91e&body=Card%3A%20Changes%2FClaude%20Code%2F2026-03-27-reduced-startup-event-loop-stalls-when-many-claude-ai-mcp-connectors-are-configu.md%0ACard%20ID%3A%20claude-code-2026-03-27-dcb91e%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.86%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->