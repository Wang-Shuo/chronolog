import type { Change, Product, SiteData } from "./data";
export type FeedEntry = {
  id: string;
  product: string;
  date: string;
  version: string;
  url: string;
  changes: Pick<Change, "id" | "kind" | "title">[];
};
export type FeedIndex = {
  id: string;
  product: string;
  date: string;
  kinds: Change["kind"][];
  part: number;
}[];
export type FeedProduct = Pick<Product, "id" | "name" | "group">;
export const PAGE_SIZE = 10;
export const kinds: Record<Change["kind"], string> = {
  launch: "新功能",
  expansion: "功能增强",
  fix: "问题修复",
  deprecation: "弃用移除",
  policy: "安全策略",
  pricing: "价格调整",
};
export function displayVersion(raw: string) {
  const match = raw.match(/^(?:rust-|hub\/)?v?(\d+\.\d+(?:[.\w-]+)?)$/i);
  return match ? "v" + match[1] : "";
}

// Prioritize important changes and preserve the publisher's order within a level.
// Reserve the first three lines for different kinds when possible.
function summarize(changes: Change[]) {
  const rank = { major: 0, notable: 1, routine: 2 };
  const sorted = [...changes].sort(
    (a, b) => rank[a.level] - rank[b.level] || a.quote_span[0] - b.quote_span[0],
  );
  const picks: Change[] = [];
  for (const item of sorted) {
    if (picks.length === 3) break;
    if (item.level === "routine" && picks.length) break;
    if (item.level === "major" || !picks.some((c) => c.kind === item.kind)) picks.push(item);
  }
  return [...picks, ...sorted.filter((c) => !picks.includes(c))].map(({ id, kind, title }) => ({
    id,
    kind,
    title,
  }));
}

export function buildFeed(data: SiteData) {
  const feed: FeedEntry[] = [];
  const counts: Record<string, number> = {};
  const order = new Map(data.products.map((p, i) => [p.id, i]));
  for (const { id, product, date, url, version } of data.releases) {
    const changes = data.changesByRelease.get(id) ?? [];
    if (!changes.length) continue;
    counts[date] = (counts[date] ?? 0) + 1;
    feed.push({ id, product, date, url, version: displayVersion(version), changes: summarize(changes) });
  }
  feed.sort(
    (a, b) =>
      b.date.localeCompare(a.date) ||
      order.get(a.product)! - order.get(b.product)! ||
      b.version.localeCompare(a.version, "en", { numeric: true }),
  );
  return { feed, counts };
}
