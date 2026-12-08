import {
  V1_ACTIVE_PRODUCT_MAP,
  V1_FROZEN_PRODUCTS,
  V1_THEME_MAP,
} from "./v1-redirects-data.mjs";

export { V1_ACTIVE_PRODUCT_MAP, V1_FROZEN_PRODUCTS, V1_THEME_MAP };

export interface RedirectEntry {
  slug: string;
  target: string; // site-relative path starting with "/"
  label: string;
}

export const V1_PRODUCT_REDIRECTS: RedirectEntry[] = [
  ...Object.entries(V1_ACTIVE_PRODUCT_MAP).map(([slug, id]) => ({
    slug,
    target: `/products/${id}`,
    label: slug.replace(/-/g, " "),
  })),
  ...V1_FROZEN_PRODUCTS.map((slug) => ({
    slug,
    target: "/products",
    label: `${slug.replace(/-/g, " ")}（v2 产品目录）`,
  })),
];

export const V1_THEME_REDIRECTS: RedirectEntry[] = Object.entries(V1_THEME_MAP).map(
  ([slug, target]) => ({
    slug,
    target,
    label: slug,
  }),
);
