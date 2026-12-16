import { CalendarDays, ChevronDown, ChevronLeft, ChevronRight, X } from "lucide-preact";
import { useEffect, useMemo, useState } from "preact/hooks";

const weekday = ["一", "二", "三", "四", "五", "六", "日"];
const toIso = (date: Date) => date.toISOString().slice(0, 10);
export function dateTitle(date: string) {
  const day = new Date(date);
  return (
    <>
      <time dateTime={date}>
        {day.getUTCMonth() + 1} 月 {day.getUTCDate()} 日
      </time>
      <span>星期{weekday[(day.getUTCDay() + 6) % 7]}</span>
    </>
  );
}

interface Props {
  counts: Record<string, number>;
  selected: string;
  onSelect: (day: string) => void;
  close?: () => void;
}
export default function Calendar({ counts, selected, onSelect, close }: Props) {
  const days = useMemo(() => Object.keys(counts).sort(), [counts]);
  const months = useMemo(() => [...new Set(days.map((d) => d.slice(0, 7)))].reverse(), [days]);
  const latest = days[days.length - 1];
  const [month, setMonth] = useState((selected || latest).slice(0, 7));
  useEffect(() => {
    setMonth((selected || latest).slice(0, 7));
  }, [selected, latest]);
  const [year, m] = month.split("-").map(Number);
  const start = new Date(Date.UTC(year, m - 1, 1));
  const offset = (start.getUTCDay() + 6) % 7;
  const length = new Date(Date.UTC(year, m, 0)).getUTCDate();
  function move(shift: number) {
    setMonth(months[months.indexOf(month) - shift]);
  }
  return (
    <section class="calendar pane" aria-label="更新日历">
      <header>
        <CalendarDays size={18} />
        <h2 aria-live="polite">
          <label>
            {year} 年 {m} 月 <ChevronDown size={14} />
            <select aria-label="跳转月份" value={month} onChange={(e) => setMonth(e.currentTarget.value)}>
              {months.map((value) => (
                <option value={value} key={value}>
                  {value.replace("-", " 年 ")} 月
                </option>
              ))}
            </select>
          </label>
        </h2>
        <button
          class="icon-btn"
          disabled={month <= days[0].slice(0, 7)}
          onClick={() => move(-1)}
          aria-label="上个月"
        >
          <ChevronLeft size={17} />
        </button>
        <button
          class="icon-btn"
          disabled={month >= latest.slice(0, 7)}
          onClick={() => move(1)}
          aria-label="下个月"
        >
          <ChevronRight size={17} />
        </button>
        {close && (
          <button class="icon-btn" onClick={close} aria-label="关闭日历">
            <X size={18} />
          </button>
        )}
      </header>
      <div class="days">
        {weekday.map((d) => (
          <span class="weekday" key={d}>
            {d}
          </span>
        ))}
        {Array.from({ length: Math.ceil((offset + length) / 7) * 7 }, (_, idx) => {
          const date = new Date(Date.UTC(year, m - 1, idx - offset + 1));
          const iso = toIso(date);
          const count = counts[iso];
          const label = iso + (count ? `，${count} 次发布` : "，未收录发布");
          return (
            <button
              key={iso}
              title={label}
              aria-label={label}
              disabled={!count}
              aria-pressed={selected === iso}
              class={`${iso.slice(0, 7) === month ? "" : "outside"} ${!selected && iso === latest ? "latest" : ""}`}
              onClick={() => {
                setMonth(iso.slice(0, 7));
                onSelect(selected === iso ? "" : iso);
              }}
            >
              {date.getUTCDate()}
            </button>
          );
        })}
      </div>
      <div class="calendar-foot">
        <span>有更新</span>
        <button
          onClick={() => {
            setMonth(latest.slice(0, 7));
            onSelect("");
          }}
        >
          回到最新
        </button>
      </div>
    </section>
  );
}
