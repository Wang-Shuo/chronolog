"""Render a ChronoLog weekly issue for email and deliver via Buttondown API v1."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.collect.common import read_yaml
from pipeline.llm import load_dotenv
from pipeline.process import store as change_store
from pipeline.process.extract import CAPABILITIES_PATH
from pipeline.weekly import WEEKLY_DIR, parse_weekly_markdown

BUTTONDOWN_API_BASE = "https://api.buttondown.com/v1"
SITE_BASE_URL = "https://wang-shuo.github.io/chronolog"
PLACEHOLDER_MARKERS = ("待人工撰写编者按", "编者按待人工补写")


class ButtondownError(RuntimeError):
    """Raised on Buttondown configuration, safety gate, or API errors."""


@dataclass(frozen=True)
class RenderedEmail:
    week: str
    issue_number: int
    subject: str
    body: str
    web_url: str
    item_count: int
    has_placeholder: bool


def _strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).strip()


def _format_range(start: str, end: str) -> str:
    if start[:4] == end[:4]:
        return f"{start} — {end[5:]}"
    return f"{start} — {end}"


def render_weekly_email(
    week_path: Path,
    *,
    site_base_url: str = SITE_BASE_URL,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
    changes_dir: Path = change_store.CHANGES_DIR,
) -> RenderedEmail:
    """Resolve ``content/weekly/<week>.md`` against ``data/`` and render email Markdown."""
    meta, raw_body = parse_weekly_markdown(week_path)
    week = str(meta["week"])
    issue_num = int(meta["issue_number"])
    published = str(meta["published"])
    date_range = meta["range"]
    headline = str(meta["headline"]).strip()
    lede = str(meta["lede"]).strip()
    editorial_title = str(meta.get("editorial_title") or "编者按").strip()
    editorial_author = str(meta.get("editorial_author") or "王硕").strip()
    items = meta.get("items") or []

    products_by_id = {p.id: p for p in catalog.load_catalog(catalog_path)}
    cap_data = read_yaml(capabilities_path) or {}
    caps_by_id = {c["id"]: c for c in cap_data.get("capabilities", [])}

    changes_by_id: dict[str, dict[str, Any]] = {}
    releases_by_id: dict[str, dict[str, Any]] = {}
    for pid in products_by_id:
        for ch in change_store.read_changes(pid, changes_dir):
            changes_by_id[ch["id"]] = ch
        for rel in release_store.read_releases(pid, releases_dir):
            releases_by_id[rel["id"]] = rel

    base = site_base_url.rstrip("/")
    web_url = f"{base}/weekly/{week}"
    matrix_url = f"{base}/capabilities"
    rss_url = f"{base}/rss.xml"
    has_placeholder = any(marker in raw_body for marker in PLACEHOLDER_MARKERS)
    clean_editorial = _strip_html_comments(raw_body)

    subject = f"ChronoLog 第 {issue_num} 期：{headline}"
    lines = [
        f"**ChronoLog 第 {issue_num} 期** · {_format_range(str(date_range[0]), str(date_range[1]))} · {published} 出版",
        "",
        f"# {headline}",
        "",
        lede,
        "",
        "*说明：以下事实部分仅陈述官方公告，日期均为官方公告日期，不代表实际上线日期，也不表示产品间存在因果关系。*",
        "",
        "---",
        "",
        "## 本周要点",
        "",
    ]

    for idx, entry in enumerate(items, 1):
        cid = str(entry["change_id"])
        ch = changes_by_id.get(cid)
        if ch is None:
            raise ButtondownError(f"{week_path}: unknown change_id {cid!r}")
        prod = products_by_id[ch["product"]]
        rel = releases_by_id.get(ch["release_id"], {})
        rel_url = rel.get("url", "")
        rel_ver = rel.get("version") or "官方公告"
        archive_url = f"{base}/releases/{ch['release_id']}#{ch['id']}"
        cap_names = [caps_by_id[c]["name"] for c in (ch.get("capabilities") or []) if c in caps_by_id]
        meta_parts = [f"**{prod.name}**", ch["date"], *cap_names]
        quote = " ".join((ch.get("quote") or "").split())
        if len(quote) > 220:
            quote = quote[:220].rstrip() + "…"

        lines.append(f"### {idx}. {ch['title']}")
        lines.append(" · ".join(meta_parts))
        note = str(entry.get("note") or "").strip()
        if note:
            lines.append("")
            lines.append(note)
        lines.append("")
        lines.append(f"> {quote}")
        src_links = [f"[{prod.name} {rel_ver}]({rel_url})" if rel_url else f"{prod.name} {rel_ver}"]
        src_links.append(f"[归档锚点]({archive_url})")
        lines.append(f"— {' · '.join(src_links)}")
        lines.append("")

    if clean_editorial:
        lines.extend(
            [
                "---",
                "",
                f"## 编者按：{editorial_title}",
                "",
                "*以下为个人观点，不属于事实记录。*",
                "",
                clean_editorial,
                "",
                f"—— {editorial_author}",
                "",
            ]
        )

    lines.extend(
        [
            "---",
            "",
            f"网页完整版（含交互式扩散图与能力预览）：{web_url}",
            f"完整 60×22 能力矩阵：{matrix_url} · RSS：{rss_url}",
            "",
        ]
    )

    return RenderedEmail(
        week=week,
        issue_number=issue_num,
        subject=subject,
        body="\n".join(lines),
        web_url=web_url,
        item_count=len(items),
        has_placeholder=has_placeholder,
    )


def _api_request(
    method: str,
    path: str,
    *,
    api_key: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    url = f"{BUTTONDOWN_API_BASE}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "ChronoLog/2.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise ButtondownError(f"Buttondown HTTP {exc.code} on {method} {path}: {body[:300]}") from exc
    except urllib.error.URLError as exc:
        raise ButtondownError(f"Buttondown network error on {method} {path}: {exc}") from exc


def deliver_weekly_email(
    week_id: str,
    *,
    mode: str = "draft",
    test_email: str | None = None,
    dry_run: bool = False,
    weekly_dir: Path = WEEKLY_DIR,
    api_requester: Any = _api_request,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
    changes_dir: Path = change_store.CHANGES_DIR,
) -> dict[str, Any]:
    """Deliver a rendered weekly edition to Buttondown in ``draft``, ``test``, or ``send`` mode.

    Safety guardrails:
    - ``test`` mode sends ONLY to ``test_email`` (or ``BUTTONDOWN_TEST_EMAIL``), ideal for M5 beta.
    - ``send`` mode refuses to run unless ``CHRONOLOG_ALLOW_PUBLIC_SEND=1`` is explicitly set.
    - Refuses real delivery if the issue still contains an unedited editorial TODO placeholder.
    """
    load_dotenv()
    if mode not in ("draft", "test", "send"):
        raise ButtondownError(f"Unsupported mode {mode!r}; expected 'draft', 'test', or 'send'")

    week_path = weekly_dir / f"{week_id}.md"
    if not week_path.exists():
        raise ButtondownError(f"Weekly edition not found: {week_path}")

    rendered = render_weekly_email(
        week_path,
        catalog_path=catalog_path,
        capabilities_path=capabilities_path,
        releases_dir=releases_dir,
        changes_dir=changes_dir,
    )

    if dry_run:
        return {
            "dry_run": True,
            "mode": mode,
            "week": rendered.week,
            "issue_number": rendered.issue_number,
            "subject": rendered.subject,
            "web_url": rendered.web_url,
            "item_count": rendered.item_count,
            "has_placeholder": rendered.has_placeholder,
            "body_chars": len(rendered.body),
            "body": rendered.body,
        }

    if rendered.has_placeholder:
        raise ButtondownError(
            f"{week_path} still contains an unedited editorial placeholder; finish the editorial commentary before delivery."
        )

    if mode == "send" and os.environ.get("CHRONOLOG_ALLOW_PUBLIC_SEND") != "1":
        raise ButtondownError(
            "Public subscriber send is locked during M5 beta. Set CHRONOLOG_ALLOW_PUBLIC_SEND=1 explicitly for M6 public delivery."
        )

    api_key = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    if not api_key:
        raise ButtondownError("BUTTONDOWN_API_KEY is not set.")

    recipient = (test_email or os.environ.get("BUTTONDOWN_TEST_EMAIL") or "").strip()
    if mode == "test" and not recipient:
        raise ButtondownError("mode='test' requires --to or BUTTONDOWN_TEST_EMAIL.")

    # Check for an existing draft for this week to stay idempotent.
    existing_id: str | None = None
    existing_list = api_requester("GET", "/emails?status=draft", api_key=api_key)
    for row in existing_list.get("results") or []:
        meta = row.get("metadata") or {}
        if meta.get("chronolog_week") == rendered.week:
            existing_id = str(row["id"])
            break

    payload = {
        "subject": rendered.subject,
        "body": rendered.body,
        "status": "about_to_send" if mode == "send" else "draft",
        "metadata": {
            "chronolog_week": rendered.week,
            "issue_number": str(rendered.issue_number),
            "web_url": rendered.web_url,
        },
    }

    if existing_id and mode != "send":
        email_obj = api_requester("PATCH", f"/emails/{existing_id}", api_key=api_key, payload=payload)
        email_id = str(email_obj.get("id") or existing_id)
        action = "updated_draft"
    else:
        email_obj = api_requester("POST", "/emails", api_key=api_key, payload=payload)
        email_id = str(email_obj.get("id") or "")
        action = "sent_public" if mode == "send" else "created_draft"

    if mode == "test":
        api_requester(
            "POST",
            f"/emails/{email_id}/send-draft",
            api_key=api_key,
            payload={"recipients": [recipient]},
        )
        action = "sent_test_draft"

    return {
        "dry_run": False,
        "mode": mode,
        "action": action,
        "email_id": email_id,
        "recipient": recipient if mode == "test" else None,
        "week": rendered.week,
        "issue_number": rendered.issue_number,
        "subject": rendered.subject,
    }
