import { href } from "./format";

/** Product IDs come from the catalog. Both editions of Qoder use the same mark. */
export function brandSrc(id: string): string {
  const brand = id === "qoder-cn" ? "qoder" : id;
  const extension = brand === "cindy" || brand === "orca" ? "png" : "svg";
  return href(`/brands/${encodeURIComponent(brand)}.${extension}`);
}
