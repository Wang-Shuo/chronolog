"""Official dated histories for agent products (Google Antigravity, OpenCode).

Archives are scoped by the catalog, not by a guessed launch date. Pagination must
terminate explicitly; a missing page or changed schema fails the entire source.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import re
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Tag

from pipeline.collect.product_feeds import (
    body_from_blocks, clean_markdown, dated, get_text, html_blocks, ordered, plain, release,
)

FEED_TYPES = {"antigravity_changelog", "opencode_changelog"}


def publication_date(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing publication date")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        result = dated(value)
        if result:
            return result
        for fmt in ("%d %b %Y", "%d %B %Y"):
            try:
                return datetime.strptime(value.replace("Sept ", "Sep "), fmt).date().isoformat()
            except ValueError:
                pass
    raise ValueError(f"Invalid publication date: {value}")


def official_url(base: str, href: str) -> str:
    url = urljoin(base, href)
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != urlsplit(base).netloc:
        raise ValueError("Archive link points outside the official host")
    return url


def _antigravity_details(base: str, surface: str) -> dict:
    """The official changelog loads a single details index per product surface."""
    url = official_url(base, f"/api/changelog-details/{surface}.json")
    payload = json.loads(get_text(url))
    if (not isinstance(payload, dict) or payload.get("schemaVersion") != 1
            or payload.get("product") != surface or not isinstance(payload.get("releases"), dict)):
        raise ValueError(f"Invalid Antigravity details index for {surface}")
    return payload["releases"]


def _fill_antigravity_section(soup: BeautifulSoup, section: Tag, surface: str,
                              version: str, releases: dict) -> None:
    title = section.get("data-item-title")
    count = section.select_one("summary .rn-count")
    expected = re.fullmatch(r"\((\d+)\)", plain(count)) if count else None
    entry = releases.get(version)
    items = entry.get(title) if isinstance(entry, dict) else None
    if (section.get("data-product") != surface or section.get("data-version") != version
            or not title or not expected or not isinstance(items, list)
            or not items or len(items) != int(expected[1])):
        raise ValueError(f"Incomplete Antigravity details for {surface} {version} {title}")
    notes = soup.new_tag("ul")
    for item in items:
        text = plain(BeautifulSoup(item, "html.parser")) if isinstance(item, str) else ""
        if not text:
            raise ValueError(f"Empty Antigravity detail for {surface} {version} {title}")
        note = soup.new_tag("li")
        note.string = text
        notes.append(note)
    for previous in section.select("ul"):
        previous.decompose()
    section.append(notes)


def parse_antigravity(product: dict, html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    releases = []
    details = {}
    surfaces = product["surfaces"]
    for article in soup.select("article.release-entry"):
        identity = article.get("id", "")
        surface = next((s for s in surfaces if identity.startswith(f"rel-{s}-")
                        and not identity.startswith(f"rel-{s}-model-")), None)
        if surface is None:
            continue
        time, version = article.find("time"), article.select_one(".rn-version-tag[href]")
        card = article.select_one(".rn-card")
        if time is None or version is None or card is None:
            raise ValueError("Antigravity version is missing its date, permalink or notes")
        headline = card.select_one(".rn-headline")
        title = f"{surface.upper()} {plain(version)}"
        if headline:
            title += " — " + plain(headline)
        for section in card.select('details[data-details-lazy="true"]'):
            if surface not in details:
                details[surface] = _antigravity_details(product["url"], surface)
            _fill_antigravity_section(soup, section, surface, plain(version).removeprefix("v"),
                                      details[surface])
        for summary in card.select("details > summary"):
            heading = soup.new_tag("h3")
            heading.string = summary.parent.get("data-item-title") or plain(summary)
            summary.replace_with(heading)
        item = release(product, publication_date(plain(time)),
                       body_from_blocks(html_blocks(card)),
                       official_url(product["url"], version["href"]), title, identity)
        item["version"] = f"{surface}/{plain(version)}"
        releases.append(item)
    # A removed/renamed surface must not silently reconcile away its history.
    if any(not any(r["version"].startswith(s + "/") for r in releases) for s in surfaces):
        raise ValueError("Antigravity is missing a configured product surface")
    return ordered(releases, None)


def parse_opencode(product: dict, html: str) -> tuple[list[dict], str | None]:
    soup = BeautifulSoup(html, "html.parser")
    releases = []
    for body in soup.select('[data-component="changelog-entry"]'):
        row = body.find_parent("li")
        time, version = row.find("time") if row else None, row.select_one('[data-slot="version"][href]') if row else None
        if time is None or version is None or not row.get("id"):
            raise ValueError("OpenCode entry is missing its publication date or version")
        for refs in body.select('[data-slot="refs"], [data-slot="copied"]'):
            refs.decompose()
        for heading in body.find_all(["h2", "h3", "h4"]):
            # Disclosure headings include a visual count ("Improvements 14").
            # Keep the generic section name so it cannot become a feature title.
            label = re.fullmatch(r"(Improvements|Fixes|Breaking changes)\s+\d+", plain(heading), re.I)
            if label:
                heading.clear()
                heading.string = label[1]
        item = release(product, publication_date(time.get("datetime", "")),
                       body_from_blocks(html_blocks(body)),
                       official_url(product["url"], version["href"]), plain(version), row["id"])
        item["version"] = plain(version)
        releases.append(item)
    older = [a for a in soup.select("a[href]") if plain(a).startswith("Older updates")]
    if len(older) > 1:
        raise ValueError("OpenCode has ambiguous archive pagination")
    next_url = official_url(product["url"], older[0]["href"]) if older else None
    if next_url and not re.fullmatch(r"/changelog\?page=\d+", urlsplit(next_url).path + "?" + urlsplit(next_url).query):
        raise ValueError("OpenCode archive has an unexpected pagination URL")
    return ordered(releases, None), next_url


def opencode_version_body(markdown: str, source_url: str) -> str:
    """Full notes from a version page's Markdown twin, minus its title and date line."""
    text = clean_markdown(markdown, source_url)
    lines = text.splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("# ")
                     or re.fullmatch(r"\d{4}-\d{2}-\d{2} · \S+", lines[0].strip())):
        lines.pop(0)
    return "\n".join(lines).strip()


def fetch_opencode(product: dict, limit: int | None) -> list[dict]:
    """Walk the paginated listing for versions and dates, then read each version page.

    Since late 2026 the listing shows shortened entries; the per-version Markdown
    page (``/changelog/vX.Y.Z.md``) carries the complete notes.
    """
    url, seen, releases = product["url"], set(), []
    while url:
        if url in seen or len(seen) >= 1000:
            raise ValueError("OpenCode archive pagination did not terminate")
        seen.add(url)
        entries, url = parse_opencode(product, get_text(url))
        releases.extend(entries)
        if limit is not None and len(releases) >= limit:
            break
    releases = ordered(releases, limit)

    def complete(item: dict) -> dict:
        body = opencode_version_body(get_text(item["source_url"] + ".md"), item["source_url"])
        if body:
            item["body"] = body
        return item

    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(complete, releases))


def fetch_trending_releases(product: dict, limit: int | None) -> list[dict]:
    kind = product["feed_type"]
    if kind == "antigravity_changelog":
        return ordered(parse_antigravity(product, get_text(product["url"])), limit)
    if kind == "opencode_changelog":
        return fetch_opencode(product, limit)
    raise ValueError(f"Unsupported trending product feed: {kind}")
