/** Shared URL, date, label, and WCAG contrast helpers for ChronoLog v2. */

const RAW_BASE = import.meta.env.BASE_URL ?? "/chronolog";
export const BASE_PATH = RAW_BASE.endsWith("/") ? RAW_BASE.slice(0, -1) : RAW_BASE;
export const SITE_ORIGIN = "https://wang-shuo.github.io";

export function href(path: string): string {
  const clean = path.startsWith("/") ? path : `/${path}`;
  if (clean === "/") return `${BASE_PATH}/`;
  return `${BASE_PATH}${clean}`;
}

export function absUrl(path: string): string {
  return `${SITE_ORIGIN}${href(path)}`;
}

export const FORM_LABELS: Record<string, string> = {
  cli: "CLI Agent",
  ide: "IDE / 编辑器",
  desktop: "桌面 App",
  cloud: "云端 Agent",
  orchestrator: "编排层",
  assistant: "通用助手",
};

export const FORM_ORDER = ["cli", "ide", "desktop", "cloud", "orchestrator", "assistant"] as const;

export const GROUP_LABELS: Record<string, string> = {
  coding: "编程 Agent",
  orchestrator: "Agent 编排层",
  assistant: "通用助手",
};

export const LEVEL_LABELS: Record<string, string> = {
  major: "重大",
  notable: "值得关注",
  routine: "常规",
};

export const KIND_LABELS: Record<string, string> = {
  launch: "首次推出",
  expansion: "能力扩展",
  deprecation: "弃用/移除",
  pricing: "价格与套餐",
  policy: "安全与政策",
  fix: "重要修复",
};

export function ym(isoDate: string): string {
  return isoDate.slice(0, 7);
}

export function formatRange(start: string, end: string): string {
  if (start.slice(0, 4) === end.slice(0, 4)) {
    return `${start} — ${end.slice(5)}`;
  }
  return `${start} — ${end}`;
}

export function dateFraction(isoDate: string, startIso: string, endIso: string): number {
  const t = Date.parse(isoDate);
  const s = Date.parse(startIso);
  const e = Date.parse(endIso);
  if (Number.isNaN(t) || Number.isNaN(s) || Number.isNaN(e) || e <= s) return 0;
  return Math.max(0, Math.min(1, (t - s) / (e - s)));
}

function relativeLuminance(hex: string): number {
  const clean = hex.replace("#", "");
  if (clean.length !== 6) return 0.2;
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const toLin = (c: number) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * toLin(r) + 0.7152 * toLin(g) + 0.0722 * toLin(b);
}

/** Pick #ffffff or #17171b for >= 4.5:1 WCAG AA contrast on a product line color. */
export function contrastInk(bgHex: string): string {
  const bgL = relativeLuminance(bgHex);
  const whiteRatio = (1.0 + 0.05) / (bgL + 0.05);
  const darkL = relativeLuminance("#17171b");
  const darkRatio = (bgL + 0.05) / (darkL + 0.05);
  return whiteRatio >= 4.5 || whiteRatio >= darkRatio ? "#ffffff" : "#17171b";
}

function darkenHex(hex: string, factor: number): string {
  const clean = hex.replace("#", "");
  if (clean.length !== 6) return hex;
  const r = Math.max(0, Math.round(parseInt(clean.slice(0, 2), 16) * factor));
  const g = Math.max(0, Math.round(parseInt(clean.slice(2, 4), 16) * factor));
  const b = Math.max(0, Math.round(parseInt(clean.slice(4, 6), 16) * factor));
  return `#${r.toString(16).padStart(2, "0")}${g.toString(16).padStart(2, "0")}${b.toString(16).padStart(2, "0")}`;
}

/**
 * Guarantee >= 4.5:1 WCAG AA contrast for matrix `.c-first` badges.
 * If neither pure white nor #17171b hits 4.5:1 on a mid-tone product color,
 * gently darken the badge fill until white text reaches >= 4.6:1.
 */
export function badgeColors(bgHex: string): { bg: string; fg: string } {
  const darkL = relativeLuminance("#17171b");
  const bgL = relativeLuminance(bgHex);
  const whiteRatio = 1.05 / (bgL + 0.05);
  if (whiteRatio >= 4.5) return { bg: bgHex, fg: "#ffffff" };
  const darkRatio = (bgL + 0.05) / (darkL + 0.05);
  if (darkRatio >= 4.5) return { bg: bgHex, fg: "#17171b" };

  let bg = bgHex;
  for (let i = 0; i < 10; i++) {
    bg = darkenHex(bg, 0.94);
    if (1.05 / (relativeLuminance(bg) + 0.05) >= 4.6) break;
  }
  return { bg, fg: "#ffffff" };
}

export function shortQuote(quote: string, maxLen = 220): string {
  const cleaned = quote.replace(/\r\n/g, "\n").replace(/\s+/g, " ").trim();
  if (cleaned.length <= maxLen) return cleaned;
  return `${cleaned.slice(0, maxLen).trimEnd()}…`;
}

/** Escape HTML and render inline backtick code spans cleanly for editorial paragraphs. */
export function renderInlineCode(text: string): string {
  const escaped = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
  return escaped.replace(/`([^`]+)`/g, "<code>$1</code>");
}

export function escapeXml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}
