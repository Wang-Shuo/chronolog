"""Shared HTML/Markdown helpers and the assistant-app changelogs (Gemini, Claude).

Only the configured first-party endpoints are fetched. A changed format, missing
date or failed archive entry fails the source rather than publishing a partial
history as a successful full backfill.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import re
import time
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag
import httpx

from pipeline.collect.core import normalize_release, normalize_space, source_summary_for

FEED_TYPES = {"gemini_changelog", "claude_com_changelog"}
DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%Y.%m.%d", "%Y-%m-%d")

INVISIBLE = re.compile(r"[\u200b-\u200d\ufeff]")


def dated(value: str) -> str | None:
    value = INVISIBLE.sub("", value).strip().removeprefix("Date: ")
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def get_text(url: str) -> str:
    """GET with three attempts for transient transport errors (resets, TLS EOF, timeouts)."""
    for attempt in range(3):
        try:
            response = httpx.get(url, timeout=45.0, follow_redirects=True)
            break
        except httpx.TransportError:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    response.raise_for_status()
    return response.text


def plain(node: Tag) -> str:
    return normalize_space(INVISIBLE.sub("", node.get_text(" ", strip=True)))


def html_blocks(root: Tag) -> list[dict]:
    for ignored in root.select("script, style, nav, footer, button, svg, pre, table, .hash-link"):
        ignored.decompose()
    blocks = []
    contained_list_items = {id(item) for item in root.find_all("li")} | ({id(root)} if root.name == "li" else set())
    for node in root.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
        # A list item already contains its paragraphs; child list items are kept
        # separately so nested lists don't duplicate their parent text.
        if node.name == "p" and id(node.find_parent("li")) in contained_list_items:
            continue
        if node.name == "li":
            clone = BeautifulSoup(str(node), "html.parser").li
            for nested in clone.find_all(["ul", "ol"]):
                nested.decompose()
            text = plain(clone)
        else:
            text = plain(node)
        if not text:
            continue
        bold = node.find(["b", "strong"], recursive=False)
        blocks.append({"tag": node.name, "id": node.get("id", ""), "text": text,
                       "bold_heading": bool(bold and plain(bold) == text)})
    return blocks


def body_from_blocks(blocks: list[dict], *, bold_headings: bool = False) -> str:
    lines = []
    for block in blocks:
        text, tag = block["text"], block["tag"]
        if text.startswith("Note: Refer to our docs for historical release notes"):
            continue
        if tag in {"h1", "h2", "h3", "h4"} or (bold_headings and block["bold_heading"]):
            lines.append("### " + text)
        elif tag == "li":
            lines.append("- " + text)
        else:
            lines.append(text)
    return "\n\n".join(lines).strip()


def release(product: dict, date: str, body: str, source_url: str,
            title: str | None = None, identity: str | None = None) -> dict:
    # A body needs real words: three Latin letters or two CJK characters.
    if not body.strip() or not re.search(r"[A-Za-z]{3}|[\u4e00-\u9fff]{2}", body):
        raise ValueError(f"{product['name']} {date} has no release notes")
    title = title or f"{product['display_name']} updates — {date}"
    result = normalize_release(product, release_date=date, version=date, title=title,
                               body=body, source_url=source_url,
                               source_type=product["feed_type"], identity=identity or date)
    result["source_summary"] = source_summary_for(re.sub(r"^#{1,6}.*$", "", body, flags=re.M), title)
    return result


def ordered(releases: list[dict], limit: int | None) -> list[dict]:
    if not releases:
        raise ValueError("Official changelog contained no dated release entries")
    ids = [item["release_id"] for item in releases]
    if len(ids) != len(set(ids)):
        raise ValueError("Official changelog contained duplicate dated identities")
    releases.sort(key=lambda item: (item["date"], item["release_id"]), reverse=True)
    return releases if limit is None else releases[:limit]


def parse_gemini(product: dict, html: str, limit: int | None = None) -> list[dict]:
    """Gemini Apps release notes: ``<h2>`` date headings inside ``<main>``."""
    root = BeautifulSoup(html, "html.parser").find("main")
    if root is None:
        raise ValueError(f"{product['name']} changelog article is missing")
    sections, current = [], None
    for block in html_blocks(root):
        date = dated(block["text"]) if block["tag"] == "h2" else None
        if date:
            current = {"date": date, "anchor": block["id"], "blocks": []}
            sections.append(current)
        elif block["tag"] == "h2" and (block["text"].startswith("Date:")
                                       or re.match(r"^\d{4}[.-]", block["text"])):
            raise ValueError(f"{product['name']} has an invalid publication date: {block['text']}")
        elif current is not None:
            current["blocks"].append(block)
    releases = []
    for section in sections:
        anchor = "#" + section["anchor"] if section["anchor"] else ""
        releases.append(release(product, section["date"], body_from_blocks(section["blocks"]),
                                product["url"] + anchor))
    return ordered(releases, limit)


def clean_markdown(text: str, source_url: str) -> str:
    # Hosting directives, UI widgets and code examples aren't release claims.
    text = re.sub(r"```[^\n]*\n.*?```", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<(CardGroup|Card|Frame|Video|YoutubeEmbed)\b[^>]*>.*?</\1>", "", text, flags=re.S)
    text = re.sub(r"<(?:img|YoutubeEmbed|Image|Video)\b[^>]*/?>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if (stripped.startswith((">", "import ", "export ", "This documentation is built and hosted"))
                or re.fullmatch(r"[-*] \[[^\]]+\]\(#[^)]*\)", stripped)):
            continue
        # Markdown relative links must stay on the first-party documentation site.
        line = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)",
                      lambda m: f"[{m[1]}]({urljoin(source_url, m[2])})", line)
        lines.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def claude_listing(product: dict, html: str, page: int = 1) -> tuple[list[dict], bool]:
    """Articles on one page of claude.com/changelog, and whether an older page exists."""
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for article in soup.select("article[data-post]"):
        link = article.select_one("h2 a[href]")
        when = article.select_one('[class*="__postDate"]')
        date = dated(plain(when)) if when else None
        if link is None or date is None:
            raise ValueError("Claude changelog post is missing its link or date")
        tags = {plain(tag) for tag in article.select('a[class*="__tag"]')}
        more = article.select_one('[class*="__tags"] button') is not None
        items.append({"url": urljoin(product["url"], link["href"]), "date": date,
                      "title": plain(link), "tags": tags, "more_tags": more})
    pages = [int(m) for m in re.findall(r'href="/changelog\?page=(\d+)"', html)]
    return items, bool(pages) and max(pages) > page


def parse_claude_entry(product: dict, item: dict, html: str) -> dict | None:
    """One claude.com changelog post; ``None`` when its Product tags exclude this product."""
    soup = BeautifulSoup(html, "html.parser")
    products = set()
    for group in soup.select('dl[class*="__meta"] > div'):
        label = group.find("dt")
        if label and plain(label) == "Product":
            products = {plain(tag) for tag in group.select("a")}
    if not products:
        raise ValueError(f"Claude changelog post has no Product tags: {item['url']}")
    if product["product_tag"] not in products:
        return None
    title = soup.select_one('h1[class*="__postTitle"]')
    lead = soup.select_one('[class*="__postLead"]')
    entry = soup.select_one('article[class*="__entry"]')
    parts = [plain(lead)] if lead else []
    if entry is not None:
        parts.append(body_from_blocks(html_blocks(entry)))
    slug = item["url"].rstrip("/").rsplit("/", 1)[-1]
    row = release(product, item["date"], "\n\n".join(p for p in parts if p),
                  item["url"], plain(title) if title else item["title"], slug)
    row["version"] = slug
    return row


def fetch_claude_com(product: dict, limit: int | None) -> list[dict]:
    """Traverse claude.com/changelog and keep posts whose Product tags include ``product_tag``.

    The product filter does not paginate, so the unfiltered pages are walked and
    each candidate post is read for its full Product tag list and text.
    """
    items, page = [], 1
    while True:
        url = product["url"] if page == 1 else f"{product['url']}?page={page}"
        found, has_older = claude_listing(product, get_text(url), page)
        items.extend(found)
        if not has_older or page >= 200:
            break
        page += 1
    tag = product["product_tag"]
    candidates = [i for i in items if tag in i["tags"] or i["more_tags"]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for r in pool.map(lambda i: parse_claude_entry(product, i, get_text(i["url"])),
                                    candidates) if r]
    return ordered(rows, limit)


def fetch_product_releases(product: dict, limit: int | None) -> list[dict]:
    kind = product["feed_type"]
    if kind == "claude_com_changelog":
        return fetch_claude_com(product, limit)
    if kind == "gemini_changelog":
        return parse_gemini(product, get_text(product["url"]), limit)
    raise ValueError(f"Unsupported official product feed: {kind}")
