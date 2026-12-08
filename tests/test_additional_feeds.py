"""Tests for Devin's annual dated-Markdown collector."""

import pytest

from pipeline.collect import additional_feeds as feeds, catalog, core as collect


def devin_config() -> dict:
    return catalog.feed_config(catalog.select(catalog.load_catalog(), "devin")[0])


def test_devin_uses_annual_text_and_verifies_recent_date_coverage(monkeypatch):
    product = {
        **devin_config(),
        "url": "https://official.example/release-notes/overview",
        "markdown_url": "https://official.example/release-notes/overview.md",
    }
    overview = (
        "**November 4, 2026**\n\n**Feature**\n\nOlder overview text.\n\n"
        "## All Release Notes\n\n[2026 Release Notes](https://official.example/release-notes/2026.md)"
    )
    annual = (
        "# 2026\n\n**November 4, 2026**\n\n**Feature**:\n\nUpdated authoritative description.\n\n***\n"
        "This documentation is built and hosted on Mintlify."
    )
    pages = {
        product["markdown_url"]: overview,
        "https://official.example/release-notes/2026.md": annual,
    }
    monkeypatch.setattr(feeds, "get_text", pages.__getitem__)

    rows = feeds.fetch_devin(product, None)
    assert len(rows) == 1
    assert rows[0]["body"] == "### Feature\n\nUpdated authoritative description."
    assert "Mintlify" not in rows[0]["body"]
    assert rows[0]["source_url"] == "https://official.example/release-notes/2026"

    pages[product["markdown_url"]] = overview.replace("November 4", "November 5")
    with pytest.raises(ValueError, match="missing a recent"):
        feeds.fetch_devin(product, None)
    with pytest.raises(ValueError, match="year archive"):
        feeds.parse_dated_markdown(product, annual, "https://official.example/release-notes/2025", "2025")


@pytest.mark.parametrize("text", ["", "**November 32, 2026**\n\nBody text.", "**November 4, 2026**\n\n"])
def test_dated_markdown_rejects_empty_or_invalid_announcements(text):
    with pytest.raises(ValueError):
        feeds.parse_dated_markdown(devin_config(), text, "https://official.example/release-notes/2026")


def test_devin_dispatch_preserves_full_collection_contract(monkeypatch):
    product = {
        **devin_config(),
        "url": "https://official.example/release-notes/overview",
        "markdown_url": "https://official.example/release-notes/overview.md",
    }
    overview = (
        "**November 4, 2026**\n\n**Feature**\n\nOverview text.\n\n"
        "## All Release Notes\n\n[2026 Release Notes](https://official.example/release-notes/2026.md)"
    )
    annual = "**November 4, 2026**\n\n**Feature**\n\nAuthoritative text."
    pages = {
        product["markdown_url"]: overview,
        "https://official.example/release-notes/2026.md": annual,
    }
    monkeypatch.setattr(feeds, "get_text", pages.__getitem__)

    payload = collect.collect_live([product], None, full=True)
    assert not payload["errors"]
    assert len(payload["releases"]) == 1
    assert payload["sources"][0]["complete"] is True
    assert payload["sources"][0]["coverage"] == "available-endpoint"
