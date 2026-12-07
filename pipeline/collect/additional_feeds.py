"""Dated Markdown annual archive collector for Devin.

Year boundaries and recent-overview coverage are part of the source contract.
An incomplete or lagging archive fails rather than authorizing reconciliation.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import re
from urllib.parse import urlsplit

from pipeline.collect.product_feeds import clean_markdown, get_text, ordered, release
from pipeline.collect.trending_feeds import official_url, publication_date

FEED_TYPES = {"devin_changelog"}


MONTHS = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"


DATE_BOUNDARY = re.compile(r"^\*\*(" + MONTHS + r"[^*\n]*)\*\*[ \t]*$", re.M)


def parse_dated_markdown(product: dict, markdown: str, url: str, year: str | None = None) -> list[dict]:
    # The overview's year navigation and Mintlify footer are not release notes.
    markdown = markdown.split("\n## All Release Notes", 1)[0]
    markdown = markdown.split("\nThis documentation is built and hosted on", 1)[0]
    dates = list(DATE_BOUNDARY.finditer(markdown))
    rows = []
    for index, marker in enumerate(dates):
        date = publication_date(marker[1])
        if year and not date.startswith(year + "-"):
            raise ValueError("Dated release disagrees with its official year archive")
        end = dates[index + 1].start() if index + 1 < len(dates) else len(markdown)
        body = re.sub(r"(?m)^\*{3,}[ \t]*$", "", markdown[marker.end():end]).strip()
        # Devin's bold standalone feature labels are real section headings.
        body = re.sub(r"(?m)^\*\*([^*\n]+)\*\*[:：]?[ \t]*$", r"### \1", body)
        rows.append(release(product, date, clean_markdown(body, url), url, None, date))
    return ordered(rows, None)


def fetch_devin(product: dict, limit: int | None) -> list[dict]:
    overview = get_text(product["markdown_url"])
    links = re.findall(r"\[\d{4} Release Notes\]\(([^)]+)\)", overview)
    if not links or len(links) != len(set(links)):
        raise ValueError("Devin overview is missing its unique year archive links")
    urls = [official_url(product["url"], link) for link in links]
    if any(not re.fullmatch(r"/release-notes/\d{4}\.md", urlsplit(url).path) for url in urls):
        raise ValueError("Unexpected Devin year archive URL")
    recent_dates = {publication_date(marker[1]) for marker in DATE_BOUNDARY.finditer(overview)}
    if not recent_dates:
        raise ValueError("Devin overview contains no dated updates")
    rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        texts = list(pool.map(get_text, urls))
    for url, text in zip(urls, texts):
        year = urlsplit(url).path.rsplit("/", 1)[-1].removesuffix(".md")
        for row in parse_dated_markdown(product, text, url.removesuffix(".md"), year):
            rows.append(row)
    # The overview duplicates the permanent archives and can contain older text.
    # Use annual notes as the content authority, but reject a lagging archive.
    if not recent_dates <= {row["date"] for row in rows}:
        raise ValueError("Devin annual archives are missing a recent overview date")
    return ordered(rows, limit)


def fetch_additional_releases(product: dict, limit: int | None) -> list[dict]:
    kind = product["feed_type"]
    if kind == "devin_changelog":
        return fetch_devin(product, limit)
    raise ValueError(f"Unsupported additional product feed: {kind}")
