import type { Catalog, SearchRelease } from "../pages/search-[part].json";
import { href } from "./format";

export type Result = {
  title: string;
  meta: string;
  url: string;
  product?: string;
};

export type Group = { label: string; items: Result[] };

function normalize(value: string) {
  return value
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[\s_`-]/g, "");
}

function termsOf(values: string[]) {
  return values.map(normalize).join("\n");
}

export function catalogResults(data: Catalog, query: string): Group[] {
  const needle = normalize(query);
  const words = splitQuery(query);
  if (query && !words.length) return [];

  function find<T extends { id: string }>(rows: T[], defaults: string[], fields: (row: T) => string[]) {
    if (!query) return rows.filter((row) => defaults.includes(row.id));
    return rows
      .map((row) => {
        const names = fields(row).map(normalize);
        const keyword = names.join("\n");
        if (!words.every((word) => keyword.includes(word))) return { row, score: 0 };
        const score = names.includes(needle) ? 3 : names.some((s) => s.startsWith(needle)) ? 2 : 1;
        return { row, score };
      })
      .filter((match) => match.score > 0)
      .sort((a, b) => b.score - a.score)
      .map(({ row }) => row);
  }

  const products = find(data.products, ["claude-code", "codex-cli", "cursor"], (p) => [
    p.name,
    p.id,
    ...p.aliases,
  ]);
  const capabilities = find(data.capabilities, ["subagents", "worktree-isolation", "mcp"], (c) => [
    c.zh,
    c.name,
    c.id,
    ...c.aliases,
  ]);
  const issues = find(data.issues, [], (issue) => [
    issue.title,
    issue.id,
    issue.date,
    "周报",
    `第${issue.number}期`,
  ]);

  return [
    {
      label: query ? "产品" : "快速访问",
      items: products.map((p) => ({
        title: p.name,
        meta: p.meta,
        product: p.id,
        url: href(`/products/${p.id}`),
      })),
    },
    {
      label: query ? "能力" : "探索能力",
      items: capabilities.map((c) => ({
        title: c.zh,
        meta: c.name === c.zh ? "能力档案" : c.name,
        url: href(`/capabilities/${c.id}`),
      })),
    },
    {
      label: "周报",
      items: issues.map((issue) => ({
        title: issue.title,
        meta: `第 ${issue.number} 期 · ${issue.date}`,
        url: href(`/weekly/${issue.id}`),
      })),
    },
  ];
}

function splitQuery(query: string) {
  return query.trim().split(/\s+/).map(normalize).filter(Boolean);
}

// Normalize once on load. Only construct URLs and display objects for matched records.
export function indexArchive(data: Catalog, rows: SearchRelease[]) {
  const products = new Map(
    data.products.map((p) => [
      p.id,
      {
        name: p.name,
        key: termsOf([p.name, p.id, ...p.aliases]),
      },
    ]),
  );
  const capabilities = new Map(
    data.capabilities.map((c) => [c.id, termsOf([c.name, c.zh, c.id, ...c.aliases])]),
  );
  return rows.map(([id, product, date, version, title, changes]) => {
    const name = products.get(product)?.name ?? product;
    const key = termsOf([version, title, date]);
    const common = products.get(product)?.key ?? product;
    const meta = [name, version && version !== date && version.length < 30 ? version : "", date]
      .filter(Boolean)
      .join(" · ");
    return {
      id,
      product,
      date,
      name,
      key,
      common,
      meta,
      version,
      title,
      changes: changes.map(([anchor, change, ids]) => ({
        anchor,
        title: change.replace(/`/g, ""),
        key: [normalize(change), ...ids.map((cap) => capabilities.get(cap))].join("\n"),
      })),
    };
  });
}

export function archiveResults(rows: ReturnType<typeof indexArchive>, query: string): Group[] {
  const words = splitQuery(query);
  if (!words.length) return [];
  const releases: Result[] = [];
  const updates: Result[] = [];
  for (const r of rows) {
    const rest = words.filter((w) => !r.common.includes(w) && !r.key.includes(w));
    // A product name alone should show its recent changes, not hundreds of raw version numbers.
    if (!rest.length && words.some((w) => r.key.includes(w) && !r.common.includes(w))) {
      releases.push({
        title: r.title || r.version || r.name,
        meta: `${r.name} · ${r.date}`,
        product: r.product,
        url: href(`/releases/${r.id}`),
      });
    }
    for (const c of r.changes) {
      if (!rest.every((w) => c.key.includes(w))) continue;
      updates.push({
        title: c.title,
        meta: r.meta,
        product: r.product,
        url: href(`/releases/${r.id}#${c.anchor}`),
      });
    }
  }
  const versions = { label: "版本发布", items: releases };
  const changes = { label: "更新记录", items: updates };
  return /\d+\.\d+|\d{4}-\d{2}/.test(query) ? [versions, changes] : [changes, versions];
}
