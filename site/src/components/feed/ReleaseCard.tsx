import { Bookmark, ChevronDown, ChevronUp, ExternalLink } from "lucide-preact";
import { useState } from "preact/hooks";
import { brandSrc } from "../../lib/brand";
import { href, renderInlineCode } from "../../lib/format";
import { type FeedEntry, kinds } from "../../lib/feed";

interface Props {
  entry: FeedEntry;
  name: string;
  saved: boolean;
  onSave: () => void;
  kind: keyof typeof kinds | "";
}
export default function ReleaseCard({ entry, name, saved, onSave, kind }: Props) {
  const [open, setOpen] = useState(false);
  const changes = entry.changes.filter((c) => !kind || c.kind === kind);
  const label = (saved ? "取消收藏" : "收藏") + " " + name + " " + (entry.version || entry.date);
  const details = href("/releases/" + entry.id);
  return (
    <article class="update-card">
      <header>
        <a class="release-name" href={href("/products/" + entry.product)}>
          <img width={32} height={32} src={brandSrc(entry.product)} alt="" />
          {name}
        </a>
        {entry.version && (
          <a href={details} class="version">
            {entry.version}
          </a>
        )}
        <div class="release-tools">
          <a
            class="icon-btn"
            href={entry.url}
            title="查看官方原文"
            aria-label={name + " 官方原文"}
            target="_blank"
            rel="noopener noreferrer"
          >
            <ExternalLink size={17} />
          </a>
          <button class="icon-btn" aria-pressed={saved} aria-label={label} title={label} onClick={onSave}>
            <Bookmark size={18} fill={saved ? "currentColor" : "none"} />
          </button>
        </div>
      </header>
      <ul>
        {changes.slice(0, open ? undefined : 3).map((change) => (
          <li key={change.id}>
            <span class={"kind " + change.kind}>{kinds[change.kind]}</span>
            <a
              href={details + "#" + change.id}
              dangerouslySetInnerHTML={{ __html: renderInlineCode(change.title) }}
            />
          </li>
        ))}
      </ul>
      {changes.length > 3 && (
        <button
          class="expand"
          onClick={(event) => {
            const card = event.currentTarget.closest("article");
            if (open && card && card.getBoundingClientRect().top < 100) card.scrollIntoView();
            setOpen(!open);
          }}
          aria-expanded={open}
        >
          {open ? (
            <>
              收起更新 <ChevronUp size={15} />
            </>
          ) : (
            <>
              展开全部 {changes.length} 条 <ChevronDown size={15} />
            </>
          )}
        </button>
      )}
      {(open || changes.length <= 3) && (
        <a class="detail-link" href={details}>
          查看发布详情 →
        </a>
      )}
    </article>
  );
}
