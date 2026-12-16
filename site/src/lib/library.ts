// Personal choices stay in this browser. Fall back to this tab if storage is blocked.
type Shelf = "following" | "saved";
const local = new Map<Shelf, string[]>();
export function readShelf(key: Shelf): string[] {
  if (local.has(key)) return local.get(key)!;
  try {
    const raw = JSON.parse(localStorage.getItem("chronolog:" + key) ?? "[]");
    if (Array.isArray(raw)) return raw.filter((item) => typeof item === "string");
  } catch {
    /* private browsing or invalid data */
  }
  return [];
}
export function writeShelf(key: Shelf, ids: string[]) {
  try {
    localStorage.setItem("chronolog:" + key, JSON.stringify(ids));
    local.delete(key);
  } catch {
    local.set(key, ids);
    return false;
  }
  return true;
}
export function toggle(ids: string[], id: string) {
  return ids.includes(id) ? ids.filter((i) => i !== id) : [id, ...ids];
}
