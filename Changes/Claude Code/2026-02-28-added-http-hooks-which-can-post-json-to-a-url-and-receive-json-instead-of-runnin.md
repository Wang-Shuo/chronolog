---
card_id: claude-code-2026-02-28-b47b10
date: '2026-02-28'
description: 'Claude Code · 2026-02-28 · Agent Mode: Added HTTP hooks, which can POST
  JSON to a URL and receive JSON instead of running a shell command'
diffusion:
  first_in_tracked: '[[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents,
    new docs]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 968
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: agent-mode
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: 8317b14f430bb24196544ba377f8e3b1f9f87f4840586fbe843e459e54ff6df4
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-02-28-b47b10
  comparison: ''
  date: '2026-02-28'
  description: 'Claude Code — v2.1.63: Added HTTP hooks, which can POST JSON to a
    URL and receive JSON instead of running a shell command'
  evidence:
  - quote: Added HTTP hooks, which can POST JSON to a URL and receive JSON instead
      of running a shell command
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.63
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: claude-code
  product_name: Claude Code
  slug: added-http-hooks-which-can-post-json-to-a-url-and-receive-json-instead-of-runnin
  source_release: claude-code-2026-02-28-v2-1-63-github-291579549-8767ab9c
  source_type: github_releases
  theme: agent-mode
  title: Added HTTP hooks, which can POST JSON to a URL and receive JSON instead of
    running…
  type: change
related_changes:
- '[[Changes/Cursor/2026-02-26-autofix-runs-cloud-agents-on-their-own-machines-to-test-changes-and-propose-fixe|Autofix
  runs cloud agents on their own machines to test changes and propose fixes…]]'
- '[[Changes/Gemini CLI/2026-02-27-feat-browser-implement-experimental-browser-agent-by-gsquared94-in-https-github|feat(browser):
  implement experimental browser agent]]'
- '[[Changes/GitHub Copilot CLI/2026-02-27-cli-spinner-stops-and-final-agent-response-is-visible-after-agent-finishes-work|CLI
  spinner stops and final agent response is visible after agent finishes work]]'
source_release: '[[Releases/Claude Code/claude-code-2026-02-28-v2-1-63-github-291579549-8767ab9c|claude-code-2026-02-28-v2-1-63-github-291579549-8767ab9c]]'
source_type: github_releases
theme: agent-mode
title: Added HTTP hooks, which can POST JSON to a URL and receive JSON instead of
  running…
type: change
---

<!-- chronolog:begin region="header" -->
# Added HTTP hooks, which can POST JSON to a URL and receive JSON instead of running…

**Claude Code** · 2026-02-28 · [[Themes/agent-mode|Agent Mode]] · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.63) · from [[Releases/Claude Code/claude-code-2026-02-28-v2-1-63-github-291579549-8767ab9c|v2.1.63]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Added HTTP hooks, which can POST JSON to a URL and receive JSON instead of running a shell command
>
> Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.63
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-02-28-fixed-listener-leak-in-interactive-permission-handler-during-auto-approvals|Fixed listener leak in interactive permission handler during auto-approvals]] · Safety and Privacy
- [[Changes/Claude Code/2026-02-28-added-manual-url-paste-fallback-during-mcp-oauth-authentication-if-the-automatic|Added manual URL paste fallback during MCP OAuth authentication]] · Account and Access
- [[Changes/Claude Code/2026-02-28-project-configs-auto-memory-now-shared-across-git-worktrees-of-the-same-reposito|Project configs & auto memory now shared across git worktrees of the same repository]] · Memory and Personalization
- [[Changes/Claude Code/2026-02-28-improved-model-command-to-show-the-currently-active-model-in-the-slash-command-m|Improved /model command to show the currently active model in the slash command menu]] · Developer Workflow
- [[Changes/Claude Code/2026-02-28-added-always-copy-full-response-option-to-the-copy-picker-when-selected-future-c|Added "Always copy full response" option to the /copy picker]] · Interface Experience
- [[Changes/Claude Code/2026-02-28-added-enable-claudeai-mcp-servers-false-env-var-to-opt-out-from-making-claude-ai|Added ENABLE_CLAUDEAI_MCP_SERVERS=false env var to opt out from making claude.ai…]] · Apps and Integrations
- [[Changes/Claude Code/2026-02-28-improved-memory-usage-in-long-sessions-with-subagents-by-stripping-heavy-progres|Improved memory usage in long sessions with subagents by stripping heavy progress…]] · Reliability and Performance
- [[Changes/Claude Code/2026-02-28-added-simplify-and-batch-bundled-slash-commands|Added /simplify and /batch bundled slash commands]] · Developer Workflow
- [[Changes/Claude Code/2026-02-28-vscode-added-session-rename-and-remove-actions-to-the-sessions-list|VSCode: Added session rename and remove actions to the sessions list]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Agent Mode

- Earlier: 2026-02-27 · GitHub Copilot CLI · [[Changes/GitHub Copilot CLI/2026-02-27-cli-spinner-stops-and-final-agent-response-is-visible-after-agent-finishes-work|CLI spinner stops and final agent response is visible after agent finishes work]]
- Later: 2026-03-02 · Codex CLI · [[Changes/Codex CLI/2026-03-02-you-can-now-fork-a-thread-into-sub-agents-making-it-easier-to-branch-work-withou|Fork a thread into sub-agents, making it easier to branch work without leaving…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2023-07-06 · Cursor · [[Changes/Cursor/2023-07-06-welcome-to-the-first-nightly-release-it-comes-with-agents-which-we-aren-t-releas|Agents, new docs]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-02-28-b47b10&body=Card%3A%20Changes%2FClaude%20Code%2F2026-02-28-added-http-hooks-which-can-post-json-to-a-url-and-receive-json-instead-of-runnin.md%0ACard%20ID%3A%20claude-code-2026-02-28-b47b10%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.63%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->