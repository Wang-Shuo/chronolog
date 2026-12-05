---
card_id: cline-2026-09-24-e1a905
date: '2026-09-24'
description: 'Cline · 2026-09-24 · Context Window: Long replies on local models (llama.cpp,
  Ollama, LM Studio) that hit the output-token limit now compact the conversation…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click
    to select a range]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2563
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: context-window
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: change
machine_hash: 9e8c2857efdeff2980ae063112ea63147dfe9a55525a5997bb3068a3240b7e70
product: cline
product_name: Cline
record:
  card_id: cline-2026-09-24-e1a905
  comparison: ''
  date: '2026-09-24'
  description: 'Cline — v4.1.21: Long replies on local models (llama.cpp, Ollama,
    LM Studio) that hit the output-token limit now compact the conversation and retry
    once instead of ending the task. These servers cap generation at whatever context
    is left, regardless of the output budget you set. If compaction cannot help, the
    existing concise-retry recovery still runs, and the partial answer is kept.'
  evidence:
  - quote: Long replies on local models (llama.cpp, Ollama, LM Studio) that hit the
      output-token limit now compact the conversation and retry once instead of ending
      the task. These servers cap generation at whatever context is left, regardless
      of the output budget you set. If compaction cannot help, the existing concise-retry
      recovery still runs, and the partial answer is kept.
    source_release: https://github.com/cline/cline/releases/tag/v4.1.21
  extractor_version: fallback-v5
  impact: incremental
  kind: change
  product: cline
  product_name: Cline
  slug: long-replies-on-local-models-llama-cpp-ollama-lm-studio-that-hit-the-output-toke
  source_release: cline-2026-09-24-v4-1-21-github-395862160-2e42664e
  source_type: github_releases
  theme: context-window
  theme_matches:
  - matched_terms:
    - context
    score: 50
    theme: context-window
  - matched_terms:
    - models
    score: 50
    theme: model-support
  theme_resolution: manual-semantic-rule-v1
  title: Long replies on local models (llama.cpp, Ollama, LM Studio) that hit…
  type: change
related_changes:
- '[[Changes/Microsoft 365 Copilot/2026-09-23-new-copilot-notebooks-design-in-the-microsoft-365-copilot-app-web-microsoft-365|New
  Copilot Notebooks design in the Microsoft 365 Copilot App…]]'
- '[[Changes/Microsoft 365 Copilot/2026-09-23-delegate-complex-work-with-copilot-cowork-android-windows-ios-mac-web-microsoft|Delegate
  complex work with Copilot Cowork Android, Windows, iOS, Mac…]]'
- '[[Changes/OpenClaw/2026-09-23-25-context-window-changes-in-v2026-9-6|25 Context
  Window changes in v2026.9.6]]'
source_release: '[[Releases/Cline/cline-2026-09-24-v4-1-21-github-395862160-2e42664e|cline-2026-09-24-v4-1-21-github-395862160-2e42664e]]'
source_type: github_releases
theme: context-window
title: Long replies on local models (llama.cpp, Ollama, LM Studio) that hit…
type: change
---

<!-- chronolog:begin region="header" -->
# Long replies on local models (llama.cpp, Ollama, LM Studio) that hit…

**Cline** · 2026-09-24 · [[Themes/context-window|Context Window]] · [Official source](https://github.com/cline/cline/releases/tag/v4.1.21) · from [[Releases/Cline/cline-2026-09-24-v4-1-21-github-395862160-2e42664e|v4.1.21]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Long replies on local models (llama.cpp, Ollama, LM Studio) that hit the output-token limit now compact the conversation and retry once instead of ending the task. These servers cap generation at whatever context is left, regardless of the output budget you set. If compaction cannot help, the existing concise-retry recovery still runs, and the partial answer is kept.
>
> Source: https://github.com/cline/cline/releases/tag/v4.1.21
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Cline/2026-09-24-a-command-that-prints-nothing-no-longer-shows-a-raw-json-blob-like-query-git-add|A command that prints nothing no longer shows a raw JSON blob like…]] · Developer Workflow
- [[Changes/Cline/2026-09-24-3-model-support-changes-in-v4-1-21|3 Model Support changes in v4.1.21]] · Model Support
- [[Changes/Cline/2026-09-24-on-windows-mention-search-results-now-show-the-right-file-names-nested-files-suc|On Windows, @-mention search results now show the right file names]] · Search and Browsing
- [[Changes/Cline/2026-09-24-raised-the-minimum-js-yaml-version-to-4-3-2-to-pick-up-a-security-fix-in-the-par|Raised the minimum js-yaml version to 4.3.2 to pick up a security fix in the parser…]] · Safety and Privacy
- [[Changes/Cline/2026-09-24-reopening-a-task-that-failed-now-shows-the-error-with-the-retry-option-instead-o|Reopening a task that failed now shows the error with the retry option, instead…]] · Other changes
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Context Window

- Earlier: 2026-09-23 · OpenClaw · [[Changes/OpenClaw/2026-09-23-25-context-window-changes-in-v2026-9-6|25 Context Window changes in v2026.9.6]]
- Later: 2026-09-25 · Claude Code · [[Changes/Claude Code/2026-09-25-2-context-window-changes-in-v2-1-283|2 Context Window changes in v2.1.283]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2019-09-18 · Descript · [[Changes/Descript/2019-09-18-double-click-to-select-a-range|Double-click to select a range]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20cline-2026-09-24-e1a905&body=Card%3A%20Changes%2FCline%2F2026-09-24-long-replies-on-local-models-llama-cpp-ollama-lm-studio-that-hit-the-output-toke.md%0ACard%20ID%3A%20cline-2026-09-24-e1a905%0ASource%3A%20https%3A%2F%2Fgithub.com%2Fcline%2Fcline%2Freleases%2Ftag%2Fv4.1.21%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->