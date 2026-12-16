import { Check, X } from "lucide-preact";
import { useEffect, useRef, useState } from "preact/hooks";
import { type FeedProduct } from "../../lib/feed";
import { GROUP_LABELS } from "../../lib/format";
import { brandSrc } from "../../lib/brand";
import { toggle } from "../../lib/library";

export default function FollowPicker({
  products,
  initial,
  close,
  save,
}: {
  products: FeedProduct[];
  initial: string[];
  close: () => void;
  save: (ids: string[]) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [ids, setIds] = useState(initial);
  useEffect(() => {
    dialog.current?.showModal();
  }, []);
  return (
    <dialog
      ref={dialog}
      class="modal follow"
      aria-labelledby="follow-title"
      onCancel={close}
      onClick={(e) => {
        if (e.target === dialog.current) close();
      }}
    >
      <div>
        <header>
          <h2 id="follow-title">关注产品</h2>
          <p>在「我的关注」查看它们的更新。选择仅保存在此浏览器。</p>
          <button class="icon-btn close-modal" onClick={close} aria-label="关闭">
            <X size={19} />
          </button>
        </header>
        <div class="follow-list">
          {Object.entries(GROUP_LABELS).map(([group, label]) => (
            <section key={group}>
              <h3>{label}</h3>
              <div>
                {products
                  .filter((p) => p.group === group)
                  .map((p) => (
                    <button
                      key={p.id}
                      aria-pressed={ids.includes(p.id)}
                      onClick={() => setIds(toggle(ids, p.id))}
                    >
                      <img width={24} height={24} src={brandSrc(p.id)} alt="" />
                      {p.name}
                      <span>{ids.includes(p.id) && <Check size={13} strokeWidth={3} />}</span>
                    </button>
                  ))}
              </div>
            </section>
          ))}
        </div>
        <footer>
          <button onClick={() => setIds(ids.length ? [] : products.map((p) => p.id))}>
            {ids.length ? "清空选择" : "全选"}
          </button>
          <button class="solid-btn" onClick={() => save(ids)}>
            保存关注（{ids.length}）
          </button>
        </footer>
      </div>
    </dialog>
  );
}
