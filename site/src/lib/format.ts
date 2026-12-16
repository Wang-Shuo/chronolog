/** Shared URLs, date formatting, and text helpers. */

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
