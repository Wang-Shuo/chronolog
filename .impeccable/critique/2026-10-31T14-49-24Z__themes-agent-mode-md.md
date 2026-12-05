---
target: Themes/agent-mode
total_score: 17
max_score: 40
na_heuristics: 
p0_count: 1
p1_count: 3
target_identity: "file:/Users/wangshuo/SideProjects/chronolog/Themes/agent-mode.md"
target_fingerprint: "sha256:cdadd578bd620c10501488b25ca58c31c4746a47baf457e6e31866220887fc02"
target_path: /Users/wangshuo/SideProjects/chronolog/Themes/agent-mode.md
timestamp: 2026-10-31T14-49-24Z
slug: themes-agent-mode-md
---
Method: dual-agent (A: design-review sub-agent · B: detector + browser-evidence sub-agent). B's detect.js overlay was not injected (live-server permission denied); browser evidence came from Playwright in-process request interception, with 0 console errors.

## Design Health Score
| # | Heuristic | Score | Key Issue |
|---|---|---|---|
| 1 | Visibility of System Status | 2 | Year groups have no aria-expanded; desktop TOC clipped (2/4 headings); "Oct 31, 2026" ambiguous |
| 2 | Match System / Real World | 2 | Pipeline terms shown to readers: #moc, "cards per release", Digest, "Scope: tracked-products-only." |
| 3 | User Control and Freedom | 2 | No expand/collapse all, chronological toggle or product filter; 15–30 screens when expanded |
| 4 | Consistency and Standards | 2 | Cyan callouts outside the palette; non-ISO date; 96/275 entries without a kind label |
| 5 | Error Prevention (misreading) | 1 | "·" means both "no curated moment" and "outside coverage"; header averages are product-wide |
| 6 | Recognition Rather Than Recall | 2 | Coverage caveats live only in prose, far from the cells they qualify |
| 7 | Flexibility and Efficiency | 1 | No product/kind filter, permalink or copy-citation; 2 hops to the source |
| 8 | Aesthetic and Minimalist Design | 2 | 278-link Backlinks wall; 2026 group opens to 218 entries |
| 9 | Error Recovery (data errors) | 1 | Misclassified entries cannot be reported from the theme page |
| 10 | Help and Documentation | 2 | Scope stated twice; no legend for ·, Digest, Launch |
| **Total** | | **17/40** | **Poor** |

## Design Specificity Verdict
LLM: right parts (research question, citations, quarter × product Key moments, scope sentence, ISO + middle-dot typography), generic Quartz container (#theme #moc tags, 278 Backlinks, cyan callouts, reverse-chronological year groups). The page never shows "first appearance in this archive per product" or per-product coverage windows; product colors unused.
Detector: agent-mode.html 8 counted + 1 advisory — low-contrast ×5 (callout titles #00b8d4 on cyan, 2.1:1, real, theme pages only), callout link 4.27:1 (advisory), TOC out-of-view 2.2:1 and footer 3.0:1 (stock Quartz opacity, site-wide), cream-palette (false positive, deliberate brand paper). index.html and a card page: 3 each (TOC, footer, cream).
Overlay: none (live-server denied).

## What's Working
1. Research summary: research question, dated releases, official + archived links, one closing scope sentence.
2. Key moments quarter × product table: the right primitive; fix, don't replace.
3. Year-group summary lines expose the verbosity skew before opening.

## Priority Issues
- [P0] Year groups not keyboard-operable; collapsed links stay in tab order (56 of first 80 Tab stops invisible). Fix: native <details><summary> from writer.py. Command: harden.
- [P1] Off-palette cyan callouts fail contrast (titles 2.1:1, links 4.27:1). Fix: restyle per DESIGN.md (Paper Rule rule, Heading Ink summary, ochre chevron, no tint). Command: colorize.
- [P1] Key moments invites forbidden cross-product inference: "·" conflates uncovered and uncurated (Claude Code coverage starts 2025-12-19), skipped quarters hidden, newest-first, dates break on mobile. Fix: distinct "not tracked" state + coverage line, "First in this archive" row, show gaps, nowrap dates. Commands: clarify + layout.
- [P1] Timeline is volume, not signal: 218 entries in 2026, ~91 digests, no product axis, ~24 screens on mobile. Fix: launches/expansions by default, fixes/digests behind "+N", CSS-only product filter, open groups ≤5. Command: distill.
- [P2] Pipeline residue and rail noise: tags, "Oct 31, 2026", product-wide averages in header, duplicate scope callout, 278 Backlinks, clipped TOC. Fix: hide tags/Backlinks on theme pages, ISO date, per-product first/latest/count header, merge scope note. Command: polish.

## Persona Red Flags
Dana (analyst): no "first in archive" answer; summary vs table disagree on turning point; Instant Checkout as ChatGPT key moment; 2 hops to cite; header averages quotable as theme data.
Sam: year groups unopenable; focus falls into hidden links; 2.1:1 titles; ~10 links named "archived"; "·" read as "dot"; dates break at 200%.
Casey: Key moments 32px wider than viewport, Cursor column clipped; 6.6–30 screens, no back-to-top; ends in Backlinks wall.

## Minor Observations
Sparse-theme state undesigned (Artifact Creation: contradictory key-moments copy, same-day date range); duplicate Agent SDK entries; long identifiers wrap in cells; Explorer active item teal at rest vs Teal-Under-the-Pointer Rule; browser-default focus ring only; inline SVGs without aria-hidden.

## Questions to Consider
1. The brand forbids "X followed Y", yet empty cells next to filled ones say it for the reader.
2. Lead with a per-product "first in archive / latest" strip?
3. Does the full 275-entry timeline belong on the theme page?
4. Would drawn coverage windows build more trust than scope prose?
