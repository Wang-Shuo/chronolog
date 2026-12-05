---
card_id: claude-code-2026-08-21-45f235
date: '2026-08-21'
description: 'Claude Code · 2026-08-21 · Developer Workflow: 2 changes in v2.1.239
  — `keybindingFlavor: "readline"` now also matches Bash for word keys: Alt+F and…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter
    Colors]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2901
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: developer-workflow
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: digest
machine_hash: 01da803373deb43d2ff75d89de82bd1bc037613acec0be37b4a729ee1cbca0f8
product: claude-code
product_name: Claude Code
record:
  card_id: claude-code-2026-08-21-45f235
  comparison: ''
  date: '2026-08-21'
  description: 'Claude Code — v2.1.239: 2 Developer Workflow changes'
  evidence:
  - quote: '`keybindingFlavor: "readline"` now also matches Bash for word keys: Alt+F
      and Ctrl/Option+→ stop at the end of the word, Alt+D deletes to it (Ctrl+Y pastes
      it back), and punctuation separates words'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
  - quote: 'Claude Code on the web: requests from Bash and other tools to non-API
      anthropic.com hosts (e.g. www, docs) now go through the session''s network proxy,
      so your environment''s allowed domains apply'
    source_release: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
  extractor_version: fallback-v5
  impact: incremental
  kind: digest
  product: claude-code
  product_name: Claude Code
  slug: 2-developer-workflow-changes-in-v2-1-239
  source_release: claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918
  source_type: github_releases
  theme: developer-workflow
  title: 2 Developer Workflow changes in v2.1.239
  type: change
related_changes:
- '[[Changes/Raycast/2026-08-19-quick-ai-send-message-ai-setting-is-now-respected-by-quick-ai-as-well-which-allo|Quick
  AI : “Send Message” AI setting is now respected by Quick AI as well…]]'
- '[[Changes/Claude Code/2026-08-20-2-developer-workflow-changes-in-v2-1-238|2 Developer
  Workflow changes in v2.1.238]]'
- '[[Changes/Codex CLI/2026-08-20-18-developer-workflow-changes-in-rust-v0-149-0|18
  Developer Workflow changes in rust-v0.149.0]]'
source_release: '[[Releases/Claude Code/claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918|claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918]]'
source_type: github_releases
theme: developer-workflow
title: 2 Developer Workflow changes in v2.1.239
type: change
---

<!-- chronolog:begin region="header" -->
# 2 Developer Workflow changes in v2.1.239

**Claude Code** · 2026-08-21 · [[Themes/developer-workflow|Developer Workflow]] · Digest · [Official source](https://github.com/anthropics/claude-code/releases/tag/v2.1.239) · from [[Releases/Claude Code/claude-code-2026-08-21-v2-1-239-github-374556322-5f6b8918|v2.1.239]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
## Changes in this digest

> `keybindingFlavor: "readline"` now also matches Bash for word keys: Alt+F and Ctrl/Option+→ stop at the end of the word, Alt+D deletes to it (Ctrl+Y pastes it back), and punctuation separates words

> Claude Code on the web: requests from Bash and other tools to non-API anthropic.com hosts (e.g. www, docs) now go through the session's network proxy, so your environment's allowed domains apply

Source: https://github.com/anthropics/claude-code/releases/tag/v2.1.239
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Claude Code/2026-08-21-3-interface-experience-changes-in-v2-1-239|3 Interface Experience changes in v2.1.239]] · Interface Experience
- [[Changes/Claude Code/2026-08-21-2-agent-mode-changes-in-v2-1-239|2 Agent Mode changes in v2.1.239]] · Agent Mode
- [[Changes/Claude Code/2026-08-21-persistent-retry-mode-claude-code-retry-watchdog-now-fails-immediately-on-organi|Persistent retry mode (CLAUDE_CODE_RETRY_WATCHDOG) now fails immediately…]] · Pricing Model
- [[Changes/Claude Code/2026-08-21-2-apps-and-integrations-changes-in-v2-1-239|2 Apps and Integrations changes in v2.1.239]] · Apps and Integrations
- [[Changes/Claude Code/2026-08-21-claude-in-chrome-clear-now-closes-the-session-s-chrome-tab-group-and-empty-group|Claude in Chrome]] · Editor Experience
- [[Changes/Claude Code/2026-08-21-improved-the-reminder-shown-after-compaction-so-a-skill-s-original-arguments-are|Improved the reminder shown after compaction so a skill's original arguments are not…]] · Context Window
- [[Changes/Claude Code/2026-08-21-remote-sessions-images-uploaded-from-mobile-now-include-their-saved-file-path-so|Remote sessions: images uploaded from mobile now include their saved file path…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-08-21-fixed-fullscreen-mode-answering-a-permission-prompt-or-pressing-a-button-when-yo|Fixed fullscreen mode answering a permission prompt or pressing a button when you…]] · Safety and Privacy
- [[Changes/Claude Code/2026-08-21-windows-cross-session-messaging-is-now-available-so-claude-code-sessions-across|Windows: cross-session messaging is now available, so Claude Code sessions across…]] · Mobile and Desktop
- [[Changes/Claude Code/2026-08-21-alpine-musl-builds-native-image-paste-clipboard-and-audio-capture-add-ons-now-lo|Alpine/musl builds: native image paste, clipboard, and audio-capture add-ons now…]] · Voice and Audio
- [[Changes/Claude Code/2026-08-21-added-claude-api-upgrade-to-migrate-python-projects-from-anthropic-0-x-to-1-x-an|Added /claude-api upgrade to migrate Python projects from anthropic 0.x to 1.x…]] · Other changes
- [[Changes/Claude Code/2026-08-21-5-other-changes-in-v2-1-239|5 other changes in v2.1.239]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Developer Workflow

- Earlier: 2026-08-20 · Codex CLI · [[Changes/Codex CLI/2026-08-20-18-developer-workflow-changes-in-rust-v0-149-0|18 Developer Workflow changes in rust-v0.149.0]]
- Later: 2026-08-21 · Ollama · [[Changes/Ollama/2026-08-21-deepseek-harness-launcher-now-falls-back-to-npx-when-the-global-npm-install-fail|DeepSeek Harness launcher now falls back to npx when the global npm install fails…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2018-09-11 · Descript · [[Changes/Descript/2018-09-11-highlight-text-in-many-colors-press-command-shift-h-to-quick-highlight-descript|Highlighter Colors]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20claude-code-2026-08-21-45f235&body=Card%3A%20Changes%2FClaude%20Code%2F2026-08-21-2-developer-workflow-changes-in-v2-1-239.md%0ACard%20ID%3A%20claude-code-2026-08-21-45f235%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fanthropics%2Fclaude-code%2Freleases%2Ftag%2Fv2.1.239%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->