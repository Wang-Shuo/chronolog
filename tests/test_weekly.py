"""Unit tests for M5 weekly pipeline (Stage 3, Stage 4, Buttondown, and weekly validation)."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import pytest
import yaml

from pipeline import validate
from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.llm import DiskCache, LLMResponse, TokenUsage
from pipeline.process import store as change_store
from pipeline.weekly import default_target_week, parse_iso_week
from pipeline.weekly.buttondown import ButtondownError, deliver_weekly_email, render_weekly_email
from pipeline.weekly.draft import (
    enforce_draft_guards,
    generate_weekly_draft,
    render_weekly_pr_body,
)
from pipeline.weekly.propose import propose_capabilities, render_proposals_markdown


class _FakeProvider:
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload
        self.calls = 0

    def complete_json(self, **kwargs: Any) -> LLMResponse:
        self.calls += 1
        return LLMResponse(
            data=self.payload,
            model=kwargs["model"],
            resolved_model=kwargs["model"],
            usage=TokenUsage(input_tokens=800, output_tokens=200),
            latency_ms=100,
        )


def _setup_fixture_repo(tmp_path: Path) -> dict[str, Path]:
    catalog_path = tmp_path / "products.yaml"
    capabilities_path = tmp_path / "capabilities.yaml"
    releases_dir = tmp_path / "releases"
    changes_dir = tmp_path / "changes"
    firsts_path = tmp_path / "firsts.yaml"
    weekly_dir = tmp_path / "weekly"
    cache_dir = tmp_path / "cache"
    releases_dir.mkdir()
    changes_dir.mkdir()
    weekly_dir.mkdir()

    catalog_path.write_text(
        yaml.safe_dump(
            {
                "products": [
                    {
                        "id": f"prod-{i}",
                        "name": f"Product {i}",
                        "vendor": f"Vendor {i}",
                        "form": "cli" if i <= 3 else "ide",
                        "group": "coding",
                        "color": f"#{10 + i * 11:02x}4080",
                        "homepage": f"https://example.com/p{i}",
                        "source": {"feed_type": "github_releases", "repo": f"org/p{i}"},
                        "coverage": {
                            "start": "2026-01-01",
                            "scope": "Official releases.",
                            "known_gaps": "None.",
                        },
                    }
                    for i in range(1, 5)
                ]
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    capabilities_path.write_text(
        yaml.safe_dump(
            {
                "groups": [{"id": "delegation", "name": "多 Agent 与委派"}],
                "capabilities": [
                    {
                        "id": "worktree-isolation",
                        "name": "Worktree isolation",
                        "name_zh": "Worktree 隔离",
                        "group": "delegation",
                        "tier": "core",
                        "status": "active",
                        "forms": ["cli", "ide"],
                        "aliases": ["git worktree"],
                        "definition": "在独立 Git worktree 中运行会话。",
                        "include": "支持创建与切换 worktree。",
                        "exclude": "普通分支切换。",
                    },
                    {
                        "id": "subagents",
                        "name": "Subagents",
                        "name_zh": "子 Agent",
                        "group": "delegation",
                        "tier": "core",
                        "status": "active",
                        "forms": ["cli", "ide"],
                        "aliases": ["sub-agent"],
                        "definition": "派发子任务给隔离上下文的子 Agent。",
                        "include": "主 Agent 委派子 Agent 执行。",
                        "exclude": "普通工具调用。",
                    },
                ],
            },
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    # Week 2026-w49 is 2026-11-30 .. 2026-12-06.
    for i in range(1, 5):
        pid = f"prod-{i}"
        rel_id = f"{pid}-2026-12-02-v1-0-0"
        body = (
            f"Added isolated worktree mode for {pid}.\n"
            f"Introduced multi-step subagent orchestration for {pid}.\n"
            f"Added experimental voice interruption trigger for {pid}."
        )
        release_store.write_releases(
            pid,
            [
                {
                    "id": rel_id,
                    "product": pid,
                    "date": "2026-12-02",
                    "version": "v1.0.0",
                    "title": f"{pid} v1.0.0",
                    "url": f"https://example.com/{pid}/v1.0.0",
                    "body": body,
                    "content_hash": f"hash-{i}",
                    "first_seen": "2026-12-02",
                }
            ],
            releases_dir,
        )
        ch1_q = f"Added isolated worktree mode for {pid}."
        ch2_q = f"Introduced multi-step subagent orchestration for {pid}."
        ch3_q = f"Added experimental voice interruption trigger for {pid}."
        change_store.write_changes(
            pid,
            [
                {
                    "id": f"{pid}-2026-12-02-a1",
                    "release_id": rel_id,
                    "product": pid,
                    "date": "2026-12-02",
                    "title": f"{pid} 新增 Worktree 隔离",
                    "quote": ch1_q,
                    "quote_span": [body.index(ch1_q), body.index(ch1_q) + len(ch1_q)],
                    "level": "major",
                    "kind": "launch",
                    "capabilities": ["worktree-isolation"],
                    "role": "first",
                    "llm": {"model": "test", "prompt_version": "v1", "input_hash": "h1"},
                    "review": {"status": "auto", "by": None, "at": None},
                },
                {
                    "id": f"{pid}-2026-12-02-a2",
                    "release_id": rel_id,
                    "product": pid,
                    "date": "2026-12-02",
                    "title": f"{pid} 上线子 Agent 委派",
                    "quote": ch2_q,
                    "quote_span": [body.index(ch2_q), body.index(ch2_q) + len(ch2_q)],
                    "level": "notable",
                    "kind": "launch",
                    "capabilities": ["subagents"],
                    "role": "first",
                    "llm": {"model": "test", "prompt_version": "v1", "input_hash": "h2"},
                    "review": {"status": "auto", "by": None, "at": None},
                },
                {
                    "id": f"{pid}-2026-12-02-a3",
                    "release_id": rel_id,
                    "product": pid,
                    "date": "2026-12-02",
                    "title": f"{pid} 实验性语音打断触发",
                    "quote": ch3_q,
                    "quote_span": [body.index(ch3_q), body.index(ch3_q) + len(ch3_q)],
                    "level": "notable",
                    "kind": "launch",
                    "capabilities": [],
                    "role": "none",
                    "llm": {"model": "test", "prompt_version": "v1", "input_hash": "h3"},
                    "review": {"status": "auto", "by": None, "at": None},
                },
            ],
            changes_dir,
        )

    firsts_path.write_text(
        yaml.safe_dump(
            {
                "firsts": [
                    {
                        "capability": "worktree-isolation",
                        "product": "prod-1",
                        "status": "confirmed",
                        "change_id": "prod-1-2026-12-02-a1",
                        "date": "2026-12-02",
                        "note": "首次推出 worktree 隔离。",
                    }
                ]
            },
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    return {
        "catalog": catalog_path,
        "capabilities": capabilities_path,
        "releases": releases_dir,
        "changes": changes_dir,
        "firsts": firsts_path,
        "weekly": weekly_dir,
        "cache": cache_dir,
    }


def test_iso_week_helpers() -> None:
    mon, sun = parse_iso_week("2026-w49")
    assert mon == date(2026, 11, 30)
    assert sun == date(2026, 12, 6)
    assert default_target_week(date(2026, 12, 6)) == "2026-w49"  # Sunday
    assert default_target_week(date(2026, 12, 7)) == "2026-w49"  # Monday -> previous completed week
    with pytest.raises(ValueError):
        parse_iso_week("2026-49")


def test_stage3_propose_guards_and_candidate_apply(tmp_path: Path) -> None:
    fx = _setup_fixture_repo(tmp_path)
    provider = _FakeProvider(
        {
            "candidate_capabilities": [
                {
                    "id": "voice-barge-in",
                    "name": "Voice barge-in",
                    "name_zh": "语音实时打断",
                    "group": "delegation",
                    "tier": "extended",
                    "forms": ["cli", "ide"],
                    "aliases": ["voice interruption", "Voice Interruption"],
                    "definition": "允许用户在语音播报过程中随时打断并插话。",
                    "include": "支持实时打断当前语音输出。",
                    "exclude": "普通语音转文字输入。",
                    "evidence_change_ids": ["prod-1-2026-12-02-a3", "hallucinated-id"],
                    "rationale": "多个产品开始实验性支持语音打断。",
                },
                {
                    "id": "worktree-isolation",  # duplicate existing -> must drop
                    "name": "Dup",
                    "name_zh": "重复",
                    "group": "delegation",
                    "tier": "core",
                    "forms": ["cli"],
                    "aliases": [],
                    "definition": "x",
                    "include": "x",
                    "exclude": "x",
                    "evidence_change_ids": ["prod-1-2026-12-02-a3"],
                    "rationale": "dup",
                },
            ],
            "alias_suggestions": [
                {
                    "capability_id": "subagents",
                    "suggested_alias": "delegated worker",
                    "evidence_change_ids": ["prod-2-2026-12-02-a3"],
                    "rationale": "同义表达。",
                },
                {
                    "capability_id": "nonexistent-cap",
                    "suggested_alias": "bad",
                    "evidence_change_ids": ["prod-2-2026-12-02-a3"],
                    "rationale": "invalid",
                },
            ],
        }
    )

    res = propose_capabilities(
        "2026-w49",
        apply_candidates=True,
        provider=provider,
        cache=DiskCache(fx["cache"]),
        catalog_path=fx["catalog"],
        capabilities_path=fx["capabilities"],
        changes_dir=fx["changes"],
    )
    assert res.error is None
    assert res.unmapped_count == 4
    assert len(res.candidates) == 1
    assert res.candidates[0]["id"] == "voice-barge-in"
    assert res.candidates[0]["status"] == "candidate"
    assert res.candidates[0]["evidence_change_ids"] == ["prod-1-2026-12-02-a3"]
    assert res.candidates[0]["aliases"] == ["voice interruption"]
    assert res.applied_ids == ["voice-barge-in"]
    assert len(res.alias_suggestions) == 1
    assert len(res.dropped) == 1

    # Capabilities file must remain valid under pipeline.validate and keep status=candidate
    cap_data = validate.validate_capabilities(fx["capabilities"])
    added = [c for c in cap_data["capabilities"] if c["id"] == "voice-barge-in"][0]
    assert added["status"] == "candidate"
    assert "voice-barge-in" in render_proposals_markdown(res)


def test_stage4_draft_hard_guards_and_pr_body(tmp_path: Path) -> None:
    fx = _setup_fixture_repo(tmp_path)
    # Provider intentionally violates max-2-per-product, injects a fake id, and picks an invalid capability
    provider = _FakeProvider(
        {
            "headline": "多款产品同步推进 Worktree 隔离与子 Agent 委派",
            "lede": "过去一周，Product 1 至 Product 4 集中上线隔离工作区与子 Agent 能力。",
            "featured_capability": "not-a-real-capability",
            "editorial_title_suggestion": "隔离工作区与子 Agent 正在成为标配",
            "items": [
                {"change_id": "prod-1-2026-12-02-a1", "note": "首次引入隔离工作区。"},
                {"change_id": "prod-1-2026-12-02-a2", "note": "同步支持子 Agent。"},
                {"change_id": "prod-1-2026-12-02-a3", "note": "同产品第 3 条应被硬约束截掉。"},
                {"change_id": "fake-hallucinated-id", "note": "伪造 ID 应被丢弃。"},
                {"change_id": "prod-2-2026-12-02-a1", "note": "Product 2 跟进支持隔离工作区。"},
            ],
            "commentary_prompts": ["对比 CLI 与 IDE 形态下 worktree 的落地方式"],
        }
    )

    draft, week_changes, rels, prods = generate_weekly_draft(
        "2026-w49",
        provider=provider,
        cache=DiskCache(fx["cache"]),
        catalog_path=fx["catalog"],
        capabilities_path=fx["capabilities"],
        releases_dir=fx["releases"],
        changes_dir=fx["changes"],
        firsts_path=fx["firsts"],
        weekly_dir=fx["weekly"],
    )
    assert draft.error is None
    assert draft.wrote_file is True
    assert draft.issue_number == 1
    assert draft.published == "2026-12-07"
    assert draft.featured_capability == "worktree-isolation"
    # Backfilled cleanly to MIN_WEEKLY_ITEMS (5), with max 2 per product and zero fake IDs
    assert len(draft.items) == 5
    prod_counts: dict[str, int] = {}
    for item in draft.items:
        assert item["change_id"] in week_changes
        pid = week_changes[item["change_id"]]["product"]
        prod_counts[pid] = prod_counts.get(pid, 0) + 1
    assert all(c <= 2 for c in prod_counts.values())
    assert any("exceeded max 2" in adj for adj in draft.guard_adjustments)
    assert any("unknown change_id" in adj for adj in draft.guard_adjustments)

    # Generated file passes pipeline.validate.validate_weekly
    products = catalog.load_catalog(fx["catalog"])
    cap_data = validate.validate_capabilities(fx["capabilities"])
    assert validate.validate_weekly(products, cap_data, fx["weekly"], fx["changes"]) == 1

    pr_body = render_weekly_pr_body(
        draft, week_changes_by_id=week_changes, releases_by_id=rels, products_by_id=prods
    )
    assert "M5 人工用时记录（目标 ≤ 60 分钟）" in pr_body
    assert "Stage ④ 编者按素材要点" in pr_body


def test_buttondown_render_and_safety_gates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fx = _setup_fixture_repo(tmp_path)
    weekly_file = fx["weekly"] / "2026-w49.md"
    weekly_file.write_text(
        """---
week: "2026-w49"
issue_number: 1
published: "2026-12-07"
range:
  - "2026-11-30"
  - "2026-12-06"
headline: "测试标题"
lede: "测试导语。"
featured_capability: "worktree-isolation"
editorial_title: "测试编者按"
editorial_author: "王硕"
items:
  - change_id: "prod-1-2026-12-02-a1"
    note: "事实备注。"
---

<!-- 待人工撰写编者按 -->
编者按待人工补写
""",
        encoding="utf-8",
    )

    # Dry-run succeeds even with placeholder
    dry = deliver_weekly_email(
        "2026-w49",
        mode="test",
        dry_run=True,
        weekly_dir=fx["weekly"],
        catalog_path=fx["catalog"],
        capabilities_path=fx["capabilities"],
        releases_dir=fx["releases"],
        changes_dir=fx["changes"],
    )
    assert dry["dry_run"] is True
    assert dry["has_placeholder"] is True
    assert "Added isolated worktree mode for prod-1." in dry["body"]

    # Real delivery refuses placeholder
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "test-key")
    monkeypatch.setenv("BUTTONDOWN_TEST_EMAIL", "owner@example.com")
    with pytest.raises(ButtondownError, match="placeholder"):
        deliver_weekly_email(
            "2026-w49",
            mode="test",
            weekly_dir=fx["weekly"],
            catalog_path=fx["catalog"],
            capabilities_path=fx["capabilities"],
            releases_dir=fx["releases"],
            changes_dir=fx["changes"],
        )

    # Replace placeholder with real editorial text
    weekly_file.write_text(
        weekly_file.read_text(encoding="utf-8").replace("<!-- 待人工撰写编者按 -->\n编者按待人工补写", "这是人工完成的编者按正文。"),
        encoding="utf-8",
    )

    # Public send is locked without CHRONOLOG_ALLOW_PUBLIC_SEND=1
    monkeypatch.delenv("CHRONOLOG_ALLOW_PUBLIC_SEND", raising=False)
    with pytest.raises(ButtondownError, match="locked"):
        deliver_weekly_email(
            "2026-w49",
            mode="send",
            weekly_dir=fx["weekly"],
            catalog_path=fx["catalog"],
            capabilities_path=fx["capabilities"],
            releases_dir=fx["releases"],
            changes_dir=fx["changes"],
        )

    # Test mode creates draft and sends draft ONLY to owner
    calls: list[tuple[str, str, Any]] = []

    def _fake_api(method: str, path: str, *, api_key: str, payload: Any = None) -> dict[str, Any]:
        calls.append((method, path, payload))
        if method == "GET":
            return {"results": []}
        if method == "POST" and path == "/emails":
            return {"id": "em_123"}
        return {"ok": True}

    sent = deliver_weekly_email(
        "2026-w49",
        mode="test",
        weekly_dir=fx["weekly"],
        api_requester=_fake_api,
        catalog_path=fx["catalog"],
        capabilities_path=fx["capabilities"],
        releases_dir=fx["releases"],
        changes_dir=fx["changes"],
    )
    assert sent["action"] == "sent_test_draft"
    assert sent["email_id"] == "em_123"
    assert sent["recipient"] == "owner@example.com"
    assert calls[1][0] == "POST" and calls[1][1] == "/emails" and calls[1][2]["status"] == "draft"
    assert calls[2] == ("POST", "/emails/em_123/send-draft", {"recipients": ["owner@example.com"]})

    rendered = render_weekly_email(
        weekly_file,
        catalog_path=fx["catalog"],
        capabilities_path=fx["capabilities"],
        releases_dir=fx["releases"],
        changes_dir=fx["changes"],
    )
    assert not rendered.has_placeholder
    assert "ChronoLog 第 1 期：测试标题" == rendered.subject
