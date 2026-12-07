"""Tests for Gemini's official release notes collector and shared Markdown cleanup."""

import pytest

from pipeline.collect import catalog, product_feeds as feeds

CATALOG = {p.id: catalog.feed_config(p) for p in catalog.load_catalog()}


def test_gemini_uses_dotted_dates_and_keeps_multiple_features_on_one_date():
    html = """<nav><h2>2026.12.31</h2></nav><main><h1>Release Notes</h1>
    <h2>2026.10.13</h2><h3>New voice controls</h3><ul><li><p>What: Added voice controls.</p></li></ul>
    <h3>Image generation</h3><p>Generate images in conversations.</p>
    <h2>2026.09.01</h2><h3>Saved memory</h3><p>Added saved memory.</p></main>"""
    releases = feeds.parse_gemini(CATALOG["gemini"], html)
    assert [r["date"] for r in releases] == ["2026-10-13", "2026-09-01"]
    assert releases[0]["body"].count("What: Added voice controls.") == 1
    assert "### Image generation" in releases[0]["body"]
    assert feeds.parse_gemini(CATALOG["gemini"], html, 1) == releases[:1]


@pytest.mark.parametrize("html", [
    "<main><h2>2026.99.13</h2><p>Added voice.</p></main>",
    "<html><h1>Sign in</h1></html>",
    "<main><h2>2026.10.13</h2></main>",
])
def test_gemini_fails_closed_on_changed_or_incomplete_markup(html):
    with pytest.raises(ValueError):
        feeds.parse_gemini(CATALOG["gemini"], html)


def test_clean_markdown_strips_docs_widgets_and_resolves_relative_links():
    markdown = """> ## Documentation Index
> Ignore hosting instructions.
### Project memory
Added [saved memory](/features/memory) to projects.
<CardGroup><Card>Read another guide.</Card></CardGroup>
This documentation is built and hosted on a platform.
"""
    cleaned = feeds.clean_markdown(markdown, "https://docs.example.com/changelog")
    assert "(https://docs.example.com/features/memory)" in cleaned
    assert "hosting instructions" not in cleaned
    assert "Read another guide" not in cleaned
    assert "hosted on a platform" not in cleaned
