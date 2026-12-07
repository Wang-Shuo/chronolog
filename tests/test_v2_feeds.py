"""Parsers added or changed in v2: Qoder CN, CodeBuddy Code, claude.com, OpenCode pages, GitHub cap."""

import pytest

from pipeline.collect import core, extended_feeds, product_feeds, trending_feeds

QODER_CN = {"name": "qoder-cn", "display_name": "通义灵码 / Qoder CN", "feed_type": "qoder_changelog",
            "url": "https://changelog.qoder.cn/plugin", "version_pattern": r"JetBrains (\S+)"}

QODER_CN_MD = """
  <Update label="2026年11月19日" description="JetBrains 2026.1119.91743875">
    ### 安全左移

    - 新增代码安全扫描能力，支持静态检查、轻量扫描、深度扫描。
  </Update>

  <Update label="2024年06月06日" description="JetBrains 1.3.0">
    - 支持 @workspace，可以基于当前代码库进行需求理解、问答。
  </Update>
"""


def test_qoder_cn_reads_chinese_dates_and_configured_versions():
    rows = extended_feeds.parse_qoder(QODER_CN, QODER_CN_MD)
    assert [(r["date"], r["version"]) for r in rows] == [
        ("2026-11-19", "2026.1119.91743875"), ("2024-06-06", "1.3.0")]
    assert rows[0]["source_url"] == "https://changelog.qoder.cn/plugin#2026.1119.91743875"
    assert rows[1]["body"].startswith("- 支持 @workspace")


def test_qoder_default_pattern_still_requires_app_versions():
    with pytest.raises(ValueError, match="missing its version"):
        extended_feeds.parse_qoder({**QODER_CN, "version_pattern": None}, QODER_CN_MD)


def test_chinese_only_bodies_count_as_release_notes():
    row = product_feeds.release({"name": "x", "display_name": "X", "feed_type": "t"}, "2026-01-01",
                                "- 修复缺陷。", "https://e.com")
    assert row["body"] == "- 修复缺陷。"
    with pytest.raises(ValueError, match="no release notes"):
        product_feeds.release({"name": "x", "display_name": "X", "feed_type": "t"}, "2026-01-01",
                              "- …", "https://e.com")


CODEBUDDY = {"name": "codebuddy-code", "display_name": "CodeBuddy Code", "feed_type": "codebuddy_changelog",
             "url": "https://www.codebuddy.cn/docs/cli/release-notes/README",
             "npm_package": "@tencent-ai/codebuddy-code"}

CODEBUDDY_MD = """# 更新日志

## [未发布]

## [2.189.0] - 2026-12-04

### 🎉 新功能

- **会话级成本统计**：`/cost` 展示整段会话的成本。

## [2.100.0] - 2026-06-01

- 新增 Hooks 事件。
"""


def test_codebuddy_skips_unreleased_and_links_official_pages():
    docs = {"https://www.codebuddy.cn/docs/cli/release-notes/v2.100.0"}
    rows = extended_feeds.parse_codebuddy(CODEBUDDY, CODEBUDDY_MD, docs)
    assert [(r["version"], r["date"]) for r in rows] == [("2.189.0", "2026-12-04"), ("2.100.0", "2026-06-01")]
    by_version = {r["version"]: r["source_url"] for r in rows}
    assert by_version["2.100.0"] == "https://www.codebuddy.cn/docs/cli/release-notes/v2.100.0"
    assert by_version["2.189.0"] == "https://www.npmjs.com/package/@tencent-ai/codebuddy-code/v/2.189.0"
    assert "会话级成本统计" in rows[0]["body"]


def test_codebuddy_rejects_undated_or_malformed_versions():
    with pytest.raises(ValueError, match="no date"):
        extended_feeds.parse_codebuddy(CODEBUDDY, "## [2.0.0]\n- x 新功能\n")
    with pytest.raises(ValueError, match="invalid version heading"):
        extended_feeds.parse_codebuddy(CODEBUDDY, "## 2.0.0 - 2026-01-01\n- x 新功能\n")


CLAUDE = {"name": "claude", "display_name": "Claude", "feed_type": "claude_com_changelog",
          "url": "https://claude.com/changelog", "product_tag": "Claude"}

CLAUDE_LISTING = """
<article data-post><div class="x__postBody">
  <span class="x__postDate">Dec 4, 2026</span>
  <h2><a href="/changelog/inference-hooks">Inference hooks can now check uploaded files</a></h2>
  <div class="x__tags"><a class="x__tag" href="/changelog?stage=beta">Beta</a>
    <a class="x__tag" href="/changelog?product=claude">Claude</a><button>+2</button></div>
</div></article>
<article data-post><div class="x__postBody">
  <span class="x__postDate">Dec 3, 2026</span>
  <h2><a href="/changelog/terraform">Manage the Claude Platform with Terraform</a></h2>
  <div class="x__tags"><a class="x__tag" href="/changelog?product=platform">Claude Platform</a></div>
</div></article>
<a href="/changelog?page=2">Older</a>
"""

CLAUDE_ENTRY = """
<h1 class="x__postTitle">Inference hooks can now check uploaded files</h1>
<p class="x__postLead">File checks are now in beta for Inference hooks.</p>
<dl class="x__meta"><div><dt>Product</dt><dd><a href="/changelog?product=claude">Claude</a></dd></div>
<div><dt>Feature</dt><dd><a>Security and compliance</a></dd></div></dl>
<article class="x__entry"><p>An Owner turns on Check files in Organization settings.</p></article>
"""


def test_claude_listing_reads_posts_and_pagination():
    items, older = product_feeds.claude_listing(CLAUDE, CLAUDE_LISTING, page=1)
    assert older is True
    assert items[0] == {"url": "https://claude.com/changelog/inference-hooks", "date": "2026-12-04",
                        "title": "Inference hooks can now check uploaded files",
                        "tags": {"Beta", "Claude"}, "more_tags": True}
    assert product_feeds.claude_listing(CLAUDE, CLAUDE_LISTING, page=2)[1] is False


def test_claude_entry_filters_by_product_tag_and_keeps_full_text():
    items, _ = product_feeds.claude_listing(CLAUDE, CLAUDE_LISTING)
    row = product_feeds.parse_claude_entry(CLAUDE, items[0], CLAUDE_ENTRY)
    assert row["version"] == "inference-hooks"
    assert row["body"] == ("File checks are now in beta for Inference hooks.\n\n"
                           "An Owner turns on Check files in Organization settings.")
    other = CLAUDE_ENTRY.replace(">Claude</a></dd>", ">Claude Code</a></dd>")
    assert product_feeds.parse_claude_entry(CLAUDE, items[0], other) is None
    with pytest.raises(ValueError, match="no Product tags"):
        product_feeds.parse_claude_entry(CLAUDE, items[0], "<h1>x</h1>")


def test_opencode_version_body_drops_title_and_date_line():
    md = ("> opencode.ai is the source of truth.\n\n# Prevent truncated streams\n\n"
          "2025-12-29 · v1.0.208\n\n## Improvements\n\n- **Core:** Fix ESLint LSP\n")
    assert trending_feeds.opencode_version_body(md, "https://opencode.ai/changelog/v1.0.208") == \
        "## Improvements\n\n- **Core:** Fix ESLint LSP"


def test_github_list_cap_ends_traversal_instead_of_failing(monkeypatch):
    monkeypatch.delenv("CHRONOLOG_GITHUB_READ_TOKEN", raising=False)
    calls = []

    class Response:
        def __init__(self, page):
            self.page, self.status_code = page, 422 if page > 10 else 200

        def raise_for_status(self):
            if self.status_code != 200:
                raise AssertionError("422 must not be raised past the cap")

        def json(self):
            return [{"published_at": "2026-01-01T00:00:00Z", "tag_name": f"v1.{self.page}.{i}",
                     "html_url": f"https://github.com/a/b/releases/v1.{self.page}.{i}", "id": self.page * 1000 + i,
                     "body": "notes"} for i in range(100)]

    def fake_get(url, timeout, headers, params, follow_redirects):
        calls.append(params["page"])
        return Response(params["page"])

    monkeypatch.setattr(core.httpx, "get", fake_get)
    rows = core.fetch_github_releases({"name": "b", "display_name": "B", "repo": "a/b"}, limit=None)
    assert len(rows) == 1000 and calls[-1] == 11


def test_github_filtered_sources_fetch_full_pages_to_save_quota(monkeypatch):
    monkeypatch.delenv("CHRONOLOG_GITHUB_READ_TOKEN", raising=False)
    seen_per_page = []

    class Response:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return [
                {"published_at": "2026-12-01T00:00:00Z", "tag_name": "v1.0.0-beta.1", "prerelease": True,
                 "html_url": "https://github.com/a/b/releases/v1.0.0-beta.1", "id": 1, "body": "beta"},
                {"published_at": "2026-12-01T00:00:00Z", "tag_name": "v1.0.0", "prerelease": False,
                 "html_url": "https://github.com/a/b/releases/v1.0.0", "id": 2, "body": "stable"},
            ]

    def fake_get(url, timeout, headers, params, follow_redirects):
        seen_per_page.append(params["per_page"])
        return Response()

    monkeypatch.setattr(core.httpx, "get", fake_get)
    product = {"name": "b", "display_name": "B", "repo": "a/b", "include_prereleases": False}
    rows = core.fetch_github_releases(product, limit=5)
    assert seen_per_page == [100] and [r["version"] for r in rows] == ["v1.0.0"]
