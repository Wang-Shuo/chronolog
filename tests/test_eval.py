"""Tests for the M2 50-release evaluation sample, gold annotations, and benchmark scoring."""

from __future__ import annotations

from pipeline.collect.catalog import Product
from pipeline.eval.benchmark import (
    load_eval_context,
    parse_model_spec,
    score_results,
    validate_gold,
)
from pipeline.llm.provider import TokenUsage
from pipeline.process.extract import ExtractionResult
from pipeline.process.guards import DroppedItem


def test_sample_50_and_gold_50_integrity():
    ctx = load_eval_context()
    assert len(ctx["sample_rows"]) == 50
    assert len(ctx["gold_by_rid"]) == 50
    errors = validate_gold(ctx)
    assert errors == [], f"gold_50.yaml validation errors:\n" + "\n".join(errors)

    # All 22 products and all 6 forms are represented.
    sample_products = {row["product"] for row in ctx["sample_rows"]}
    sample_forms = {row["form"] for row in ctx["sample_rows"]}
    assert sample_products == set(ctx["products"])
    assert sample_forms == {"cli", "ide", "desktop", "cloud", "orchestrator", "assistant"}


def test_parse_model_spec():
    assert parse_model_spec("gpt-6-luna") == ("gpt-6-luna", None)
    assert parse_model_spec("gpt-6-luna@low") == ("gpt-6-luna", "low")
    assert parse_model_spec("gpt-5.4-nano@minimal") == ("gpt-5.4-nano", "minimal")


def test_score_results_precision_recall_and_traps():
    prod = Product(
        id="demo",
        name="Demo",
        vendor="V",
        form="cli",
        group="coding",
        color="#112233",
        source={"type": "github_releases", "repo": "a/b"},
        coverage={"start": "2026-01-01", "completeness": "full"},
    )
    body = "Added MCP server support.\nFixed a memory leak in the HTTP client."
    rel = {
        "id": "demo-1",
        "product": "demo",
        "date": "2026-05-01",
        "version": "1.0.0",
        "title": "1.0.0",
        "url": "https://example.com/1",
        "body": body,
    }
    active_caps = {
        "mcp": {"id": "mcp", "forms": ["cli"], "status": "active"},
        "memory": {"id": "memory", "forms": ["cli"], "status": "active"},
    }
    ctx = {
        "products": {"demo": prod},
        "active_caps": active_caps,
        "sample_rows": [{"release_id": "demo-1", "product": "demo", "form": "cli"}],
        "releases_by_rid": {"demo-1": rel},
        "gold_by_rid": {
            "demo-1": {
                "release_id": "demo-1",
                "required_capabilities": ["mcp"],
                "allowed_capabilities": [],
                "forbidden_capabilities": ["memory"],
                "key_changes": [
                    {
                        "id": "mcp-add",
                        "match_any": ["MCP server"],
                        "expected_caps": ["mcp"],
                        "expected_levels": ["notable"],
                        "expected_kinds": ["launch"],
                    }
                ],
            }
        },
        "corpus": {"releases": 100, "chars": 10000, "chunks": 100, "buckets": {"short": 100}},
    }

    # Case 1: Perfect prediction (catches mcp, ignores RAM memory leak).
    good_quote = "Added MCP server support."
    start = body.index(good_quote)
    res_good = ExtractionResult(
        release_id="demo-1",
        product="demo",
        raw_item_count=1,
        calls=1,
        cost_usd=0.001,
        usage=TokenUsage(input_tokens=100, cached_input_tokens=80, output_tokens=40),
        changes=[
            {
                "id": "demo-2026-05-01-abcd1234",
                "product": "demo",
                "release_id": "demo-1",
                "date": "2026-05-01",
                "title": "Demo 新增 MCP 服务器接入支持",
                "quote": good_quote,
                "quote_span": [start, start + len(good_quote)],
                "level": "notable",
                "kind": "launch",
                "capabilities": ["mcp"],
                "role": "first",
                "proposed_capabilities": [],
                "llm": {"model": "m", "prompt_version": "v1", "input_hash": "h"},
            }
        ],
    )
    rep = score_results({"demo-1": res_good}, ctx, {"demo-1": 250})
    assert rep["hard_constraints"]["pass_rate"] == 1.0
    assert rep["hard_constraints"]["truncated_titles"] == 0
    assert rep["capabilities"]["release_precision"] == 1.0
    assert rep["capabilities"]["required_recall"] == 1.0
    assert rep["traps"]["pass_rate"] == 1.0
    assert rep["key_changes"]["recall"] == 1.0
    assert rep["cost_and_latency"]["projected_full_backfill_stratified_usd"] == 0.1

    # Case 2: Falls for the RAM memory trap.
    bad_quote = "Fixed a memory leak in the HTTP client."
    bstart = body.index(bad_quote)
    res_bad = ExtractionResult(
        release_id="demo-1",
        product="demo",
        raw_item_count=3,
        dropped=[DroppedItem(reason="quote_not_verbatim", raw={"title": "x", "quote": "hallucinated"})],
        changes=[
            res_good.changes[0],
            {
                "id": "demo-2026-05-01-ef567890",
                "product": "demo",
                "release_id": "demo-1",
                "date": "2026-05-01",
                "title": "修复 HTTP 客户端内存泄漏",
                "quote": bad_quote,
                "quote_span": [bstart, bstart + len(bad_quote)],
                "level": "routine",
                "kind": "fix",
                "capabilities": ["memory"],
                "role": "evolution",
                "proposed_capabilities": [],
                "llm": {"model": "m", "prompt_version": "v1", "input_hash": "h"},
            },
        ],
    )
    rep_bad = score_results({"demo-1": res_bad}, ctx)
    assert rep_bad["capabilities"]["release_precision"] == 0.5
    assert rep_bad["traps"]["pass_rate"] == 0.0
    assert len(rep_bad["diagnostics"]["trap_failures"]) == 1
    assert rep_bad["hard_constraints"]["raw_verbatim_pass_rate"] == round(2 / 3, 4)
