import preact from "@astrojs/preact";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "astro/config";
import {
  V1_ACTIVE_PRODUCT_MAP,
  V1_FROZEN_PRODUCTS,
} from "./src/lib/v1-redirects-data.mjs";

const siteUrl = "https://wang-shuo.github.io";
const base = process.env.CHRONOLOG_BASE_PATH ?? "/chronolog";

function normBase(b) {
  const trimmed = b.replace(/\/+$/, "");
  return trimmed === "" || trimmed === "/" ? "" : trimmed;
}

function buildRedirectHtml(targetPath, legacyPath) {
  const b = normBase(base);
  const destination = `${b}${targetPath}`;
  const canonical = `${siteUrl}${destination}`;
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>页面已迁移 · ChronoLog</title>
  <meta name="robots" content="noindex" />
  <link rel="canonical" href="${canonical}" />
  <meta http-equiv="refresh" content="0; url=${destination}" />
</head>
<body>
  <p>旧版路径 <code>${legacyPath}</code> 已迁移至 <a href="${destination}">${canonical}</a>。</p>
</body>
</html>
`;
}

function isCaseSensitiveFs(dir) {
  const probeLower = path.join(dir, ".case-probe-test");
  const probeUpper = path.join(dir, ".CASE-PROBE-TEST");
  try {
    fs.writeFileSync(probeLower, "1");
    const collides = fs.existsSync(probeUpper);
    fs.unlinkSync(probeLower);
    return !collides;
  } catch {
    try {
      if (fs.existsSync(probeLower)) fs.unlinkSync(probeLower);
    } catch {
      // ignore
    }
    return false;
  }
}

/**
 * Emits static HTML redirects for uppercase v1 paths that share names with
 * lowercase v2 paths (Products/*, Releases/*, About) when building on a
 * case-sensitive filesystem (Linux / GitHub Actions / GitHub Pages).
 * On case-insensitive macOS, skips these to avoid clobbering v2 lowercase
 * pages, relying on 404.html fallback instead.
 */
function v1CaseSensitiveRedirects() {
  return {
    name: "chronolog-v1-redirects",
    hooks: {
      "astro:build:done": ({ dir, logger }) => {
        const outDir = fileURLToPath(dir);
        if (!isCaseSensitiveFs(outDir)) {
          logger.info(
            "Case-insensitive FS detected: skipping uppercase Products/Releases/About static redirects (handled by 404.html; Themes/Changes/Archive emitted statically).",
          );
          return;
        }

        const writeRedirect = (relDir, targetPath, legacyPath) => {
          const fullDir = path.join(outDir, relDir);
          fs.mkdirSync(fullDir, { recursive: true });
          fs.writeFileSync(
            path.join(fullDir, "index.html"),
            buildRedirectHtml(targetPath, legacyPath),
            "utf8",
          );
        };

        let count = 0;
        writeRedirect("Products", "/products", "/Products/");
        writeRedirect("Releases", "/products", "/Releases/");
        writeRedirect("About", "/about", "/About");
        count += 3;

        for (const [slug, id] of Object.entries(V1_ACTIVE_PRODUCT_MAP)) {
          writeRedirect(`Products/${slug}`, `/products/${id}`, `/Products/${slug}`);
          writeRedirect(`Releases/${slug}`, `/products/${id}`, `/Releases/${slug}`);
          count += 2;
        }
        for (const slug of V1_FROZEN_PRODUCTS) {
          writeRedirect(`Products/${slug}`, "/products", `/Products/${slug}`);
          writeRedirect(`Releases/${slug}`, "/products", `/Releases/${slug}`);
          count += 2;
        }

        logger.info(`Emitted ${count} case-sensitive v1 static redirect pages.`);
      },
    },
  };
}

export default defineConfig({
  site: siteUrl,
  base,
  output: "static",
  trailingSlash: "ignore",
  build: {
    format: "directory",
  },
  devToolbar: { enabled: false },
  integrations: [preact(), v1CaseSensitiveRedirects()],
});
