"""Unit tests for Stage 1 extraction, hard guards, chunking, overrides, and change validation."""

from __future__ import annotations

import pytest

from pipeline import validate
from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.llm import DiskCache, LLMError, LLMResponse, TokenUsage
from pipeline.process import (
    extract_release,
    guard_changes,
    locate_verbatim_quote,
    prepare_chunks,
)
from pipeline.process import store as change_store


def claude_code_product() -> catalog.Product:
    return catalog.select(catalog.load_catalog(), "claude-code")[0]


def sample_release(body: str, rid: str = "claude-code-2026-10-31-v2-1-316-test") -> dict:
    return {
        "id": rid,
        "product": "claude-code",
        "date": "2026-10-31",
        "version": "v2.1.316",
        "title": "v2.1.316",
        "url": "https://github.com/anthropics/claude-code/releases/tag/v2.1.316",
        "source_type": "github_releases",
        "content_hash": "abc123",
        "first_seen": "2026-10-31",
        "body": body,
    }


def active_caps() -> dict[str, dict]:
    return {c["id"]: c for c in validate.validate_capabilities()["capabilities"] if c["status"] == "active"}


def test_locate_verbatim_quote_handles_exact_duplicates_and_crlf():
    body = "First line.\r\nSecond line with detail.\r\nFirst line.\r\n"
    claimed: set[tuple[int, int]] = set()
    q1, s1 = locate_verbatim_quote(body, "First line.", claimed_spans=claimed)
    assert body[s1[0]:s1[1]] == q1 == "First line."
    claimed.add((s1[0], s1[1]))

    q2, s2 = locate_verbatim_quote(body, "First line.", claimed_spans=claimed)
    assert s2[0] > s1[0] and body[s2[0]:s2[1]] == q2

    # LLM outputs LF for a multi-line quote against a CRLF body: exact raw slice must match.
    qm, sm = locate_verbatim_quote(body, "First line.\nSecond line with detail.")
    assert body[sm[0]:sm[1]] == qm
    assert "\r\n" in qm

    # Paraphrased text must be rejected.
    assert locate_verbatim_quote(body, "Second line with details.") is None


def test_guard_changes_enforces_all_hard_constraints():
    body = (
        "Deprecated fast mode for Opus 4.8 as of October 30, 2026.\n"
        "Added Hooks support for PreToolUse and PostToolUse events.\n"
        "Introduced new billing credits for enterprise teams.\n"
    )
    rel = sample_release(body)
    prod = claude_code_product()
    meta = {"model": "gpt-6-luna", "resolved_model": "gpt-6-luna", "prompt_version": "stage1-v1", "input_hash": "h1"}

    raw = [
        # Valid item with valid active cap + unknown cap (demoted) + out-of-form cap (deep-research stripped)
        {
            "title": "新增 PreToolUse 与 PostToolUse 生命周期 Hooks",
            "quote": "Added Hooks support for PreToolUse and PostToolUse events.",
            "level": "major",
            "kind": "launch",
            "capabilities": ["hooks", "deep-research", "brand-new-cap"],
            "role": "first",
            "proposed_capabilities": [],
        },
        # Paraphrased quote -> must be dropped
        {
            "title": "弃用 Opus 4.8 快速模式",
            "quote": "Fast mode for Opus 4.8 is now deprecated.",
            "level": "notable",
            "kind": "deprecation",
            "capabilities": ["fast-mode"],
            "role": "evolution",
            "proposed_capabilities": [],
        },
        # Truncated title -> must be dropped
        {
            "title": "新增企业团队计费额度…",
            "quote": "Introduced new billing credits for enterprise teams.",
            "level": "notable",
            "kind": "pricing",
            "capabilities": [],
            "role": "first",
            "proposed_capabilities": [],
        },
        # Valid non-capability item -> role forced to 'none'
        {
            "title": "企业团队新增计费额度",
            "quote": "Introduced new billing credits for enterprise teams.",
            "level": "notable",
            "kind": "pricing",
            "capabilities": [],
            "role": "first",
            "proposed_capabilities": [],
        },
    ]

    res = guard_changes(raw, release=rel, product=prod, active_caps=active_caps(), llm_meta=meta)
    assert len(res.changes) == 2
    assert [d.reason for d in res.dropped] == ["quote_not_verbatim", "invalid_title"]

    c0, c1 = res.changes
    assert c0["date"] == "2026-10-31"
    assert c0["capabilities"] == ["hooks"]
    assert c0["proposed_capabilities"] == ["brand-new-cap"]
    assert c0["role"] == "first"
    assert body[c0["quote_span"][0]:c0["quote_span"][1]] == c0["quote"]

    assert c1["capabilities"] == []
    assert c1["role"] == "none"
    assert any("out" in w or "not applicable" in w for w in res.warnings)
    assert any("unknown capability" in w for w in res.warnings)


def test_prepare_chunks_preserves_short_bodies_and_filters_noise_in_mega_bodies():
    assert prepare_chunks("   ") == []
    assert prepare_chunks("Short release") == ["Short release"]

    lines = ["## What's Changed"]
    lines.extend(f"* refactor(core): internal cleanup {i}" for i in range(400))
    lines.append("* feat(agent): add worktree isolation for parallel runs")
    mega = "\n".join(lines)
    chunks = prepare_chunks(mega, max_chars=2000)
    assert len(chunks) == 1
    assert "refactor(core)" not in chunks[0]
    assert "feat(agent): add worktree isolation for parallel runs" in chunks[0]


def test_extract_release_retries_once_and_uses_cache(tmp_path):
    body = "Added `/compact` command to summarize long sessions automatically."
    rel = sample_release(body)
    prod = claude_code_product()
    caps = validate.validate_capabilities()
    cache = DiskCache(tmp_path)

    class FlakyProvider:
        calls = 0

        def complete_json(self, **kwargs):
            self.calls += 1
            if self.calls == 1:
                raise LLMError("transient malformed JSON")
            return LLMResponse(
                model=kwargs["model"],
                resolved_model="gpt-6-luna-test",
                data={
                    "changes": [
                        {
                            "title": "新增 /compact 命令自动压缩长会话",
                            "quote": body,
                            "level": "notable",
                            "kind": "launch",
                            "capabilities": ["context-compaction"],
                            "role": "first",
                            "proposed_capabilities": [],
                        }
                    ]
                },
                usage=TokenUsage(input_tokens=500, cached_input_tokens=0, output_tokens=100),
            )

    provider = FlakyProvider()
    r1 = extract_release(rel, product=prod, capabilities_data=caps, provider=provider, model="gpt-6-luna", cache=cache)
    assert provider.calls == 2 and not r1.errors and len(r1.changes) == 1 and r1.cache_hits == 0

    # Second run must hit disk cache with zero new provider calls.
    r2 = extract_release(rel, product=prod, capabilities_data=caps, provider=provider, model="gpt-6-luna", cache=cache)
    assert provider.calls == 2 and r2.cache_hits == 1 and r2.changes == r1.changes

    # Different reasoning_effort must use a separate cache key.
    r3 = extract_release(
        rel,
        product=prod,
        capabilities_data=caps,
        provider=provider,
        model="gpt-6-luna",
        reasoning_effort="low",
        cache=cache,
    )
    assert provider.calls == 3 and r3.cache_hits == 0


def test_change_store_preserves_overrides_and_validates(tmp_path):
    body = "Added `/compact` command to summarize long sessions automatically."
    rel = sample_release(body)
    prod = claude_code_product()
    cap_data = validate.validate_capabilities()

    releases_dir = tmp_path / "releases"
    changes_dir = tmp_path / "changes"
    release_store.write_releases("claude-code", [rel], releases_dir)

    meta = {"model": "gpt-6-luna", "resolved_model": "gpt-6-luna", "prompt_version": "stage1-v1", "input_hash": "h1"}
    guarded = guard_changes(
        [
            {
                "title": "新增 /compact 自动压缩",
                "quote": body,
                "level": "routine",
                "kind": "launch",
                "capabilities": ["context-compaction"],
                "role": "first",
                "proposed_capabilities": [],
            }
        ],
        release=rel,
        product=prod,
        active_caps=active_caps(),
        llm_meta=meta,
    )
    cid = guarded.changes[0]["id"]
    overrides = {
        cid: {
            "level": "major",
            "title": "推出 /compact 长会话自动压缩能力",
            "reviewed_by": "author",
            "reviewed_at": "2026-12-07",
        }
    }

    res = change_store.merge_for_releases("claude-code", {rel["id"]}, guarded.changes, overrides=overrides, root=changes_dir)
    assert res.written_changes == 1 and res.changed_file
    rows = change_store.read_changes("claude-code", changes_dir)
    assert rows[0]["level"] == "major"
    assert rows[0]["review"]["status"] == "human"

    # Full data validation passes on valid change store.
    assert validate.validate_changes([prod], cap_data, releases_dir, changes_dir) == 1

    # Tampering with quote fails validation.
    rows[0]["quote"] = "tampered quote"
    change_store.write_changes("claude-code", rows, changes_dir)
    with pytest.raises(validate.DataError, match="not verbatim"):
        validate.validate_changes([prod], cap_data, releases_dir, changes_dir)
