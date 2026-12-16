import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync, readdirSync } from "node:fs";

// Run against the built site to cover Astro serialization, sharding and fragment IDs.
const dist = new URL("../dist/", import.meta.url);
const read = (path) => readFileSync(new URL(path, dist), "utf8");
const json = (path) => JSON.parse(read(path));
const catalog = json("search-catalog.json");
const releases = new Map();
for (let part = 0; part < catalog.parts; part++) {
  for (const [id, product, date, , , changes] of json(`search-${part}.json`)) {
    assert(!releases.has(id), `duplicate search result ${id}`);
    releases.set(id, { product, date, changes });
  }
}
const index = json("feed-index.json");

test("each searchable release has a page and each change has an exact evidence link", () => {
  assert.equal(
    releases.size,
    readdirSync(new URL("releases/", dist), { withFileTypes: true }).filter((f) => f.isDirectory()).length,
  );
  const caps = new Set(catalog.capabilities.map((c) => c.id));
  const products = new Set(catalog.products.map((p) => p.id));
  for (const [id, { product, changes }] of releases) {
    assert(products.has(product), product);
    const html = read(`releases/${id}/index.html`);
    for (const [anchor, , ids] of changes) {
      assert(html.includes(`id="${anchor}"`), anchor);
      for (const capability of ids) assert(caps.has(capability), capability);
    }
  }
});

test("feed contains each nonempty release once, newest first, with exact filter metadata", () => {
  const present = new Set();
  let last = "9999-12-31";
  const parts = new Map();
  for (const { id, product, date, kinds, part } of index) {
    if (!parts.has(part)) parts.set(part, new Map(json(`feed-${part}.json`).map((item) => [item.id, item])));
    const row = parts.get(part).get(id);
    assert(row && !present.has(id), id);
    present.add(id);
    assert(date <= last, date);
    last = date;
    const canonical = releases.get(id);
    assert.equal(row.product, product);
    assert.equal(row.date, date);
    assert.equal(product, canonical.product);
    assert.equal(date, canonical.date);
    assert.match(row.url, /^https?:\/\//);
    assert.deepEqual(new Set(row.changes.map((c) => c.kind)), new Set(kinds));
    assert.deepEqual(row.changes.map((c) => c.id).sort(), canonical.changes.map(([anchor]) => anchor).sort());
  }
  for (const [id, { changes }] of releases) assert.equal(present.has(id), changes.length > 0, id);
});

test("the first release is readable before JavaScript and catalog pages have titles", () => {
  const home = read("index.html");
  assert(home.includes(`/releases/${index[0].id}#`));
  for (const [folder, items] of [
    ["products", catalog.products],
    ["capabilities", catalog.capabilities],
    ["weekly", catalog.issues],
  ]) {
    for (const item of items) assert.match(read(`${folder}/${item.id}/index.html`), /<h1[ >]/);
  }
});
