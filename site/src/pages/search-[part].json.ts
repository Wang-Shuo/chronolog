import type { APIRoute, GetStaticPaths } from "astro";
import { loadSiteData } from "../lib/data";
import { FORM_LABELS } from "../lib/format";

export interface Catalog {
  products: { id: string; name: string; meta: string; aliases: string[] }[];
  capabilities: { id: string; name: string; zh: string; aliases: string[] }[];
  issues: { id: string; title: string; date: string; number: number }[];
  parts: number;
}

// Keep the large archive out of the initial HTML and the quick-access catalog.
// A release and its changes stay in the same file, sharing product, date and version.
export type SearchRelease = [
  id: string,
  product: string,
  date: string,
  version: string,
  title: string,
  changes: [id: string, title: string, capabilities: string[]][],
];

export const getStaticPaths = (() => {
  const data = loadSiteData();
  const releases = [...data.releases].sort((a, b) => b.date.localeCompare(a.date));
  const chunks: SearchRelease[][] = [];
  let size = 0;
  for (const r of releases) {
    const changes = data.changesByRelease.get(r.id) ?? [];
    if (!chunks.length || size + changes.length + 1 > 3600) {
      chunks.push([]);
      size = 0;
    }
    chunks[chunks.length - 1].push([
      r.id,
      r.product,
      r.date,
      r.version,
      r.title === r.version ? "" : r.title,
      changes.map((c) => [c.id, c.title, c.capabilities]),
    ]);
    size += changes.length + 1;
  }

  const catalog: Catalog = {
    products: data.products.map((p) => ({
      id: p.id,
      name: p.name,
      meta: FORM_LABELS[p.form],
      aliases: [p.vendor, ...(p.aliases ?? [])],
    })),
    capabilities: data.capabilities.map((c) => ({
      id: c.id,
      name: c.name,
      zh: c.name_zh,
      aliases: c.aliases ?? [],
    })),
    issues: data.weeklyIssues.map((issue) => ({
      id: issue.week,
      title: issue.headline,
      date: issue.published,
      number: issue.issue_number,
    })),
    parts: chunks.length,
  };

  return [
    { params: { part: "catalog" }, props: { body: catalog } },
    ...chunks.map((body, i) => ({ params: { part: String(i) }, props: { body } })),
  ];
}) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props }) => Response.json(props.body);
