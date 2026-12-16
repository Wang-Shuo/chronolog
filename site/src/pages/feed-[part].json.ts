import type { APIRoute, GetStaticPaths } from "astro";
import { buildFeed, type FeedIndex, type FeedEntry } from "../lib/feed";
import { loadSiteData } from "../lib/data";

export const getStaticPaths = (() => {
  const { feed } = buildFeed(loadSiteData());
  const index: FeedIndex = [];
  const parts: FeedEntry[][] = [];
  let bytes = 0;
  for (const entry of feed) {
    const size = Buffer.byteLength(JSON.stringify(entry)) + 1;
    if (!parts.length || bytes + size > 240_000) {
      parts.push([]);
      bytes = 0;
    }
    const part = parts.length - 1;
    const { id, product, date } = entry;
    index.push({ id, product, date, kinds: [...new Set(entry.changes.map((c) => c.kind))], part });
    parts[part].push(entry);
    bytes += size;
  }
  return [
    { params: { part: "index" }, props: { body: index } },
    ...parts.map((body, i) => ({ params: { part: String(i) }, props: { body } })),
  ];
}) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props }) => Response.json(props.body);
