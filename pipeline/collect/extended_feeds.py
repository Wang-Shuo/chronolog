"""Official dated histories for Qoder, Qoder CN, Kimi Code, CodeBuddy Code, and Microsoft 365 Copilot.

Each collector exhausts the configured public archive. Missing dates, repeated
pages or a changed entry schema fail collection instead of reconciling a partial
history. Scope limitations live in the catalog.
"""

from __future__ import annotations

from datetime import datetime
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
import httpx

from pipeline.collect.product_feeds import (
    clean_markdown, get_text, ordered, plain, release,
)
from pipeline.collect.trending_feeds import publication_date

FEED_TYPES = {
    "codebuddy_changelog",
    "qoder_changelog",
    "kimi_code_changelog",
    "m365_copilot_changelog",
}


CJK_DATE_RE = re.compile(r"(\d{4})年(\d{1,2})月(\d{1,2})日")


def update_label_date(label: str) -> str:
    """Dates on Qoder pages: ``December 2, 2026`` or, on Chinese pages, ``2026年12月2日``."""
    cjk = CJK_DATE_RE.fullmatch(label.strip())
    if cjk:
        return datetime(int(cjk[1]), int(cjk[2]), int(cjk[3])).date().isoformat()
    return publication_date(label)


def parse_qoder(product: dict, markdown: str) -> list[dict]:
    """Mintlify ``<Update label=… description=…>`` blocks (Qoder and Qoder CN pages).

    ``version_pattern`` (product option) extracts the version from the description;
    the default matches the unified app (``Qoder 0.6.2``).
    """
    entries = list(re.finditer(r"<Update\b([^>]*)>(.*?)</Update>", markdown, re.S))
    if len(entries) != len(re.findall(r"<Update\b", markdown)):
        raise ValueError("Qoder contains an incomplete release block")
    pattern = re.compile(product.get("version_pattern") or r"Qoder (\d+\.\d+\.\d+)")
    rows = []
    for entry in entries:
        attrs = dict(re.findall(r'(\w+)="([^"\n]+)"', entry[1]))
        title = attrs.get("description", "")
        version = pattern.fullmatch(title)
        if version is None:
            raise ValueError("Qoder release is missing its version")
        date = update_label_date(attrs.get("label", ""))
        body = clean_markdown(entry[2], product["url"])
        # MDX's layout indentation is not a Markdown code block.
        body = "\n".join(line[4:] if line.startswith("    ") else line for line in body.splitlines())
        row = release(product, date, body, product["url"] + "#" + version[1], title, version[1])
        row["version"] = version[1]
        rows.append(row)
    return ordered(rows, None)


def parse_kimi_code(product: dict, markdown: str) -> list[dict]:
    headings = list(re.finditer(r"^## (.+)$", markdown, re.M))
    rows = []
    for index, heading in enumerate(headings):
        match = re.fullmatch(r"(\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)(?: .+)?", heading[1])
        if match is None:
            # Unreleased drafts are not publication events.
            if heading[1].strip().casefold() == "unreleased":
                continue
            raise ValueError("Kimi Code has an invalid dated version heading")
        version, date = match[1], publication_date(match[2])
        end = headings[index + 1].start() if index + 1 < len(headings) else len(markdown)
        body = clean_markdown(markdown[heading.end():end], product["url"])
        row = release(product, date, body, product["url"], "Kimi Code " + heading[1], version)
        row["version"] = version
        rows.append(row)
    return ordered(rows, None)


def parse_m365_copilot(product: dict, html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    panel = soup.select_one('section[role="tabpanel"][id="tabpanel_1_all"]')
    if panel is None:
        raise ValueError("Microsoft 365 Copilot all-features tab is missing")
    rows, current, surface = [], None, ""
    for node in panel.children:
        if getattr(node, "name", None) == "h2":
            surface = ""
            current = {"date": publication_date(plain(node)), "anchor": node.get("id"), "lines": []}
            if not current["anchor"]:
                raise ValueError("Microsoft 365 Copilot dated heading has no anchor")
            rows.append(current)
        elif getattr(node, "name", None) == "h3":
            surface = plain(node)
        elif getattr(node, "name", None) == "ul":
            if current is None or not surface:
                raise ValueError("Microsoft 365 Copilot feature lacks its date or app scope")
            previous = node.find_previous_sibling()
            supporting_list = bool(previous and previous.name == "p" and current["lines"])
            for item in node.find_all("li", recursive=False):
                # The first description is the official change summary. Nested
                # setup steps, roadmap IDs and business-impact boilerplate are
                # supporting documentation, not additional product changes.
                paragraphs = item.find_all("p", recursive=False)
                title_node = paragraphs[0] if paragraphs else item
                if not title_node.find("strong") and not plain(title_node).startswith("**"):
                    if supporting_list:
                        continue
                    raise ValueError("Microsoft 365 Copilot feature summary changed format")
                title = plain(title_node).replace("**", "").strip()
                description = ""
                bold = title_node.find("strong")
                if bold:
                    remainder = title.removeprefix(plain(bold)).strip()
                    platform = re.match(r"^(\[[^\]]+\])\s*(.*)$", remainder, re.S)
                    title = plain(bold) + (" " + platform[1] if platform else "")
                    description = platform[2] if platform else remainder
                if not description:
                    descriptions = [p for p in paragraphs[1:] if not plain(p).startswith("Roadmap ID:")]
                    description_node = descriptions[0] if descriptions else node.find_next_sibling()
                    if description_node is None or description_node.name != "p":
                        raise ValueError("Microsoft 365 Copilot feature has no change summary")
                    description = plain(description_node)
                if not description or description.startswith("Details:"):
                    raise ValueError("Microsoft 365 Copilot feature has no change summary")
                current["lines"].append(f"### {title} ({surface})\n\n{description}")
                supporting_list = True
    return ordered([release(product, r["date"], "\n\n".join(r["lines"]),
                            product["url"] + "#" + r["anchor"]) for r in rows], None)


CODEBUDDY_HEADING_RE = re.compile(r"^## \[([^\]]+)\](?: - (\d{4}-\d{2}-\d{2}))?\s*$", re.M)


NPM_REGISTRY = "https://registry.npmjs.org"


def parse_codebuddy(product: dict, markdown: str, doc_urls: set[str] | None = None) -> list[dict]:
    """Keep-a-Changelog headings ``## [2.189.0] - 2026-12-04`` from the official npm CHANGELOG.

    Each version links to its official documentation page when the docs sitemap
    lists it, and otherwise to that version's npm release page.
    """
    doc_urls = doc_urls or set()
    headings = list(CODEBUDDY_HEADING_RE.finditer(markdown))
    if len(headings) != len(re.findall(r"^## ", markdown, re.M)):
        raise ValueError("CodeBuddy changelog has an invalid version heading")
    docs_base = product["url"].rsplit("/", 1)[0]
    package = product["npm_package"]
    rows = []
    for index, heading in enumerate(headings):
        version, date = heading[1], heading[2]
        if date is None:
            # The unreleased section is a draft, not a publication event.
            if version in {"未发布", "Unreleased"}:
                continue
            raise ValueError(f"CodeBuddy version {version} has no date")
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            raise ValueError(f"CodeBuddy has an invalid version: {version}")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(markdown)
        body = clean_markdown(markdown[heading.end():end], product["url"])
        doc_url = f"{docs_base}/v{version}"
        url = doc_url if doc_url in doc_urls else f"https://www.npmjs.com/package/{package}/v/{version}"
        row = release(product, publication_date(date), body, url, f"CodeBuddy Code {version}", version)
        row["version"] = version
        rows.append(row)
    return ordered(rows, None)


def npm_package_file(package: str, filename: str) -> str:
    """Read one file from the latest published tarball on the official npm registry."""
    import io
    import tarfile
    from urllib.parse import quote

    meta = httpx.get(f"{NPM_REGISTRY}/{quote(package, safe='@')}/latest", timeout=45.0)
    meta.raise_for_status()
    tarball = meta.json()["dist"]["tarball"]
    if urlsplit(tarball).netloc != urlsplit(NPM_REGISTRY).netloc:
        raise ValueError("npm tarball is not on the official registry")
    response = httpx.get(tarball, timeout=90.0)
    response.raise_for_status()
    with tarfile.open(fileobj=io.BytesIO(response.content), mode="r:gz") as archive:
        member = archive.extractfile(f"package/{filename}")
        if member is None:
            raise ValueError(f"{package} does not ship {filename}")
        return member.read().decode("utf-8")


def sitemap_urls(url: str) -> set[str]:
    return set(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", get_text(url)))


def fetch_codebuddy(product: dict, limit: int | None) -> list[dict]:
    markdown = npm_package_file(product["npm_package"], "CHANGELOG.md")
    doc_urls = sitemap_urls(product["sitemap_url"]) if product.get("sitemap_url") else set()
    return ordered(parse_codebuddy(product, markdown, doc_urls), limit)


def fetch_extended_releases(product: dict, limit: int | None) -> list[dict]:
    kind = product["feed_type"]
    if kind == "codebuddy_changelog":
        return fetch_codebuddy(product, limit)
    parser = {
        "qoder_changelog": parse_qoder,
        "kimi_code_changelog": parse_kimi_code,
        "m365_copilot_changelog": parse_m365_copilot,
    }.get(kind)
    if parser is None:
        raise ValueError(f"Unsupported extended product feed: {kind}")
    return ordered(parser(product, get_text(product.get("markdown_url", product["url"]))), limit)
