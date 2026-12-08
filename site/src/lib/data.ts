import fs from "node:fs";
import path from "node:path";
import yaml from "js-yaml";

export interface Product {
  id: string;
  name: string;
  vendor: string;
  form: "cli" | "ide" | "desktop" | "cloud" | "orchestrator" | "assistant";
  group: "coding" | "orchestrator" | "assistant";
  color: string;
  aliases?: string[];
  related?: string[];
  homepage: string;
  coverage: {
    start: string;
    scope: string;
    known_gaps: string;
  };
}

export interface CapabilityGroup {
  id: string;
  name: string;
}

export interface Capability {
  id: string;
  name: string;
  name_zh: string;
  group: string;
  tier: "core" | "extended";
  forms: string[];
  definition: string;
  include: string;
  exclude: string;
  aliases?: string[];
  status: "active" | "candidate" | "retired";
}

export interface Release {
  id: string;
  product: string;
  date: string;
  version: string;
  title: string;
  url: string;
  source_type: string;
  content_hash: string;
  first_seen: string;
  body: string;
}

export interface Change {
  id: string;
  product: string;
  release_id: string;
  date: string;
  title: string;
  quote: string;
  quote_span: [number, number];
  level: "major" | "notable" | "routine";
  kind: "launch" | "expansion" | "deprecation" | "pricing" | "policy" | "fix";
  capabilities: string[];
  role: "first" | "evolution" | "none";
  proposed_capabilities?: string[];
  llm: {
    model: string;
    resolved_model?: string;
    prompt_version: string;
    input_hash: string;
  };
  review?: {
    status: string;
    by?: string;
    at?: string;
  };
}

export interface FirstRecord {
  capability: string;
  product: string;
  status: "confirmed" | "candidate" | "pre_coverage";
  change_id?: string;
  date?: string;
  note?: string;
  evidence_count?: number;
}

export interface WeeklyItemResolved {
  change: Change;
  release: Release;
  product: Product;
  note?: string;
}

export interface WeeklyIssue {
  week: string;
  issue_number: number;
  published: string;
  range: [string, string];
  headline: string;
  lede: string;
  featured_capability?: string;
  editorial_title: string;
  editorial_author: string;
  editorial_paragraphs: string[];
  items: WeeklyItemResolved[];
}

export interface SiteData {
  products: Product[];
  productsById: Map<string, Product>;
  groups: CapabilityGroup[];
  groupsById: Map<string, CapabilityGroup>;
  capabilities: Capability[];
  capabilitiesById: Map<string, Capability>;
  coreCapabilities: Capability[];
  extendedCapabilities: Capability[];
  firsts: FirstRecord[];
  /** Only confirmed and pre_coverage entries are exposed to the public matrix. */
  matrixFirstsByKey: Map<string, FirstRecord>;
  releases: Release[];
  releasesById: Map<string, Release>;
  releasesByProduct: Map<string, Release[]>;
  changes: Change[];
  changesById: Map<string, Change>;
  changesByRelease: Map<string, Change[]>;
  changesByProduct: Map<string, Change[]>;
  changesByCapability: Map<string, Change[]>;
  weeklyIssues: WeeklyIssue[];
  latestReleaseDate: string;
}

const REPO_ROOT = path.resolve(process.cwd(), "..");
const DATA_DIR = fs.existsSync(path.join(REPO_ROOT, "data", "products.yaml"))
  ? path.join(REPO_ROOT, "data")
  : path.join(process.cwd(), "data");
const CONTENT_DIR = fs.existsSync(path.join(REPO_ROOT, "content"))
  ? path.join(REPO_ROOT, "content")
  : path.join(process.cwd(), "content");

let cachedData: SiteData | null = null;

function readYaml<T>(filePath: string): T {
  const raw = fs.readFileSync(filePath, "utf-8");
  return yaml.load(raw) as T;
}

function readJsonl<T>(filePath: string): T[] {
  if (!fs.existsSync(filePath)) return [];
  const raw = fs.readFileSync(filePath, "utf-8");
  const out: T[] = [];
  for (const line of raw.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    out.push(JSON.parse(trimmed) as T);
  }
  return out;
}

function parseFrontmatterMarkdown(raw: string): { frontmatter: Record<string, unknown>; body: string } {
  const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!m) return { frontmatter: {}, body: raw };
  const frontmatter = (yaml.load(m[1]) as Record<string, unknown>) ?? {};
  return { frontmatter, body: m[2].trim() };
}

export function loadSiteData(): SiteData {
  if (cachedData) return cachedData;

  const prodDoc = readYaml<{ products: Product[] }>(path.join(DATA_DIR, "products.yaml"));
  const products = prodDoc.products;
  const productsById = new Map(products.map((p) => [p.id, p]));

  const capDoc = readYaml<{ groups: CapabilityGroup[]; capabilities: Capability[] }>(
    path.join(DATA_DIR, "capabilities.yaml")
  );
  const groups = capDoc.groups;
  const groupsById = new Map(groups.map((g) => [g.id, g]));
  const capabilities = capDoc.capabilities.filter((c) => c.status === "active");
  const capabilitiesById = new Map(capabilities.map((c) => [c.id, c]));
  const coreCapabilities = capabilities.filter((c) => c.tier === "core");
  const extendedCapabilities = capabilities.filter((c) => c.tier === "extended");

  const firstsDoc = readYaml<{ firsts: FirstRecord[] }>(path.join(DATA_DIR, "firsts.yaml"));
  const firsts = firstsDoc.firsts ?? [];
  const matrixFirstsByKey = new Map<string, FirstRecord>();
  for (const f of firsts) {
    // Public matrix never renders unreviewed candidates.
    if (f.status === "confirmed" || f.status === "pre_coverage") {
      matrixFirstsByKey.set(`${f.capability}::${f.product}`, f);
    }
  }

  const releases: Release[] = [];
  const releasesById = new Map<string, Release>();
  const releasesByProduct = new Map<string, Release[]>();
  const changes: Change[] = [];
  const changesById = new Map<string, Change>();
  const changesByRelease = new Map<string, Change[]>();
  const changesByProduct = new Map<string, Change[]>();
  const changesByCapability = new Map<string, Change[]>();

  let latestReleaseDate = "2026-01-01";

  for (const prod of products) {
    const prodReleases = readJsonl<Release>(path.join(DATA_DIR, "releases", `${prod.id}.jsonl`));
    releasesByProduct.set(prod.id, prodReleases);
    for (const rel of prodReleases) {
      releases.push(rel);
      releasesById.set(rel.id, rel);
      if (rel.date > latestReleaseDate) latestReleaseDate = rel.date;
    }

    const prodChanges = readJsonl<Change>(path.join(DATA_DIR, "changes", `${prod.id}.jsonl`));
    changesByProduct.set(prod.id, prodChanges);
    for (const ch of prodChanges) {
      changes.push(ch);
      changesById.set(ch.id, ch);
      const rList = changesByRelease.get(ch.release_id);
      if (rList) rList.push(ch);
      else changesByRelease.set(ch.release_id, [ch]);

      for (const cid of ch.capabilities) {
        const cList = changesByCapability.get(cid);
        if (cList) cList.push(ch);
        else changesByCapability.set(cid, [ch]);
      }
    }
  }

  for (const list of changesByCapability.values()) {
    list.sort((a, b) => (a.date === b.date ? b.id.localeCompare(a.id) : b.date.localeCompare(a.date)));
  }

  // Load weekly issues from content/weekly/*.md
  const weeklyDir = path.join(CONTENT_DIR, "weekly");
  const weeklyIssues: WeeklyIssue[] = [];
  if (fs.existsSync(weeklyDir)) {
    for (const name of fs.readdirSync(weeklyDir)) {
      if (!name.endsWith(".md")) continue;
      const raw = fs.readFileSync(path.join(weeklyDir, name), "utf-8");
      const { frontmatter: fm, body } = parseFrontmatterMarkdown(raw);
      const rawItems = (fm.items as Array<string | { change_id: string; note?: string }>) ?? [];
      const resolvedItems: WeeklyItemResolved[] = [];
      for (const entry of rawItems) {
        const cid = typeof entry === "string" ? entry : entry.change_id;
        const note = typeof entry === "string" ? undefined : entry.note;
        const ch = changesById.get(cid);
        if (!ch) continue;
        const rel = releasesById.get(ch.release_id);
        const prod = productsById.get(ch.product);
        if (!rel || !prod) continue;
        resolvedItems.push({ change: ch, release: rel, product: prod, note });
      }
      const range = (fm.range as [string, string]) ?? ["", ""];
      const paragraphs = body
        .split(/\r?\n\s*\r?\n/)
        .map((p) => p.replace(/\s+/g, " ").trim())
        .filter(Boolean);
      weeklyIssues.push({
        week: String(fm.week ?? name.replace(/\.md$/, "")),
        issue_number: Number(fm.issue_number ?? 1),
        published: String(fm.published ?? ""),
        range,
        headline: String(fm.headline ?? ""),
        lede: String(fm.lede ?? ""),
        featured_capability: fm.featured_capability ? String(fm.featured_capability) : undefined,
        editorial_title: String(fm.editorial_title ?? ""),
        editorial_author: String(fm.editorial_author ?? "ChronoLog"),
        editorial_paragraphs: paragraphs,
        items: resolvedItems,
      });
    }
  }
  weeklyIssues.sort((a, b) => b.week.localeCompare(a.week));

  cachedData = {
    products,
    productsById,
    groups,
    groupsById,
    capabilities,
    capabilitiesById,
    coreCapabilities,
    extendedCapabilities,
    firsts,
    matrixFirstsByKey,
    releases,
    releasesById,
    releasesByProduct,
    changes,
    changesById,
    changesByRelease,
    changesByProduct,
    changesByCapability,
    weeklyIssues,
    latestReleaseDate,
  };
  return cachedData;
}

export function firstKey(capabilityId: string, productId: string): string {
  return `${capabilityId}::${productId}`;
}
