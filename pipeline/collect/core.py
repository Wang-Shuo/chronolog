"""Core fetchers for official release sources (GitHub, RSS, Cursor, Windsurf, ChatGPT)
and the dispatcher that routes each catalog product to its feed parser."""

from __future__ import annotations

import os
import re
import time
from collections import Counter
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

import feedparser
import httpx

from pipeline.collect.common import (
    parse_date,
    release_id_for,
    utc_timestamp,
)


CHATGPT_DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%B %d %Y", "%b %d %Y")
CHATGPT_CODEX_ONLY_RE = re.compile(r"\bcodex\b", re.I)
MARKDOWN_LINK_RE = re.compile(r"!?\[([^\]]+)\]\([^)]*\)")
HTML_TAG_RE = re.compile(r"<[^>]+>")
GITHUB_LIST_CAP = 1000


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def source_summary_for(body: str, title: str, length: int = 320) -> str:
    text = MARKDOWN_LINK_RE.sub(r"\1", body)
    text = HTML_TAG_RE.sub(" ", text)
    candidates = []
    for raw in text.splitlines():
        line = re.sub(r"^(?:#{1,6}\s+|[-*]\s+|\d+[.)]\s+)", "", raw).strip()
        if line and line.casefold() not in {"changelog", "release notes", "what's new"}:
            candidates.append(line)
    summary = normalize_space(candidates[0] if candidates else title)
    if len(summary) <= length:
        return summary
    shortened = summary[: length + 1].rsplit(" ", 1)[0].rstrip(".,;: ")
    return f"{shortened}…"


def normalize_release(
    product: dict[str, Any],
    *,
    release_date: str,
    version: str,
    title: str,
    body: str,
    source_url: str,
    source_type: str,
    identity: str | None = None,
) -> dict[str, Any]:
    stable_identity = identity or version or title or source_url
    return {
        "release_id": release_id_for(product["name"], release_date, stable_identity),
        "product": product["name"],
        "product_name": product["display_name"],
        "date": release_date,
        "version": version or title or "release",
        "title": title or version or "Release",
        "body": body,
        "source_summary": source_summary_for(body, title or version or "Release"),
        "source_url": source_url,
        "source_type": source_type,
    }


def fetch_github_releases(
    product: dict[str, Any],
    limit: int | None,
) -> list[dict[str, Any]]:
    url = f"https://api.github.com/repos/{product['repo']}/releases"
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("CHRONOLOG_GITHUB_READ_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    releases: list[dict[str, Any]] = []
    page = 1
    page_size = int(product.get("github_page_size", 100))
    if not 1 <= page_size <= 100:
        raise ValueError("github_page_size must be between 1 and 100")
    tag_pattern = re.compile(product["tag_pattern"]) if product.get("tag_pattern") else None
    filtered = bool(tag_pattern) or not product.get("include_prereleases", True)
    per_page = page_size if (limit is None or filtered) else min(limit, page_size)

    while True:
        for attempt in range(3):
            try:
                response = httpx.get(
                    url,
                    timeout=30.0,
                    headers=headers,
                    params={"per_page": per_page, "page": page},
                    # Authenticated requests stay on the fixed API endpoint. A renamed
                    # repository must be corrected in the catalog, not followed with credentials.
                    follow_redirects=not bool(token),
                )
                break
            except httpx.TransportError:
                if attempt == 2:
                    raise
                time.sleep(2 * (attempt + 1))
        # The releases list API serves at most 1,000 items; deeper pages return 422.
        # That cap is the end of the available endpoint, not a failure.
        if getattr(response, "status_code", 200) == 422 and (page - 1) * per_page >= GITHUB_LIST_CAP:
            break
        response.raise_for_status()
        items = response.json()
        if not isinstance(items, list):
            raise ValueError(f"GitHub response for {product['name']} is not a release list")

        for item in items:
            # Authenticated API calls can include drafts. A product can also scope
            # its history to stable application tags, excluding SDKs and CI assets.
            if item.get("draft") or (item.get("prerelease") and not product.get("include_prereleases", True)):
                continue
            if tag_pattern and not tag_pattern.fullmatch(item.get("tag_name") or ""):
                continue
            published = item.get("published_at") or item.get("created_at")
            if not published:
                raise ValueError(f"GitHub release for {product['name']} is missing a date")
            release_date = parse_date(published).isoformat()
            version = item.get("tag_name") or item.get("name") or "release"
            title = item.get("name") or item.get("tag_name") or "Release"
            body = item.get("body") or ""
            source_url = item.get("html_url") or url
            releases.append(
                normalize_release(
                    product,
                    release_date=release_date,
                    version=version,
                    title=title,
                    body=body,
                    source_url=source_url,
                    source_type="github_releases",
                    identity=f"{version}|github:{item.get('id') or source_url}",
                )
            )
            if limit is not None and len(releases) >= limit:
                return releases

        if len(items) < per_page:
            break
        page += 1
    return releases


def parse_windsurf_changelog(product: dict[str, Any], markdown: str,
                            limit: int | None = None) -> list[dict[str, Any]]:
    """Read the official stable desktop changelog's version/date blocks.

    The Windsurf endpoint now redirects to Devin Desktop. Its official Markdown
    export keeps the same version anchors as the reader-facing HTML page.
    """
    headings = list(re.finditer(r"^\*\*(v\d+\.\d+\.\d+)\*\*\s*$", markdown, re.M))
    if not headings:
        raise ValueError("Windsurf changelog contained no version entries")
    releases = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(markdown)
        block = markdown[heading.end():end].strip()
        date_line, _, body = block.partition("\n")
        try:
            released = datetime.strptime(date_line.strip(), "%B %d, %Y").date().isoformat()
        except ValueError as exc:
            raise ValueError(f"Windsurf {heading[1]} is missing a valid publication date") from exc
        # Download widgets and the hosting footer are not product changes.
        body = re.split(r"^> \[accordion\] Download\b", body, maxsplit=1, flags=re.M)[0].strip()
        body = re.sub(r"^This documentation is built and hosted on .*", "", body, flags=re.M).strip()
        # The export uses bold section labels; give extraction real headings.
        body = re.sub(r"^\*\*([^\n]+)\*\*$", r"### \1", body, flags=re.M)
        if not body:
            raise ValueError(f"Windsurf {heading[1]} has no release notes")
        releases.append(normalize_release(
            product, release_date=released, version=heading[1], title=heading[1], body=body,
            source_url=f"{product['url']}#{heading[1].replace('.', '-')}",
            source_type="windsurf_changelog", identity=heading[1],
        ))
        releases[-1]["source_summary"] = source_summary_for(
            re.sub(r"^#{1,6}.*$", "", body, flags=re.M), heading[1])
    releases.sort(key=lambda release: (release["date"], release["release_id"]), reverse=True)
    return releases if limit is None else releases[:limit]


def fetch_windsurf_releases(product: dict[str, Any], limit: int | None) -> list[dict[str, Any]]:
    response = httpx.get(product["markdown_url"], timeout=30.0, follow_redirects=True)
    response.raise_for_status()
    return parse_windsurf_changelog(product, response.text, limit)


def fetch_rss_releases(
    product: dict[str, Any],
    limit: int | None,
) -> list[dict[str, Any]]:
    response = httpx.get(product["url"], timeout=30.0, follow_redirects=True)
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    if getattr(feed, "bozo", False):
        message = f"RSS parse failed for {product['name']}"
        bozo_exception = getattr(feed, "bozo_exception", None)
        if bozo_exception is not None:
            message = f"{message}: {bozo_exception}"
        raise ValueError(message)

    status = getattr(feed, "status", None)
    if status is not None and status >= 400:
        raise ValueError(f"RSS fetch failed for {product['name']}: HTTP {status}")

    releases = []
    entries = feed.entries if limit is None else feed.entries[:limit]
    for entry in entries:
        date_value = getattr(entry, "published", None) or getattr(entry, "updated", None)
        if not date_value:
            raise ValueError(f"RSS entry for {product['name']} is missing published/updated date")
        release_date = parse_date(date_value).isoformat()
        version = getattr(entry, "id", getattr(entry, "title", "release"))
        title = getattr(entry, "title", "Release")
        body = getattr(entry, "summary", "")
        source_url = getattr(entry, "link", product["url"])
        releases.append(
            normalize_release(
                product,
                release_date=release_date,
                version=version,
                title=title,
                body=body,
                source_url=source_url,
                source_type="blog_rss",
                identity=f"{version}|{source_url}",
            )
        )
    return releases


class CursorChangelogParser(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.releases: list[dict[str, str]] = []
        self.pagination_pages: set[int] = set()
        self.current: dict[str, Any] | None = None
        self.prose_depth = 0
        self.capturing_title = False
        self.capturing_label = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        href = values.get("href") or ""
        page_match = re.fullmatch(r"/changelog/page/(\d+)", urlsplit(href).path)
        if page_match:
            self.pagination_pages.add(int(page_match.group(1)))

        if tag == "article" and self.current is None:
            self.current = {
                "date": "",
                "version": "",
                "title_parts": [],
                "body_parts": [],
                "source_url": "",
            }
            return
        if self.current is None:
            return

        classes = set((values.get("class") or "").split())
        if tag == "time" and values.get("datetime"):
            self.current["date"] = str(values["datetime"])
        if (
            tag == "a"
            and href.startswith("/changelog/")
            and "/page/" not in href
            and not self.current["source_url"]
        ):
            self.current["source_url"] = urljoin(self.base_url, href)
        if tag == "h1":
            self.capturing_title = True
        if tag == "span" and "label" in classes:
            self.capturing_label = True
        if tag == "div" and "prose" in classes and self.prose_depth == 0:
            self.prose_depth = 1
        elif tag == "div" and self.prose_depth:
            self.prose_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self.current is None:
            return
        if self.prose_depth:
            if tag in {"p", "li", "h2", "h3", "h4"}:
                self.current["body_parts"].append("\n")
            if tag == "div":
                self.prose_depth -= 1
        if tag == "h1":
            self.capturing_title = False
        if tag == "span" and self.capturing_label:
            self.capturing_label = False
        if tag == "article":
            self._finish_article()

    def handle_data(self, data: str) -> None:
        if self.current is None:
            return
        if self.capturing_title:
            self.current["title_parts"].append(data)
        if self.capturing_label:
            self.current["version"] += data
        if self.prose_depth:
            self.current["body_parts"].append(data)

    def _finish_article(self) -> None:
        if self.current is None:
            return
        title = normalize_space("".join(self.current["title_parts"]))
        body = "\n".join(
            normalize_space(line)
            for line in "".join(self.current["body_parts"]).splitlines()
            if normalize_space(line)
        )
        if title and self.current["date"] and self.current["source_url"]:
            self.releases.append(
                {
                    "date": self.current["date"],
                    "version": normalize_space(self.current["version"]) or title,
                    "title": title,
                    "body": body,
                    "source_url": self.current["source_url"],
                }
            )
        self.current = None
        self.prose_depth = 0
        self.capturing_title = False
        self.capturing_label = False


def parse_cursor_changelog_page(
    product: dict[str, Any],
    html: str,
) -> tuple[list[dict[str, Any]], set[int]]:
    parser = CursorChangelogParser(product["url"])
    parser.feed(html)
    releases = []
    seen_urls: set[str] = set()
    for item in parser.releases:
        if item["source_url"] in seen_urls:
            continue
        seen_urls.add(item["source_url"])
        release_date = parse_date(item["date"]).isoformat()
        releases.append(
            normalize_release(
                product,
                release_date=release_date,
                version=item["version"],
                title=item["title"],
                body=item["body"],
                source_url=item["source_url"],
                source_type="cursor_changelog",
                identity=f"{item['version']}|{item['source_url']}",
            )
        )
    return releases, parser.pagination_pages


def fetch_cursor_releases(
    product: dict[str, Any],
    limit: int | None,
) -> list[dict[str, Any]]:
    releases: list[dict[str, Any]] = []
    seen_release_ids: set[str] = set()
    page = 1
    while True:
        page_url = product["url"] if page == 1 else urljoin(product["url"], f"/changelog/page/{page}")
        response = httpx.get(page_url, timeout=30.0, follow_redirects=True)
        response.raise_for_status()
        page_releases, pagination_pages = parse_cursor_changelog_page(product, response.text)
        if not page_releases:
            raise ValueError(f"Cursor changelog page {page} contained no release entries")
        for release in page_releases:
            if release["release_id"] in seen_release_ids:
                continue
            seen_release_ids.add(release["release_id"])
            releases.append(release)
            if limit is not None and len(releases) >= limit:
                return releases
        if page + 1 not in pagination_pages:
            break
        page += 1
    return releases


class ArticleBlockParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_article = False
        self.active: dict[str, Any] | None = None
        self.blocks: list[dict[str, str]] = []
        self.ignored_depth = 0

    # DOM void elements do not have an end tag and must not extend a skipped subtree.
    VOID_TAGS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
                 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "article" and not self.in_article:
            self.in_article = True
            return
        if not self.in_article:
            return
        if self.ignored_depth:
            if tag not in self.VOID_TAGS:
                self.ignored_depth += 1
            return
        # The Help Center injects this support widget inside <article>, after the
        # release body. Its h2 otherwise becomes a release on the final date.
        if 'ai-voice-help-contact' in (dict(attrs).get('class') or '').split():
            self.ignored_depth = 1
            return
        if self.active is not None:
            return
        if tag in {"h1", "h2", "h3", "h4", "p", "li"}:
            values = dict(attrs)
            self.active = {"tag": tag, "id": values.get("id") or "", "parts": []}

    def handle_endtag(self, tag: str) -> None:
        if not self.in_article:
            return
        if self.ignored_depth:
            if tag not in self.VOID_TAGS:
                self.ignored_depth -= 1
            return
        if self.active is not None and tag == self.active["tag"]:
            text = normalize_space("".join(self.active["parts"]))
            if text:
                self.blocks.append(
                    {
                        "tag": self.active["tag"],
                        "id": self.active["id"],
                        "text": text,
                    }
                )
            self.active = None
        if tag == "article":
            self.in_article = False

    def handle_data(self, data: str) -> None:
        if self.active is not None and not self.ignored_depth:
            self.active["parts"].append(data)


def parse_chatgpt_date(value: str) -> str | None:
    normalized = normalize_space(value)
    for date_format in CHATGPT_DATE_FORMATS:
        try:
            return datetime.strptime(normalized, date_format).date().isoformat()
        except ValueError:
            continue
    return None


def entry_body(blocks: list[dict[str, str]]) -> str:
    lines = []
    for block in blocks:
        if block["tag"] in {"h3", "h4"}:
            level = 3 if block["tag"] == "h3" else 4
            lines.append(f"{'#' * level} {block['text']}")
        elif block["tag"] == "li":
            lines.append(f"- {block['text']}")
        elif block["tag"] == "p":
            lines.append(block["text"])
    return "\n".join(lines)


def dated_chatgpt_entries(
    release_date: str,
    blocks: list[dict[str, str]],
) -> list[dict[str, str]]:
    heading_level = next(
        (level for level in (2, 3, 4) if any(block["tag"] == f"h{level}" for block in blocks)),
        None,
    )
    if heading_level is None:
        body = entry_body(blocks)
        if not body:
            return []
        first_sentence = re.split(r"(?<=[.!?])\s+", normalize_space(body), maxsplit=1)[0]
        return [
            {
                "date": release_date,
                "title": first_sentence[:120].rstrip() or "ChatGPT update",
                "anchor": "",
                "body": body,
            }
        ]

    marker = f"h{heading_level}"
    entries: list[dict[str, str]] = []
    preamble: list[dict[str, str]] = []
    current_heading: dict[str, str] | None = None
    current_blocks: list[dict[str, str]] = []
    for block in blocks:
        if block["tag"] == marker:
            if current_heading is not None:
                entries.append(
                    {
                        "date": release_date,
                        "title": current_heading["text"],
                        "anchor": current_heading["id"],
                        "body": entry_body(current_blocks),
                    }
                )
            current_heading = block
            current_blocks = preamble
            preamble = []
        elif current_heading is None:
            preamble.append(block)
        else:
            current_blocks.append(block)
    if current_heading is not None:
        entries.append(
            {
                "date": release_date,
                "title": current_heading["text"],
                "anchor": current_heading["id"],
                "body": entry_body(current_blocks),
            }
        )
    return [entry for entry in entries if entry["title"] and entry["body"]]


def is_chatgpt_entry(title: str) -> bool:
    normalized = title.casefold()
    return "chatgpt" in normalized or not CHATGPT_CODEX_ONLY_RE.search(title)


def parse_chatgpt_changelog(
    product: dict[str, Any],
    html: str,
    limit: int | None,
) -> list[dict[str, Any]]:
    parser = ArticleBlockParser()
    parser.feed(html)
    sections: list[tuple[str, list[dict[str, str]]]] = []
    current_date: str | None = None
    current_blocks: list[dict[str, str]] = []
    for block in parser.blocks:
        parsed_date = parse_chatgpt_date(block["text"]) if block["tag"] == "h1" else None
        if parsed_date:
            if current_date is not None:
                sections.append((current_date, current_blocks))
            current_date = parsed_date
            current_blocks = []
        elif current_date is not None:
            current_blocks.append(block)
    if current_date is not None:
        sections.append((current_date, current_blocks))

    raw_entries = [
        entry
        for release_date, blocks in sections
        for entry in dated_chatgpt_entries(release_date, blocks)
        if is_chatgpt_entry(entry["title"])
    ]
    raw_entries.sort(key=lambda entry: entry["date"], reverse=True)
    if limit is not None:
        raw_entries = raw_entries[:limit]

    occurrence_counts: Counter[tuple[str, str]] = Counter()
    releases = []
    for entry in raw_entries:
        key = (entry["date"], normalize_space(entry["title"]).casefold())
        occurrence_counts[key] += 1
        occurrence = occurrence_counts[key]
        identity = entry["title"] if occurrence == 1 else f"{entry['title']}|{occurrence}"
        anchor = f"#{entry['anchor']}" if entry["anchor"] else ""
        releases.append(
            normalize_release(
                product,
                release_date=entry["date"],
                version=entry["title"],
                title=entry["title"],
                body=entry["body"],
                source_url=f"{product['url']}{anchor}",
                source_type="chatgpt_changelog",
                identity=identity,
            )
        )
    return releases


def fetch_chatgpt_releases(
    product: dict[str, Any],
    limit: int | None,
    snapshot_path: Path | None = None,
) -> list[dict[str, Any]]:
    if snapshot_path is not None:
        html = snapshot_path.read_text(encoding="utf-8")
    else:
        response = httpx.get(
            product["url"],
            timeout=60.0,
            follow_redirects=True,
            headers={
                "Accept": "text/html,application/xhtml+xml",
                "User-Agent": "ChronoLog/0.1 (+official-release-archive)",
            },
        )
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 403:
                raise RuntimeError(
                    "ChatGPT Help Center blocked automated access; provide a browser-rendered "
                    "snapshot with --snapshot chatgpt=/path/to/page.html"
                ) from exc
            raise
        html = response.text
    releases = parse_chatgpt_changelog(product, html, limit)
    if not releases:
        raise ValueError("ChatGPT changelog contained no dated release entries")
    return releases


def source_result(
    product: str, releases: list[dict[str, Any]], *, complete: bool,
    coverage: str, error: str | None = None,
) -> dict[str, Any]:
    dates = sorted(r["date"] for r in releases)
    return {
        "product": product, "status": "failed" if error else "success",
        "collected_at": utc_timestamp(), "complete": complete and not error,
        "coverage": coverage, "count": len(releases),
        "earliest": dates[0] if dates else None,
        "latest": dates[-1] if dates else None, "error": error,
    }


def fetch_product(
    product: dict[str, Any], limit: int | None, snapshot_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Fetch one product's releases with the parser named by its ``feed_type``."""
    feed_type = product["feed_type"]
    if feed_type == "github_releases":
        return fetch_github_releases(product, limit)
    if feed_type == "blog_rss":
        return fetch_rss_releases(product, limit)
    if feed_type == "cursor_changelog":
        return fetch_cursor_releases(product, limit)
    if feed_type == "windsurf_changelog":
        return fetch_windsurf_releases(product, limit)
    if feed_type == "chatgpt_changelog":
        return fetch_chatgpt_releases(product, limit, snapshot_path=snapshot_path)
    from pipeline.collect.additional_feeds import FEED_TYPES as ADDITIONAL_FEEDS, fetch_additional_releases
    from pipeline.collect.extended_feeds import FEED_TYPES as EXTENDED_FEEDS, fetch_extended_releases
    from pipeline.collect.product_feeds import FEED_TYPES as PRODUCT_FEEDS, fetch_product_releases
    from pipeline.collect.trending_feeds import FEED_TYPES as TRENDING_FEEDS, fetch_trending_releases
    if feed_type in ADDITIONAL_FEEDS:
        return fetch_additional_releases(product, limit)
    if feed_type in EXTENDED_FEEDS:
        return fetch_extended_releases(product, limit)
    if feed_type in TRENDING_FEEDS:
        return fetch_trending_releases(product, limit)
    if feed_type in PRODUCT_FEEDS:
        return fetch_product_releases(product, limit)
    raise ValueError(f"unsupported feed_type: {feed_type}")


def collect_live(
    products: list[dict[str, Any]],
    limit: int | None,
    *,
    full: bool = False,
    snapshot_paths: dict[str, Path] | None = None,
) -> dict[str, Any]:
    """Collect every product in ``products`` and return releases plus per-source results.

    ``products`` are legacy-shaped feed configs (``name``, ``display_name``,
    ``feed_type`` and parser options); see ``pipeline.collect.catalog``. A failure
    in one source is recorded in ``errors`` and does not stop the others.
    """
    releases: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    results: list[dict[str, Any]] = []
    snapshots = snapshot_paths or {}
    for product in products:
        coverage = "feed-window" if product["feed_type"] == "blog_rss" else "available-endpoint"
        complete = full and limit is None and coverage != "feed-window"
        snapshot = snapshots.get(product["name"].casefold())
        try:
            product_releases = fetch_product(product, limit, snapshot)
            release_ids = [release["release_id"] for release in product_releases]
            if len(release_ids) != len(set(release_ids)):
                raise ValueError(f"duplicate release_id for {product['name']}")
            if not product_releases:
                raise ValueError("unexpected empty source response; completeness cannot be established")
            releases.extend(product_releases)
            result = source_result(product["name"], product_releases, complete=complete,
                                   coverage=coverage)
            result["url"] = product.get("url") or f"https://api.github.com/repos/{product.get('repo')}/releases"
            result["acquisition"] = "browser-snapshot" if snapshot else "http"
            if snapshot:
                result["snapshot"] = str(snapshot)
                result["snapshot_mtime"] = datetime.fromtimestamp(
                    snapshot.stat().st_mtime).astimezone().isoformat()
            results.append(result)
        except Exception as exc:  # one failed source must not block the others
            errors.append({"product": product["name"], "error": str(exc)})
            results.append(source_result(product["name"], [], complete=False,
                                         coverage=coverage, error=str(exc)))
    return {
        "releases": sorted(releases, key=lambda item: (item["date"], item["product"], item["release_id"])),
        "errors": errors,
        "mode": "full" if full else "incremental",
        "sources": results,
    }
