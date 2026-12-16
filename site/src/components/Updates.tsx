import { useEffect, useRef, useState } from "preact/hooks";
import {
  Bookmark,
  CalendarDays,
  Check,
  ChevronDown,
  Inbox,
  Plus,
  SlidersHorizontal,
  Star,
  TrendingUp,
  X,
  ArrowRight,
  Settings2,
} from "lucide-preact";
import { href } from "../lib/format";
import { brandSrc } from "../lib/brand";
import { type FeedEntry, type FeedIndex, type FeedProduct, PAGE_SIZE, kinds } from "../lib/feed";
import { readShelf, toggle, writeShelf } from "../lib/library";
import Calendar, { dateTitle } from "./feed/Calendar";
import ReleaseCard from "./feed/ReleaseCard";
import FollowPicker from "./feed/FollowPicker";

type Tab = "all" | "following" | "saved";
type Filter = { view: Tab; product: string; kind: keyof typeof kinds | ""; date: string };
const defaults: Filter = { view: "all", product: "", kind: "", date: "" };
const tabs = { all: "全部动态", following: "我的关注", saved: "已收藏" };
interface Props {
  initial: FeedEntry[];
  products: FeedProduct[];
  counts: Record<string, number>;
  activity: (FeedProduct & { history: number[]; total: number })[];
}

async function readPart<T>(part: string | number): Promise<T> {
  const response = await fetch(href(`/feed-${part}.json`));
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}
function Sparkline({ values }: { values: number[] }) {
  const max = Math.max(...values, 1);
  const points = values.map((v, i) => [2 + 12 * i, 24 - 21 * (v / max)]);
  const d = points
    .map(([x, y], i) => (i === 0 ? "M2 " + y : `C${x - 6} ${points[i - 1][1]} ${x - 6} ${y} ${x} ${y}`))
    .join(" ");
  return (
    <svg width="76" height="27" viewBox="0 0 76 27" aria-hidden="true">
      <path d={d + "V27 H2 Z"} fill="currentColor" opacity=".08" />
      <path d={d} fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
    </svg>
  );
}

export default function Updates({ initial, products, counts, activity }: Props) {
  const [rows, setRows] = useState(initial);
  const [filter, setFilter] = useState<Filter>(defaults);
  const { view, product, kind, date } = filter;
  const [following, setFollowing] = useState<string[]>([]);
  const [saved, setSaved] = useState<string[]>([]);
  const [manage, setManage] = useState(false);
  const [calendar, setCalendar] = useState(false);
  const [limit, setLimit] = useState(PAGE_SIZE);
  const [more, setMore] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const [toast, setToast] = useState("");
  const [refresh, setRefresh] = useState(0);
  const index = useRef<Promise<FeedIndex>>();
  const cache = useRef(new Map<number, Promise<FeedEntry[]>>());
  const stream = useRef<HTMLElement>(null);
  const dateDialog = useRef<HTMLDialogElement>(null);
  const latest = initial[0].date;
  const avatars = ["claude", "chatgpt", "cursor", "gemini", "github-copilot-cli"];
  const byId = new Map(products.map((p) => [p.id, p]));

  function apply(next: Partial<Filter>) {
    const value = { ...filter, ...next };
    setLimit(PAGE_SIZE);
    setFilter(value);
    const url = new URL(location.href);
    for (const key of Object.keys(value) as (keyof Filter)[]) {
      if (value[key] === defaults[key]) url.searchParams.delete(key);
      else url.searchParams.set(key, value[key]);
    }
    history.replaceState({ ...history.state, feedSize: PAGE_SIZE }, "", url);
    if (stream.current && stream.current.getBoundingClientRect().top < 0) {
      stream.current.scrollIntoView({ block: "start" });
    }
  }
  useEffect(() => {
    function sync() {
      setFollowing(readShelf("following").filter((id) => byId.has(id)));
      setSaved(readShelf("saved"));
    }
    sync();
    if (Number.isSafeInteger(history.state?.feedSize) && history.state.feedSize > PAGE_SIZE) {
      setLimit(history.state.feedSize);
    }
    const params = new URLSearchParams(location.search);
    const [v, p, k, d] = ["view", "product", "kind", "date"].map((key) => params.get(key) || "");
    setFilter({
      view: Object.hasOwn(tabs, v) ? (v as Tab) : "all",
      product: byId.has(p) ? p : "",
      kind: Object.hasOwn(kinds, k) ? (k as Filter["kind"]) : "",
      date: Object.hasOwn(counts, d) ? d : "",
    });
    window.addEventListener("storage", sync);
    window.addEventListener("pageshow", sync);
    return () => {
      window.removeEventListener("storage", sync);
      window.removeEventListener("pageshow", sync);
    };
  }, []);
  useEffect(() => {
    let cancelled = false;
    setError(false);
    if (view === "all" && !product && !kind && !date && limit === PAGE_SIZE) {
      setRows(initial);
      setMore(true);
      setBusy(false);
      return;
    }
    if ((view === "following" && !following.length) || (view === "saved" && !saved.length)) {
      setRows([]);
      setMore(false);
      setBusy(false);
      return;
    }
    async function load() {
      setBusy(true);
      try {
        index.current ??= readPart<FeedIndex>("index").catch((e) => {
          index.current = undefined;
          throw e;
        });
        const list = (await index.current).filter(
          (item) =>
            (!date || item.date === date) &&
            (!product || item.product === product) &&
            (!kind || item.kinds.includes(kind)) &&
            (view !== "following" || following.includes(item.product)) &&
            (view !== "saved" || saved.includes(item.id)),
        );
        if (cancelled) return;
        const wanted = list.slice(0, limit);
        const parts = new Set(wanted.map((entry) => entry.part));
        const batches = await Promise.all(
          [...parts].map((n) => {
            if (!cache.current.has(n))
              cache.current.set(
                n,
                readPart<FeedEntry[]>(n).catch((e) => {
                  cache.current.delete(n);
                  throw e;
                }),
              );
            return cache.current.get(n)!;
          }),
        );
        if (cancelled) return;
        const lookup = new Map(batches.flat().map((item) => [item.id, item]));
        if (!wanted.every((item) => lookup.has(item.id))) {
          // An automatic data deployment may have shifted the page boundaries.
          cache.current.clear();
          index.current = undefined;
          throw new Error("Stale feed index");
        }
        setRows(wanted.map((item) => lookup.get(item.id)!));
        setMore(list.length > limit);
      } catch {
        if (!cancelled) setError(true);
      } finally {
        if (!cancelled) setBusy(false);
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, [filter, limit, refresh, view === "following" && following, view === "saved" && saved]);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(""), 2400);
    return () => clearTimeout(timer);
  }, [toast]);
  useEffect(() => {
    if (calendar) dateDialog.current?.showModal();
  }, [calendar]);
  const onSelect = (day: string) => {
    apply({ date: day });
    setCalendar(false);
  };
  const saveProduct = (ids: string[]) => {
    const ok = writeShelf("following", ids);
    setFollowing(ids);
    setManage(false);
    apply({ ...defaults, view: ids.length ? "following" : "all" });
    setToast(
      !ok ? "浏览器限制了存储，仅本次有效" : ids.length ? `已关注 ${ids.length} 款产品` : "已清空关注",
    );
  };
  const saveRelease = (id: string) => {
    const ids = toggle(saved, id);
    const ok = writeShelf("saved", ids);
    setSaved(ids);
    setToast(!ok ? "浏览器限制了存储，仅本次有效" : ids.includes(id) ? "已收藏本次发布" : "已取消收藏");
  };
  const dayGroups = new Map<string, FeedEntry[]>();
  for (const row of rows) {
    if (!dayGroups.has(row.date)) dayGroups.set(row.date, []);
    dayGroups.get(row.date)!.push(row);
  }
  const emptyFollow = view === "following" && !following.length;
  const emptySaved = view === "saved" && !saved.length;
  return (
    <>
      <section class="hero">
        <img class="scenery" src={href("/observatory.webp")} alt="" fetchPriority="high" />
        <div class="hero-copy">
          <h1>AI 产品更新雷达</h1>
          <p>
            追踪 {products.length} 款 AI 产品的更新，
            <wbr />
            每条都能查到官方原文。
          </p>
          <div class="hero-actions">
            <button class="solid-btn" onClick={() => setManage(true)} aria-haspopup="dialog">
              {following.length ? (
                <>
                  <Settings2 size={17} />
                  管理关注
                </>
              ) : (
                <>
                  <Plus size={18} />
                  关注产品
                </>
              )}
            </button>
            <a class="avatars" href={href("/products")} aria-label="查看所有追踪产品">
              {avatars.map((id) => (
                <span key={id}>
                  <img src={brandSrc(id)} alt="" width={19} height={19} />
                </span>
              ))}
              <span>+{products.length - avatars.length}</span>
            </a>
          </div>
        </div>
      </section>
      <div class="feed-grid">
        <section class="stream" ref={stream} aria-label="更新动态">
          <div class="feed-controls">
            <div class="feed-tabs">
              {(Object.keys(tabs) as Tab[]).map((t) => (
                <button key={t} aria-pressed={t === view} onClick={() => apply({ ...defaults, view: t })}>
                  {t === "following" && <Star size={16} />}
                  {t === "saved" && <Bookmark size={16} />}
                  {tabs[t]}
                </button>
              ))}
            </div>
            <div class="filters">
              <label class={product ? "selected" : ""}>
                <span>{product ? byId.get(product)?.name : "全部产品"}</span>
                <ChevronDown size={15} />
                <select
                  aria-label="按产品筛选"
                  value={product}
                  onChange={(e) => apply({ product: e.currentTarget.value })}
                >
                  <option value="">全部产品</option>
                  {products
                    .filter((p) => view !== "following" || following.includes(p.id))
                    .map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name}
                      </option>
                    ))}
                </select>
              </label>
              <label class={kind ? "selected" : ""}>
                <SlidersHorizontal size={15} />
                <span>{kind ? kinds[kind] : "筛选"}</span>
                <select
                  aria-label="按更新类型筛选"
                  value={kind}
                  onChange={(e) => apply({ kind: e.currentTarget.value as Filter["kind"] })}
                >
                  <option value="">全部类型</option>
                  {Object.entries(kinds).map(([key, value]) => (
                    <option key={key} value={key}>
                      {value}
                    </option>
                  ))}
                </select>
              </label>
              <button class="small-calendar" aria-label="按日期筛选" onClick={() => setCalendar(true)}>
                <CalendarDays size={17} />
              </button>
            </div>
          </div>
          {(product || kind || date) && (
            <div class="applied">
              {product && (
                <button onClick={() => apply({ product: "" })}>
                  {byId.get(product)?.name} <X size={14} />
                </button>
              )}
              {kind && (
                <button onClick={() => apply({ kind: "" })}>
                  {kinds[kind]} <X size={14} />
                </button>
              )}
              {date && (
                <button onClick={() => apply({ date: "" })}>
                  {date} <X size={14} />
                </button>
              )}
              <button onClick={() => apply({ product: "", kind: "", date: "" })}>清空筛选</button>
            </div>
          )}
          {error ? (
            <div class="feed-empty" role="alert">
              <h3>未能加载更新</h3>
              <button class="outline-btn" onClick={() => setRefresh(refresh + 1)}>
                重试
              </button>
            </div>
          ) : !busy && !rows.length ? (
            <div class="feed-empty">
              {emptyFollow ? <Star /> : emptySaved ? <Bookmark /> : <Inbox />}
              <h3>
                {emptyFollow ? "想追踪哪些产品？" : emptySaved ? "还没有收藏的发布" : "没有符合条件的动态"}
              </h3>
              <p>
                {emptyFollow
                  ? "关注常用的 AI 工具，集中查看它们的更新。"
                  : emptySaved
                    ? "点击发布右上角的书签，留到稍后再读。收藏保存在此浏览器。"
                    : "换个日期或筛选条件试试。"}
              </p>
              <button
                class="outline-btn"
                onClick={() =>
                  emptyFollow ? setManage(true) : apply({ ...defaults, view: emptySaved ? "all" : view })
                }
              >
                {emptyFollow ? "选择关注产品" : emptySaved ? "浏览全部动态" : "清空筛选"}
              </button>
            </div>
          ) : (
            <div class="timeline" aria-busy={busy}>
              {Array.from(dayGroups, ([day, entries]) => (
                <section key={day} class="day">
                  <h2>
                    {dateTitle(day)}
                    {day.slice(0, 4) !== latest.slice(0, 4) && <span>{day.slice(0, 4)} 年</span>}
                  </h2>
                  {entries.map((item) => (
                    <ReleaseCard
                      key={item.id + kind}
                      entry={item}
                      name={byId.get(item.product)!.name}
                      saved={saved.includes(item.id)}
                      onSave={() => saveRelease(item.id)}
                      kind={kind}
                    />
                  ))}
                </section>
              ))}
              {(more || busy) && (
                <button
                  class="load-more"
                  disabled={busy}
                  onClick={() => {
                    history.replaceState({ ...history.state, feedSize: limit + PAGE_SIZE }, "");
                    setLimit(limit + PAGE_SIZE);
                  }}
                >
                  {busy ? (
                    "正在加载…"
                  ) : (
                    <>
                      加载更多动态 <ChevronDown size={16} />
                    </>
                  )}
                </button>
              )}
            </div>
          )}
        </section>
        <aside class="feed-side">
          <Calendar counts={counts} selected={date} onSelect={onSelect} />
          <section class="activity pane">
            <header>
              <TrendingUp size={19} />
              <h2>近 7 天活跃产品</h2>
              <span>变化数</span>
            </header>
            <ol>
              {activity.map((p) => (
                <li key={p.id}>
                  <a href={href("/products/" + p.id)}>
                    <img src={brandSrc(p.id)} alt="" width={22} height={22} />
                    <span>{p.name}</span>
                    <Sparkline values={p.history} />
                    <b>{p.total}</b>
                  </a>
                </li>
              ))}
            </ol>
            <div class="activity-foot">
              <span>截至 {latest}</span>
              <a href={href("/products")}>
                查看全部 <ArrowRight size={14} />
              </a>
            </div>
          </section>
        </aside>
      </div>
      {manage && (
        <FollowPicker
          products={products}
          initial={following}
          close={() => setManage(false)}
          save={saveProduct}
        />
      )}
      {calendar && (
        <dialog
          ref={dateDialog}
          class="date-dialog"
          aria-label="按日期筛选"
          onCancel={() => setCalendar(false)}
          onClick={(e) => {
            if (e.target === dateDialog.current) setCalendar(false);
          }}
        >
          <Calendar counts={counts} selected={date} onSelect={onSelect} close={() => setCalendar(false)} />
        </dialog>
      )}
      <div role="status" class="toast">
        {toast && (
          <>
            <Check size={17} />
            {toast}
          </>
        )}
      </div>
    </>
  );
}
