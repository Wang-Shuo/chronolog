"""Unit tests for Stage 2 first-appearance detection, adjudication, merging, and validation."""

from __future__ import annotations

import pytest

from pipeline import validate
from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.firsts import (
    adjudicate_cell,
    gather_evidence,
    generate_firsts,
    merge_candidates,
    read_firsts,
    render_audit_markdown,
    write_firsts,
)
from pipeline.llm import DiskCache, LLMResponse, TokenUsage
from pipeline.process import store as change_store


def _make_release(pid: str, date: str, version: str, body: str) -> dict:
    return {
        "id": f"{pid}-{date}-{version}",
        "product": pid,
        "date": date,
        "version": version,
        "title": version,
        "url": f"https://example.com/{pid}/{version}",
        "source_type": "github_releases",
        "content_hash": "h",
        "first_seen": date,
        "body": body,
    }


def _make_change(
    pid: str,
    rel: dict,
    cid_suffix: str,
    title: str,
    quote: str,
    caps: list[str],
    *,
    level: str = "notable",
    kind: str = "launch",
    role: str = "first",
) -> dict:
    start = rel["body"].index(quote)
    return {
        "id": f"{pid}-{rel['date']}-{cid_suffix}",
        "product": pid,
        "release_id": rel["id"],
        "date": rel["date"],
        "title": title,
        "quote": quote,
        "quote_span": [start, start + len(quote)],
        "level": level,
        "kind": kind,
        "capabilities": caps,
        "role": role,
        "proposed_capabilities": [],
        "llm": {
            "model": "gpt-6-luna",
            "resolved_model": "gpt-6-luna",
            "prompt_version": "stage1-v2",
            "input_hash": "ih",
        },
    }


def test_gather_evidence_and_adjudicate_first_precoverage_reject(tmp_path):
    prod = catalog.select(catalog.load_catalog(), "claude-code")[0]
    cap_data = validate.validate_capabilities()

    releases_dir = tmp_path / "releases"
    changes_dir = tmp_path / "changes"
    firsts_path = tmp_path / "firsts.yaml"
    cache = DiskCache(tmp_path / "cache")

    r1 = _make_release(
        "claude-code",
        "2025-12-20",
        "v2.0.1",
        "Fixed an MCP timeout on startup.\nAdded Agent Teams for peer collaboration.\n",
    )
    r2 = _make_release(
        "claude-code",
        "2026-01-10",
        "v2.1.0",
        "Mentioned random voice note in docs.\n",
    )
    release_store.write_releases("claude-code", [r1, r2], releases_dir)
    c_mcp = _make_change(
        "claude-code",
        r1,
        "aaaa1111",
        "修复 MCP 启动超时",
        "Fixed an MCP timeout on startup.",
        ["mcp"],
        level="routine",
        kind="fix",
        role="evolution",
    )
    c_teams = _make_change(
        "claude-code",
        r1,
        "bbbb2222",
        "推出多 Agent 协作团队能力",
        "Added Agent Teams for peer collaboration.",
        ["agent-teams"],
        level="major",
        kind="launch",
        role="first",
    )
    c_voice = _make_change(
        "claude-code",
        r2,
        "cccc3333",
        "文档顺带提及语音笔记",
        "Mentioned random voice note in docs.",
        ["voice"],
        level="routine",
        kind="fix",
        role="evolution",
    )
    change_store.write_changes("claude-code", [c_mcp, c_teams, c_voice], changes_dir)

    cells = gather_evidence([prod], cap_data, changes_dir=changes_dir, releases_dir=releases_dir)
    assert [c.capability_id for c in cells] == ["agent-teams", "mcp", "voice"]

    class FakeStrongProvider:
        calls = 0

        def complete_json(self, **kwargs):
            self.calls += 1
            user = kwargs["user"]
            if "`agent-teams`" in user:
                data = {
                    "verdict": "first",
                    "chosen_change_id": c_teams["id"],
                    "confidence": "high",
                    "reason": "官方发布说明明确新增 Agent Teams 协作能力。",
                }
            elif "`mcp`" in user:
                data = {
                    "verdict": "pre_coverage",
                    "chosen_change_id": c_mcp["id"],
                    "confidence": "high",
                    "reason": "覆盖起点次日即为 MCP 超时修复，表明覆盖前已支持。",
                }
            else:
                data = {
                    "verdict": "reject",
                    "chosen_change_id": "",
                    "confidence": "high",
                    "reason": "仅文档顺带提及，不构成语音能力上线。",
                }
            return LLMResponse(
                model=kwargs["model"],
                resolved_model="gpt-6.2-sol",
                data=data,
                usage=TokenUsage(input_tokens=600, cached_input_tokens=400, output_tokens=80),
            )

    provider = FakeStrongProvider()
    rep = generate_firsts(
        products_arg="claude-code",
        model="gpt-6.2-sol",
        reasoning_effort="low",
        workers=2,
        provider=provider,
        cache=cache,
        releases_dir=releases_dir,
        changes_dir=changes_dir,
        firsts_path=firsts_path,
    )
    assert provider.calls == 3
    assert rep["verdict_counts"] == {"first": 1, "pre_coverage": 1, "reject": 1}
    assert len(rep["rejected"]) == 1
    assert not rep["errors"]

    rows = read_firsts(firsts_path)
    assert len(rows) == 2
    by_cap = {r["capability"]: r for r in rows}
    assert by_cap["agent-teams"]["status"] == "candidate"
    assert by_cap["agent-teams"]["proposed_status"] == "confirmed"
    assert by_cap["agent-teams"]["date"] == "2025-12-20"
    assert by_cap["mcp"]["status"] == "candidate"
    assert by_cap["mcp"]["proposed_status"] == "pre_coverage"

    # Cross-reference validation passes!
    assert validate.validate_firsts([prod], cap_data, firsts_path, changes_dir) == 2

    # Audit markdown renders cleanly with official links.
    md = render_audit_markdown(
        firsts_path=firsts_path,
        changes_dir=changes_dir,
        releases_dir=releases_dir,
    )
    assert "agent-teams" in md and "https://example.com/claude-code/v2.0.1" in md

    # Human confirmation is preserved across subsequent Stage 2 runs.
    rows[0]["status"] = "confirmed"
    rows[0].pop("proposed_status", None)
    write_firsts(rows, firsts_path)
    rep2 = generate_firsts(
        products_arg="claude-code",
        model="gpt-6.2-sol",
        reasoning_effort="low",
        workers=1,
        provider=provider,
        cache=cache,
        releases_dir=releases_dir,
        changes_dir=changes_dir,
        firsts_path=firsts_path,
    )
    assert rep2["skipped_locked"] == 1
    assert provider.calls == 3  # remaining cells hit disk cache
    assert read_firsts(firsts_path)[0]["status"] == "confirmed"


def test_adjudicate_rejects_hallucinated_change_id_on_first(tmp_path):
    prod = catalog.select(catalog.load_catalog(), "claude-code")[0]
    cap_data = validate.validate_capabilities()
    releases_dir = tmp_path / "releases"
    changes_dir = tmp_path / "changes"
    r1 = _make_release("claude-code", "2025-12-20", "v2.0.1", "Added Hooks support.")
    release_store.write_releases("claude-code", [r1], releases_dir)
    c1 = _make_change("claude-code", r1, "abcd1234", "新增 Hooks 支持", "Added Hooks support.", ["hooks"])
    change_store.write_changes("claude-code", [c1], changes_dir)

    cell = gather_evidence([prod], cap_data, changes_dir=changes_dir, releases_dir=releases_dir)[0]

    class BadIdProvider:
        def complete_json(self, **kwargs):
            return LLMResponse(
                model="gpt-6.2-sol",
                resolved_model="gpt-6.2-sol",
                data={
                    "verdict": "first",
                    "chosen_change_id": "nonexistent-id",
                    "confidence": "high",
                    "reason": "hallucinated",
                },
            )

    out = adjudicate_cell(cell, provider=BadIdProvider(), cache=None)
    assert out.verdict == "error" and "hallucinated" in (out.error or "") and out.row is None


def test_stage2_release_ids_filter_skips_untouched_cells(tmp_path):
    prod = catalog.select(catalog.load_catalog(), "claude-code")[0]
    cap_data = validate.validate_capabilities()
    releases_dir = tmp_path / "releases"
    changes_dir = tmp_path / "changes"
    firsts_path = tmp_path / "firsts.yaml"
    cache = DiskCache(tmp_path / "cache")

    r_old = _make_release("claude-code", "2025-12-20", "v2.0.1", "Mentioned voice docs.")
    r_new = _make_release("claude-code", "2026-12-08", "v2.1.350", "Added OpenTelemetry export.")
    release_store.write_releases("claude-code", [r_old, r_new], releases_dir)
    c_old = _make_change("claude-code", r_old, "aaaa1111", "文档提及语音", "Mentioned voice docs.", ["voice"])
    c_new = _make_change(
        "claude-code", r_new, "bbbb2222", "新增 OpenTelemetry 导出", "Added OpenTelemetry export.", ["telemetry"]
    )
    change_store.write_changes("claude-code", [c_old, c_new], changes_dir)

    # Filtering to r_new must evaluate ONLY telemetry (ignoring old rejected voice cell).
    cells = gather_evidence(
        [prod],
        cap_data,
        changes_dir=changes_dir,
        releases_dir=releases_dir,
        release_ids_filter={r_new["id"]},
    )
    assert [c.capability_id for c in cells] == ["telemetry"]

    class TelemetryOnlyProvider:
        def __init__(self):
            self.calls = 0

        def complete_json(self, **kwargs):
            self.calls += 1
            return LLMResponse(
                model=kwargs["model"],
                resolved_model="gpt-6.2-sol",
                data={
                    "verdict": "first",
                    "chosen_change_id": c_new["id"],
                    "confidence": "high",
                    "reason": "官方首次推出 OpenTelemetry 导出。",
                },
            )

    provider = TelemetryOnlyProvider()
    rep = generate_firsts(
        products_arg="claude-code",
        provider=provider,
        cache=cache,
        release_ids_filter={r_new["id"]},
        releases_dir=releases_dir,
        changes_dir=changes_dir,
        firsts_path=firsts_path,
    )
    assert provider.calls == 1 and rep["cells_evaluated"] == 1
    assert [r["capability"] for r in read_firsts(firsts_path)] == ["telemetry"]

    # Empty release_ids_filter makes zero calls.
    rep_empty = generate_firsts(
        products_arg="claude-code",
        provider=provider,
        cache=cache,
        release_ids_filter=set(),
        releases_dir=releases_dir,
        changes_dir=changes_dir,
        firsts_path=firsts_path,
    )
    assert provider.calls == 1 and rep_empty["cells_evaluated"] == 0


def test_validate_firsts_catches_bad_change_id_and_out_of_form(tmp_path):
    prod = catalog.select(catalog.load_catalog(), "claude-code")[0]
    cap_data = validate.validate_capabilities()
    changes_dir = tmp_path / "changes"
    firsts_path = tmp_path / "firsts.yaml"
    change_store.write_changes("claude-code", [], changes_dir)

    # Out-of-form capability (deep-research is assistant-only, claude-code is cli)
    write_firsts(
        [
            {
                "capability": "deep-research",
                "product": "claude-code",
                "status": "pre_coverage",
                "note": "invalid form",
            }
        ],
        firsts_path,
    )
    with pytest.raises(validate.DataError, match="does not apply"):
        validate.validate_firsts([prod], cap_data, firsts_path, changes_dir)

    # Nonexistent change_id when changes file exists
    write_firsts(
        [
            {
                "capability": "hooks",
                "product": "claude-code",
                "status": "confirmed",
                "change_id": "claude-code-2025-12-20-missing",
                "date": "2025-12-20",
            }
        ],
        firsts_path,
    )
    with pytest.raises(validate.DataError, match="not found"):
        validate.validate_firsts([prod], cap_data, firsts_path, changes_dir)


def test_merge_candidates_preserves_confirmed_and_precoverage():
    existing = [
        {"capability": "hooks", "product": "claude-code", "status": "confirmed", "change_id": "c1", "date": "2025-12-20"},
        {"capability": "mcp", "product": "claude-code", "status": "pre_coverage", "note": "before start"},
    ]
    cands = [
        {"capability": "hooks", "product": "claude-code", "status": "candidate", "change_id": "c2", "date": "2025-12-21"},
        {"capability": "mcp", "product": "claude-code", "status": "candidate", "change_id": "c3", "date": "2025-12-22"},
        {"capability": "skills", "product": "claude-code", "status": "candidate", "change_id": "c4", "date": "2026-01-05"},
    ]
    merged, res = merge_candidates(existing, cands)
    assert res.added == 1 and res.updated == 0 and res.preserved_human == 2
    by_cap = {r["capability"]: r for r in merged}
    assert by_cap["hooks"]["status"] == "confirmed" and by_cap["hooks"]["change_id"] == "c1"
    assert by_cap["mcp"]["status"] == "pre_coverage"
    assert by_cap["skills"]["status"] == "candidate"
