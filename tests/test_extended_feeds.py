"""Tests for Qoder, Kimi Code, and Microsoft 365 Copilot collectors."""

import pytest

from pipeline.collect import catalog, core as collect, extended_feeds as feeds

CATALOG = {p.id: catalog.feed_config(p) for p in catalog.load_catalog()}

QODER = (
    '<Update label="November 6, 2026" description="Qoder 0.5.6">\n'
    "    ### Improvements\n\n"
    "    - Supports MCP tools.\n"
    "</Update>"
)
KIMI = (
    "## 2.5.2 (2026-11-06)\n\n### Bug Fixes\n\n- Fixed duplicate tool errors.\n\n"
    "## 2.5.1 (2026-11-06)\n\n- Added model support."
)


def m365_panel(body: str, panel: str = "all") -> str:
    return (
        f'<section role="tabpanel" id="tabpanel_1_{panel}"><h2 id="november-4-2026">'
        f"November 4, 2026</h2><h3>Excel</h3>{body}</section>"
    )


M365_FEATURE = (
    "<ul><li><p><strong>Edit workbooks</strong> [Web]</p>"
    "<p>Copilot now edits your workbook.</p><p><strong>Details:</strong></p>"
    "<ul><li>Click a button to try this.</li></ul></li></ul>"
)


def test_qoder_uses_explicit_date_and_version_with_mdx_indentation_removed():
    rows = feeds.parse_qoder(CATALOG["qoder"], QODER)
    assert rows[0]["date"] == "2026-11-06" and rows[0]["version"] == "0.5.6"
    assert rows[0]["source_url"] == "https://changelog.qoder.com/app#0.5.6"
    assert "\n    -" not in rows[0]["body"]


def test_kimi_keeps_same_day_versions_and_ignores_unreleased_draft():
    rows = feeds.parse_kimi_code(CATALOG["kimi-code"], "## Unreleased\n- Future tools.\n\n" + KIMI)
    assert len({r["release_id"] for r in rows}) == 2
    assert {r["version"] for r in rows} == {"2.5.2", "2.5.1"}
    assert all("Future" not in r["body"] for r in rows)


@pytest.mark.parametrize("name,parser,text", [
    ("qoder", feeds.parse_qoder, QODER.replace("November 6, 2026", "November 2026")),
    ("qoder", feeds.parse_qoder, QODER.replace("</Update>", "")),
    ("qoder", feeds.parse_qoder, QODER + QODER),
    ("kimi-code", feeds.parse_kimi_code, KIMI.replace("2026-11-06", "2026-02-30")),
    ("kimi-code", feeds.parse_kimi_code, KIMI.replace("2.5.1", "2.5.2")),
])
def test_markdown_sources_fail_closed(name, parser, text):
    with pytest.raises(ValueError):
        parser(CATALOG[name], text)
    with pytest.raises(ValueError):
        parser(CATALOG[name], "# Changelog\nFormat changed")


def test_m365_deduplicates_platform_tabs_and_excludes_setup_steps():
    html = m365_panel(M365_FEATURE) + m365_panel(M365_FEATURE, "win")
    rows = feeds.parse_m365_copilot(CATALOG["microsoft-365-copilot"], html)
    assert len(rows) == 1
    assert rows[0]["body"] == "### Edit workbooks [Web] (Excel)\n\nCopilot now edits your workbook."
    assert rows[0]["source_url"].endswith("#november-4-2026")


@pytest.mark.parametrize("body", [
    "<ul><li><strong>Edit workbooks</strong></li></ul><p>Copilot now edits your workbook.</p>",
    "<ul><li><p>**Edit workbooks ** [Web]</p><p>Copilot now edits your workbook.</p></li></ul>",
    "<ul><li><p><strong>Edit workbooks</strong> [Web] Copilot now edits your workbook.</p><p><strong>Details:</strong></p></li></ul>",
    M365_FEATURE.replace("<p>Copilot now", "<p><strong>Roadmap ID:</strong> 123</p><p>Copilot now"),
])
def test_m365_handles_official_summary_markup_variants(body):
    rows = feeds.parse_m365_copilot(CATALOG["microsoft-365-copilot"], m365_panel(body))
    assert "Copilot now edits your workbook." in rows[0]["body"]
    assert "Roadmap ID:" not in rows[0]["body"]


def test_m365_requires_all_features_tab_and_real_summary():
    for html in [
        m365_panel(M365_FEATURE, "win"),
        m365_panel(M365_FEATURE.replace("<p>Copilot now edits your workbook.</p>", "")),
    ]:
        with pytest.raises(ValueError):
            feeds.parse_m365_copilot(CATALOG["microsoft-365-copilot"], html)


def test_live_collection_never_labels_failed_archive_complete(monkeypatch):
    monkeypatch.setattr(feeds, "get_text", lambda url: QODER if url.endswith("app.md") else "Unavailable")
    payload = collect.collect_live([CATALOG["qoder"], CATALOG["kimi-code"]], None, full=True)
    states = {s["product"]: s for s in payload["sources"]}
    assert states["qoder"]["complete"] and states["qoder"]["coverage"] == "available-endpoint"
    assert not states["kimi-code"]["complete"] and payload["errors"]
