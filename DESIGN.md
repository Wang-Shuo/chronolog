---
name: ChronoLog
description: AI 编程工具与助手的能力变化 — Academic journal typography paired with restrained product line-color indexing.
colors:
  ultramarine-ink: "#2a3d9a"
  ultramarine-wash: "#e7e9f4"
  paper-ground: "#fafaf7"
  paper-surface: "#f3f2ec"
  ink-primary: "#17171b"
  ink-secondary: "#4f4f57"
  ink-muted: "#62626a"
  hairline-rule: "#d9d8d1"
  cell-muted: "#b8b7af"
typography:
  display:
    fontFamily: "Songti SC, Noto Serif SC, Source Han Serif SC, STSong, serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0.01em"
  headline:
    fontFamily: "Songti SC, Noto Serif SC, Source Han Serif SC, STSong, serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: "0em"
  title:
    fontFamily: "PingFang SC, Hiragino Sans GB, Noto Sans SC, system-ui, -apple-system, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0em"
  editorial:
    fontFamily: "Kaiti SC, STKaiti, LXGW WenKai, KaiTi, serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.9
    letterSpacing: "0em"
  body:
    fontFamily: "PingFang SC, Hiragino Sans GB, Noto Sans SC, system-ui, -apple-system, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.8
    letterSpacing: "0em"
  sidenote:
    fontFamily: "Iowan Old Style, Charter, Georgia, serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: "0em"
  label:
    fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: "0.02em"
    fontFeature: "tnum"
rounded:
  xs: "2px"
  sm: "4px"
  pill: "3px"
spacing:
  xs: "6px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "34px"
  gutter: "44px"
components:
  filter-button:
    backgroundColor: "{colors.paper-ground}"
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.sm}"
    padding: "5px 12px"
  filter-button-active:
    backgroundColor: "{colors.ink-primary}"
    textColor: "{colors.paper-ground}"
    rounded: "{rounded.sm}"
    padding: "5px 12px"
  matrix-badge-first:
    backgroundColor: "{colors.ink-primary}"
    textColor: "{colors.paper-ground}"
    rounded: "{rounded.xs}"
    padding: "2px 6px"
  editorial-box:
    backgroundColor: "{colors.paper-ground}"
    textColor: "{colors.ink-primary}"
    typography: "{typography.editorial}"
    padding: "16px 0 18px"
  code-inline:
    backgroundColor: "{colors.paper-surface}"
    textColor: "{colors.ink-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "1px 5px"
---

# Design System: ChronoLog

## Overview

**Creative North Star: "The Editorial Chronicle"**

ChronoLog is an archival research journal tracking how AI coding tools and general assistants evolve week by week. Its visual language draws from Chinese academic monographs and classic editorial broadsheets: warm rag-paper ground, crisp ink typography, three-line scholarly tables, paired right-hand verbatim sidenotes, and strict typographic separation between verifiable facts and signed editorial commentary.

The reading surface stays intentionally monochrome and calm so dense technical evidence—22 products, 60 capabilities, and 3,900+ official releases—reads with poise rather than dashboard noise. Chromatic product line colors appear only as functional indexing markers inside diffusion charts, matrix column headers, earliest-announcement badges, and tiny product indicators. We explicitly reject dark-mode SaaS glow, card-grid dashboards, marketing hero banners, and decorative animations.

**Key Characteristics:**
- Warm off-white paper canvas with ink-driven hierarchy and zero decorative drop shadows.
- Strict typographic boundary between fact (Heiti body + Latin serif verbatim sidenotes) and signed editorial commentary (Kaiti serif framed by double rules).
- Single ultramarine accent reserved exclusively for hyperlinks, citation superscripts, focus rings, and selection highlights.
- Product line colors confined to data visualization and identity markers, automatically paired with WCAG AA contrast ink.
- Zero-client-JS reading pages with tabular numerals across all dates and matrix cells.

## Colors

The palette pairs warm archival paper neutrals with a single deep ultramarine editorial accent, keeping all body and metadata text above WCAG AA (4.5:1) contrast on the light ground.

### Primary
- **Ultramarine Ink** (`ultramarine-ink`): Used for hyperlinks, superscript citation numbers, major-release indicators, active focus outlines, and link hover cues. Chosen for its high contrast (9.3:1 on paper ground) and classic print-ink restraint.
- **Ultramarine Wash** (`ultramarine-wash`): Subtle selection highlight and anchor `:target` row background when a reader jumps from a weekly issue or matrix cell to a specific change on a release page.

### Neutral
- **Paper Ground** (`paper-ground`): Primary page background across all routes; warm off-white chosen to reduce glare during sustained reading.
- **Paper Surface** (`paper-surface`): Soft tonal fill for inline code spans, matrix group divider rows, hover states on table rows, and subtle metadata surfaces.
- **Ink Primary** (`ink-primary`): Headings, body copy, masthead wordmark, double-rule dividers, and active filter button fills.
- **Ink Secondary** (`ink-secondary`): Navigation links, sidenote quotes, editorial signatures, and secondary explanatory prose.
- **Ink Muted** (`ink-muted`): Dates, running headers, source attributions, figure captions, and disclaimer text; calibrated at 5.83:1 contrast on paper ground so muted metadata stays comfortably readable.
- **Hairline Rule** (`hairline-rule`): Horizontal separators between fact items, table body rows, and sidebar sections.
- **Cell Muted** (`cell-muted`): Subtle em-dash indicators for applicable capabilities not yet announced by a product.

### Named Rules
**The Monochrome Body Rule.** Prose, navigation, and structural chrome remain strictly ink-on-paper plus ultramarine links. Never tint page backgrounds, section headers, or editorial commentary boxes with product colors.

**The Line-Color Containment Rule.** The 22 unique product line colors defined in `data/products.yaml` appear only in four places: the 14px × 5px product bar beside product names, matrix column header bars, earliest-announcement matrix badges, and SVG diffusion chart lines/nodes.

**The Guaranteed Badge Contrast Rule.** Every earliest-announcement matrix badge computes foreground ink dynamically (`badgeColors`) and darkens mid-tone fills slightly when required so text contrast stays ≥ 4.5:1 across all 22 product colors.

## Typography

**Display & Section Font:** Songti SC (with Noto Serif SC, Source Han Serif SC, STSong, serif fallback)
**Body & UI Font:** PingFang SC (with Hiragino Sans GB, Noto Sans SC, system-ui, sans-serif fallback)
**Editorial Commentary Font:** Kaiti SC (with STKaiti, LXGW WenKai, KaiTi, serif fallback)
**Wordmark & Sidenote Font:** Iowan Old Style (with Charter, Georgia, serif fallback)
**Label & Code Font:** System monospace (`ui-monospace`, SFMono-Regular, Menlo)

**Character:** Scholarly Songti headings anchor page authority, clean sans-serif body text keeps mixed Chinese/English technical terms crisp, Latin serif sidenotes evoke footnote marginalia, and Kaiti visually quarantines personal commentary from factual records.

### Hierarchy
- **Display** (700, 36px / 2.25rem, 1.3 line-height): Weekly issue headlines and primary page titles; balanced wrapping (`text-wrap: balance`) within a 620px measure.
- **Headline** (700, 22px / 1.375rem, 1.4 line-height): Major section headings ("本周要点", "核心层能力") in Songti.
- **Title** (600, 18px / 1.125rem, 1.5 line-height): Fact item titles in sans-serif paired with ultramarine superscript citation numbers.
- **Editorial** (400, 18px / 1.125rem, 1.9 line-height): Signed editor's commentary exclusively in Kaiti, paired with a 21px bold Kaiti subhead and right-aligned signature.
- **Body** (400, 17px / 1.0625rem, 1.8 line-height): Reading column copy constrained to 620px max width (~34–38 Chinese characters per line) for effortless scanning.
- **Sidenote** (400, 14px / 0.875rem, 1.55 line-height): Verbatim official release excerpts in Latin serif with smart quotes and 12.5px sans-serif source links below.
- **Label** (400, 13px / 0.8125rem, 1.4 line-height): Running headers, dates, matrix months, and metadata; always rendered with `font-variant-numeric: tabular-nums`.

### Named Rules
**The Kaiti Quarantine Rule.** Kaiti is reserved exclusively for signed editorial commentary bearing the disclaimer "个人观点，不属于事实记录". Never use Kaiti for factual summaries, quotes, or UI chrome.

**The Tabular Date Rule.** Every date, month cell (`YYYY-MM`), issue number, and version metadata row uses tabular numerals (`font-variant-numeric: tabular-nums`) so vertical columns align cleanly without jitter.

## Layout

Pages sit within a centered `1180px` container (`padding: 0 32px`). Issue and detail pages use a classic three-column editorial grid: a `170px` sticky left rail for in-page contents and back issues, a `620px` main reading column, and a `270px` right sidenote column separated by `44px` column gutters. Full-width analytical views (`/capabilities`, `/products`, `/about`) collapse to a single `minmax(0, 1fr)` wide track so tables and directories breathe across the full container.

Vertical rhythm follows restrained editorial cadence: `26px` top opening offset, `34px` between major sections, and `13px–14px` vertical padding per paired fact row. On the homepage at `1440×900`, the weekly issue stays within `≤ 3` screens (`~2,686px`) by capping homepage Fig 1 at 6 rows, Table 1 preview at 5×8, and sidenote previews at 115 characters (linking to full quotes on release pages).

Responsive breakpoints adapt without horizontal page overflow:
- **Wide desktop (`> 1120px`)**: Full three-column rail + reading column + right sidenote layout; full matrix scrolls horizontally inside its own `.table-wrap` container with a sticky first capability column.
- **Tablet & narrow desktop (`≤ 1120px`)**: Left rail stacks cleanly above content or hides sticky positioning; paired fact items keep a single reading column with sidenotes tucked beneath each item bordered by a left hairline rule.
- **Mobile (`≤ 640px`)**: Container horizontal padding tightens to `18px`, masthead wraps navigation onto its own row, display heading scales down cleanly, and tables/charts stay contained within scrollable horizontal wrappers with zero document-level `scrollWidth > innerWidth`.

## Elevation & Depth

ChronoLog is strictly flat by default. Rather than lifting panels with drop shadows, hierarchy is conveyed through ink weight, rule thickness (`2px` strong top rules vs `1px` hairline dividers), generous whitespace, and subtle warm-paper tonal washes (`paper-surface` and `ultramarine-wash`).

### Named Rules
**The No-Shadow Rule.** Never add `box-shadow` elevation to cards, containers, editorial boxes, or navigation bars. Structural separation comes from hairline rules (`1px solid`), double top-and-bottom rules (`2px` / `1px`), and surface tint shifts.

## Shapes

The form language is sharp and typographic, echoing printed journals and engineering specifications. Structural containers (masthead, editorial box, tables, fact rows) use square `0px` corners bounded solely by top and bottom horizontal rules rather than enclosed boxes. Interactive controls and inline pills use minimal micro-radii: `2px` (`xs`) on matrix first-appearance badges and focus outlines, `3px` (`pill`) on inline code spans and product line bars (`14px × 5px`), and `4px` (`sm`) on form filter buttons and anchor-highlighted rows. SVG diffusion charts use `3.5px` round-capped strokes with `4.5px`-radius hollow white-filled circles (`paper-ground` fill, `2.2px` product-color stroke) to mark exact announcement dates, and dashed lines (`1.5 7`) to indicate pre-coverage records.

## Components

### Masthead & Primary Navigation
Clean editorial header anchored by a double-ruled running head.
- **Wordmark:** `26px` semibold Latin serif (`Iowan Old Style`) paired inline with a `14px` muted Chinese subtitle.
- **Navigation:** Four top-level links (`周报`, `能力`, `产品`, `方法论`) at `15px` sans-serif spaced `24px` apart; active route marked with `ink-primary`, semibold weight, and a `2px` underline offset `5px`.
- **Running Head:** `2px` top ink rule + `1px` bottom ink rule displaying issue number/date range on the left and publication/archive status on the right in `13px` tabular numerals.

### Filter Buttons (Matrix Form Filter)
Restrained outline toggles used above the full 60×22 capability matrix.
- **Shape:** Subtle rounded rectangle (`4px`).
- **Default:** `paper-ground` fill, `ink-secondary` text, `1px solid hairline-rule` border, `5px 12px` padding, `13px` sans-serif.
- **Hover / Focus:** Border darkens to `ink-primary` with `2px` solid `ultramarine-ink` focus-visible ring offset `2px`.
- **Active:** `ink-primary` fill with `paper-ground` text and matching `ink-primary` border.

### Fact Item & Verbatim Sidenote Pair
The core factual unit on weekly, capability, product, and release pages.
- **Structure:** Two-column grid (`minmax(0, 620px) 270px`, `44px` gap) separated by `1px solid hairline-rule` top dividers (`13px 0 14px` padding).
- **Left Column:** `18px` semibold title linked to internal release anchor + ultramarine superscript index; single-line `13px` metadata strip with `14px × 5px` product line-color bar, tabular date, capability links, level, and kind; optional one-sentence factual note.
- **Right Column (Sidenote):** `14px` Latin serif verbatim excerpt wrapped in smart quotes, followed by `12.5px` external official link (with 11px diagonal arrow icon) and internal "归档锚点" link.
- **Anchor State (`:target`):** Highlighted with `ultramarine-wash` background and `4px` radius when jumped to via `#<change_id>`.

### Signed Kaiti Editorial Box
Visually distinct commentary block honoring the fact-vs-opinion separation commitment.
- **Framing:** `620px` max width, `2px` solid `ink-primary` top border, `1px` solid `ink-primary` bottom border, transparent `paper-ground` background, `16px 0 18px` padding (no side borders, no card fill).
- **Header:** `15px` bold tracked sans-serif "编者按" on the left paired with `12.5px` muted disclaimer ("个人观点，不属于事实记录") on the right.
- **Body & Signature:** `21px` bold Kaiti heading, `18px/1.9` Kaiti paragraphs (with inline code spans supported), and right-aligned `14px` Kaiti signature.

### Three-Line Capability Matrix
Academic three-line table comparing 60 capabilities across 22 products.
- **Rules:** `2px` solid `ink-primary` top rule, `1px` solid `ink-primary` header divider, subtle `hairline-rule` row separators, and `2px` solid `ink-primary` bottom rule; zero vertical cell borders.
- **Column Headers:** Product name topped by a `3px`-tall color bar in each product's unique line color.
- **Four Cell States:**
  1. Earliest confirmed month in row: solid product-color badge (`2px` radius, `2px 6px` padding, auto-adjusted WCAG AA ink).
  2. Subsequent confirmed month: plain `13px` tabular `YYYY-MM` link in `ink-primary` (hover `ultramarine-ink`).
  3. Pre-coverage: subtle muted "覆盖前" link in `ink-muted`.
  4. Applicable unannounced / Not applicable: `cell-muted` em-dash ("—") vs blank cell.
- **Full Matrix Behavior:** Core 30 capabilities expanded by default with sticky first column inside `.table-wrap`; extended 30 capabilities tucked inside a native zero-JS `<details>` drawer.

### SVG Diffusion Chart ("图 N")
Inline server-rendered vector timeline showing when products first announced a capability.
- **Anatomy:** Bold Songti figure number ("图 1") + capability title and "查看全部 N 个产品 →" link above; `934px` viewBox SVG with faint vertical month gridlines (`#e6e5df`), product names on the left (`152px` column), `3.5px` product-colored horizontal lines starting from a hollow circle node at the first announcement date, tabular `YYYY-MM-DD` labels positioned to the left of each node (or cleanly above if near the left axis), and dashed lines for pre-coverage entries.
- **Footer:** `13px` muted source attribution and date-methodology disclaimer.

## Do's and Don'ts

### Do:
- **Do** keep every factual claim paired with a verbatim quote, official release link, and internal release anchor (`#<change_id>`).
- **Do** render every date, month badge, and count with `font-variant-numeric: tabular-nums`.
- **Do** frame personal commentary strictly inside the double-ruled Kaiti editorial box with the disclaimer and author signature.
- **Do** confine product line colors to the four indexed slots (product bar, matrix header bar, earliest-month badge, diffusion chart line) and verify `≥ 4.5:1` contrast via `badgeColors`.
- **Do** wrap wide tables and SVG charts inside horizontally scrollable `.table-wrap` / `.chart-wrap` containers so document-level horizontal overflow stays strictly zero at `390px` and `1440px`.

### Don't:
- **Don't** add drop shadows, dark-mode surfaces, glassmorphism, or decorative hero cards to ChronoLog v2.0.
- **Don't** use Kaiti outside signed editorial commentary or mix editorial opinions into factual item notes.
- **Don't** render raw `candidate` first-appearance records or unverified dates in charts or matrices—only audited `confirmed` and `pre_coverage` records may appear.
- **Don't** use product colors as section accents, page backgrounds, or link colors.
- **Don't** let the homepage exceed 3 desktop screens (`~2,700px` at `1440×900`) by expanding full-length tables or uncapped charts directly on `/`.
