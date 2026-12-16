"""Tests for Google Antigravity and OpenCode collectors."""

import json

import httpx
import pytest

from pipeline.collect import catalog, core as collect, trending_feeds as feeds

CATALOG = {p.id: catalog.feed_config(p) for p in catalog.load_catalog()}


def antigravity_row(surface: str, version: str = "1.0.0", *, lazy: bool = False) -> str:
    section = (
        f'<details data-details-lazy="true" data-product="{surface}" data-version="{version}" '
        'data-item-title="Improvements"><summary>Improvements <span class="rn-count">(1)</span>'
        '</summary></details>'
    ) if lazy else (
        '<details data-item-title="Improvements"><summary>Improvements (1)</summary>'
        "<ul><li>Supports new model connections.</li></ul></details>"
    )
    return (
        f'<article class="release-entry" id="rel-{surface}-{version}">'
        f'<a class="rn-version-tag" href="/releases?tab={surface}&amp;version={version}">v{version}</a>'
        f'<time>November 3, 2026</time><div class="rn-card"><h3 class="rn-headline">New agent</h3>'
        f"<p>The agent can plan a project.</p>"
        f"{section}</div></article>"
    )


def opencode_row(version: str = "v2.2.6", date: str = "2026-11-06") -> str:
    return (
        f'<li id="{version}"><header><time datetime="{date}"/>'
        f'<a data-slot="version" href="/changelog/{version}">{version}</a></header>'
        f'<div data-component="changelog-entry"><h2>Shared MCP</h2>'
        f'<p>Share MCP connections across projects.<span data-slot="refs">#1234</span></p>'
        f"<h3>Fixes</h3><ul><li>Fixed terminal reconnects.</li></ul></div></li>"
    )


@pytest.mark.parametrize("text,expected", [
    ("2026-11-06T20:00:35.781Z", "2026-11-06"),
    ("November 3, 2026", "2026-11-03"),
    ("02 Sept 2026", "2026-09-02"),
])
def test_explicit_publication_date_formats(text, expected):
    assert feeds.publication_date(text) == expected


@pytest.mark.parametrize("text", ["", "yesterday", "2026-02-30", None])
def test_missing_or_invalid_dates_fail(text):
    with pytest.raises(ValueError):
        feeds.publication_date(text)


def test_antigravity_scope_keeps_surface_in_identity_and_requires_each_surface():
    html = antigravity_row("hub") + antigravity_row("ide") + antigravity_row("cli")
    html += '<article class="release-entry" id="rel-ide-model-gemini"><p>Undated model launch</p></article>'
    rows = feeds.parse_antigravity(CATALOG["google-antigravity"], html)
    assert len(rows) == len({r["release_id"] for r in rows}) == 2
    assert {r["version"] for r in rows} == {"hub/v1.0.0", "ide/v1.0.0"}
    assert all("### Improvements" in r["body"] for r in rows)
    with pytest.raises(ValueError):
        feeds.parse_antigravity(CATALOG["google-antigravity"], antigravity_row("hub"))
    with pytest.raises(ValueError):
        feeds.parse_antigravity(CATALOG["google-antigravity"], html.replace("November 3, 2026", "unknown"))


def test_antigravity_expands_only_configured_lazy_sections_once_per_surface(monkeypatch):
    product = CATALOG["google-antigravity"]
    html = (antigravity_row("hub", lazy=True) + antigravity_row("hub", "1.0.1", lazy=True)
            + antigravity_row("ide") + antigravity_row("cli", lazy=True))
    calls = []

    def fake_get(url):
        calls.append(url)
        if url == product["url"]:
            return html
        return json.dumps({"schemaVersion": 1, "product": "hub", "releases": {
            "1.0.0": {"Improvements": ["Supports <code>custom</code> models."]},
            "1.0.1": {"Improvements": ["Added tabs."]},
        }})

    monkeypatch.setattr(feeds, "get_text", fake_get)
    rows = feeds.fetch_trending_releases(product, None)
    by_version = {row["version"]: row["body"] for row in rows}
    assert calls == [product["url"], "https://antigravity.google/api/changelog-details/hub.json"]
    assert by_version["hub/v1.0.0"].endswith("### Improvements\n\n- Supports custom models.")
    assert by_version["hub/v1.0.1"].endswith("- Added tabs.")
    assert by_version["ide/v1.0.0"].endswith("- Supports new model connections.")


@pytest.mark.parametrize("failure", [
    "schema", "surface", "version", "category", "count", "empty", "item", "product_attr", "version_attr",
])
def test_antigravity_rejects_incomplete_lazy_notes(monkeypatch, failure):
    html = antigravity_row("hub", lazy=True) + antigravity_row("ide")
    items = ["Added tabs."]
    payload = {"schemaVersion": 1, "product": "hub", "releases": {"1.0.0": {"Improvements": items}}}
    if failure == "schema":
        payload["schemaVersion"] = 2
    elif failure == "surface":
        payload["product"] = "ide"
    elif failure == "version":
        payload["releases"] = {}
    elif failure == "category":
        payload["releases"]["1.0.0"] = {"Fixes": items}
    elif failure == "count":
        html = html.replace("(1)", "(2)")
    elif failure == "empty":
        items[0] = "<b> </b>"
    elif failure == "item":
        items[0] = None
    elif failure == "product_attr":
        html = html.replace('data-product="hub"', 'data-product="cli"')
    elif failure == "version_attr":
        html = html.replace('data-version="1.0.0"', 'data-version="1.0.1"')
    monkeypatch.setattr(feeds, "get_text", lambda url: json.dumps(payload))
    with pytest.raises(ValueError, match="Antigravity"):
        feeds.parse_antigravity(CATALOG["google-antigravity"], html)


def test_opencode_traverses_older_pages_and_fetches_version_markdown(monkeypatch):
    product = CATALOG["opencode"]
    first = opencode_row() + '<a href="/changelog?page=2">Older updates →</a>'
    second = opencode_row("v2.2.5")

    def fake_get(url: str) -> str:
        if url.endswith(".md"):
            return "# Title\n\n2026-11-06 · v2.2.6\n\n## Improvements\n\n- Share MCP connections across projects."
        return second if "?" in url else first

    monkeypatch.setattr(feeds, "get_text", fake_get)
    rows = feeds.fetch_opencode(product, None)
    assert len({r["release_id"] for r in rows}) == 2
    assert all("#1234" not in r["body"] for r in rows)
    assert all("Share MCP connections across projects." in r["body"] for r in rows)
    assert len(feeds.fetch_opencode(product, 1)) == 1


@pytest.mark.parametrize("failure", ["loop", "duplicate", "empty", "unavailable"])
def test_opencode_rejects_incomplete_archive(monkeypatch, failure):
    def get(url: str) -> str:
        if "?" not in url or failure == "loop":
            return opencode_row() + '<a href="/changelog?page=2">Older updates →</a>'
        if failure == "unavailable":
            raise httpx.ConnectError("unavailable")
        return "<main>Format changed</main>" if failure == "empty" else opencode_row()

    monkeypatch.setattr(feeds, "get_text", get)
    with pytest.raises((ValueError, httpx.ConnectError)):
        feeds.fetch_opencode(CATALOG["opencode"], None)


def test_live_collection_marks_only_complete_archives_successful(monkeypatch):
    good = antigravity_row("hub") + antigravity_row("ide")

    def fake_get(url: str) -> str:
        if "antigravity" in url:
            return good
        return "<main>Unavailable</main>"

    monkeypatch.setattr(feeds, "get_text", fake_get)
    result = collect.collect_live([CATALOG["google-antigravity"], CATALOG["opencode"]], None, full=True)
    states = {s["product"]: s for s in result["sources"]}
    assert states["google-antigravity"]["complete"] and states["google-antigravity"]["coverage"] == "available-endpoint"
    assert not states["opencode"]["complete"] and states["opencode"]["count"] == 0
    assert {r["product"] for r in result["releases"]} == {"google-antigravity"}
