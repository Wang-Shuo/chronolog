import { readShelf } from "../lib/library";

const compare = document.querySelector<HTMLElement>(".compare")!;
const find = <T extends HTMLElement = HTMLElement>(selector: string) => compare.querySelector<T>(selector)!;
const field = (selector: string) => find<HTMLInputElement>(selector);
const table = find<HTMLTableElement>("table");
const viewport = find(".grid-wrap");
const query = field("#find-cap");
const group = find<HTMLSelectElement>("#select-group");
const diff = field("#differences");
const defaults = compare.dataset.defaults!.split(",");
const headers = [...table.querySelectorAll<HTMLTableCellElement>("th[data-product]")];
const productIds = headers.map((th) => th.dataset.product!);
const normalize = (text: string) =>
  text
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[\s-]+/g, "");

const scrollNav = find(".scroll-nav");
const [previous, next] = scrollNav.querySelectorAll("button");
function updateScrollNav() {
  const extent = viewport.scrollWidth - viewport.clientWidth;
  scrollNav.hidden = extent < 2;
  previous.disabled = viewport.scrollLeft < 1;
  next.disabled = viewport.scrollLeft >= extent - 1;
}

function scrollByProducts(direction: number) {
  const space = viewport.clientWidth - find(".row-name").offsetWidth;
  const column = find("th[data-product]:not([hidden])").getBoundingClientRect().width;
  const page = Math.max(1, Math.floor(space / column));
  viewport.scrollBy({
    left: direction * page * column,
    behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth",
  });
}
previous.addEventListener("click", () => scrollByProducts(-1));
next.addEventListener("click", () => scrollByProducts(1));
viewport.addEventListener("scroll", updateScrollNav, { passive: true });
const observer = new ResizeObserver(updateScrollNav);
observer.observe(viewport);
observer.observe(table);

// The static table holds every evidence link. Queries only change visible rows and columns.
const sections = [...table.tBodies].map((body) => ({
  body,
  rows: [...body.querySelectorAll<HTMLTableRowElement>("[data-keywords]")].map((row) => ({
    row,
    words: normalize(row.dataset.keywords!),
    cells: [...row.cells].slice(1),
  })),
}));
let selected: string[] = [];

function syncUrl() {
  const url = new URL(location.href);
  const products = selected.length === productIds.length ? "all" : selected.join(",");
  const params = {
    products: products === defaults.join(",") ? "" : products,
    group: group.value,
    q: query.value.trim(),
    diff: diff.checked ? "1" : "",
  };
  for (const [key, value] of Object.entries(params)) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  // Keep comma-separated product lists legible in copied URLs.
  url.search = url.search.replace(/%2C/g, ",");
  history.replaceState(history.state, "", url);
}

function filterRows() {
  let count = 0;
  const needle = normalize(query.value);
  for (const { body, rows } of sections) {
    let visible = 0;
    for (const { row, words, cells } of rows) {
      let match = (!group.value || body.dataset.group === group.value) && words.includes(needle);
      if (match && diff.checked) {
        // Different announcement dates alone do not imply different capabilities.
        const records = cells.filter((cell) => !cell.hidden && cell.classList.contains("record")).length;
        match = records > 0 && records < selected.length;
      }
      row.hidden = !match;
      if (match) visible++;
    }
    body.hidden = !visible;
    count += visible;
  }
  find("#result-size").textContent = count + " 项";
  find("#diff-explanation").hidden = !diff.checked;
  find("#no-results").hidden = count !== 0;
  viewport.scrollTop = 0;
  syncUrl();
}

function showProducts(ids: string[]) {
  const known = productIds.filter((id) => ids.includes(id));
  selected = known.length ? known : defaults;
  headers.forEach((th) => {
    th.hidden = !selected.includes(th.dataset.product!);
  });
  for (const { body, rows } of sections) {
    body.rows[0].cells[0].colSpan = selected.length + 1;
    for (const { cells } of rows) {
      cells.forEach((cell, i) => {
        cell.hidden = headers[i].hidden;
      });
    }
  }
  find("#selection-size").textContent = String(selected.length);
  viewport.style.setProperty("--columns", String(selected.length));
  viewport.scrollLeft = 0;
  diff.disabled = selected.length === 1;
  if (diff.disabled) diff.checked = false;
  filterRows();
  updateScrollNav();
}

function readUrl() {
  const params = new URLSearchParams(location.search);
  const products = params.get("products");
  query.value = (params.get("q") ?? "").slice(0, query.maxLength);
  group.value = params.get("group") ?? "";
  if (!group.value) group.value = "";
  diff.checked = params.get("diff") === "1";
  showProducts(products === "all" ? productIds : (products?.split(",") ?? defaults));
}
readUrl();
window.addEventListener("popstate", readUrl);
query.addEventListener("input", filterRows);
group.addEventListener("change", filterRows);
diff.addEventListener("change", filterRows);
find("#reset-filters").addEventListener("click", () => {
  query.value = group.value = "";
  diff.checked = false;
  filterRows();
  query.focus();
});

let copyTimer: number;
const copyView = find("#copy-view");
copyView.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    const label = find("#copy-view span");
    copyView.classList.add("copied");
    label.textContent = "已复制";
    clearTimeout(copyTimer);
    copyTimer = window.setTimeout(() => {
      label.textContent = "复制链接";
      copyView.classList.remove("copied");
    }, 2000);
  } catch {
    window.prompt("复制当前对比链接", location.href);
  }
});

// The picker edits a draft. Dismissing it, including via Escape, leaves the table alone.
const picker = find<HTMLDialogElement>("#product-picker");
const form = find<HTMLFormElement>("#product-picker form");
const search = field("#find-product");
const boxes = [...form.querySelectorAll<HTMLInputElement>('input[name="product"]')];
const all = find<HTMLButtonElement>("#all-products");
const submit = find<HTMLButtonElement>("#apply-products");
const choices = find(".choices");
const checked = () => boxes.filter((box) => box.checked).map((box) => box.value);

function refreshPicker() {
  const count = checked().length;
  const needle = normalize(search.value);
  const matching = boxes.filter((box) => {
    const label = box.closest("label")!;
    label.hidden = !normalize(label.dataset.match!).includes(needle);
    return !label.hidden;
  });
  for (const section of form.querySelectorAll<HTMLElement>("[data-form]")) {
    section.hidden = !section.querySelector("label:not([hidden])");
    section.querySelector<HTMLElement>(".only-group")!.hidden = !!needle;
  }
  find("#no-products").hidden = !!matching.length;
  all.disabled = !matching.length;
  all.textContent = matching.length && matching.every((box) => box.checked) ? "清空" : "全选";
  submit.disabled = !count;
  submit.textContent = count ? `对比 ${count} 款产品` : "请选择产品";
}

function draft(ids: string[]) {
  boxes.forEach((box) => {
    box.checked = ids.includes(box.value);
  });
  search.value = "";
  refreshPicker();
}

const useFollowing = find("#use-following");
find("#choose").addEventListener("click", () => {
  const following = readShelf("following").filter((id) => productIds.includes(id));
  useFollowing.hidden = !following.length;
  useFollowing.onclick = () => draft(following);
  draft(selected);
  picker.showModal();
  choices.scrollTop = 0;
});
find(".restore").addEventListener("click", () => draft(defaults));
find(".close").addEventListener("click", () => picker.close());
find(".cancel").addEventListener("click", () => picker.close());
picker.addEventListener("click", (event) => {
  if (event.target === picker) picker.close();
});
search.addEventListener("input", refreshPicker);
form.addEventListener("change", refreshPicker);
all.addEventListener("click", () => {
  const visible = boxes.filter((box) => !box.closest("label")!.hidden);
  const select = !visible.every((box) => box.checked);
  visible.forEach((box) => {
    box.checked = select;
  });
  refreshPicker();
});
for (const button of form.querySelectorAll(".only-group")) {
  button.addEventListener("click", () => {
    const section = button.closest("[data-form]")!;
    draft(boxes.filter((box) => section.contains(box)).map((box) => box.value));
  });
}
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const products = checked();
  if (!products.length) return;
  showProducts(products);
  picker.close();
});
