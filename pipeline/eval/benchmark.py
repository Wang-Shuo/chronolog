"""M2 evaluation benchmark: run OpenAI candidate models on sample_50 and score against gold_50.

Usage::

    python -m pipeline.eval.benchmark --models gpt-6-luna gpt-6-luna@low gpt-5.4-nano@low
"""

from __future__ import annotations

import argparse
import statistics
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.collect.common import ROOT, read_yaml, utc_timestamp, write_json
from pipeline.eval.sample import size_bucket
from pipeline.llm import (
    DEFAULT_CACHE_DIR,
    DiskCache,
    LLMProvider,
    OpenAIProvider,
    TokenUsage,
    load_dotenv,
)
from pipeline.process import guards as change_guards
from pipeline.process.extract import (
    CAPABILITIES_PATH,
    RUNS_DIR,
    ExtractionResult,
    extract_release,
    prepare_chunks,
)
from pipeline.process.schema import KINDS, LEVELS, PROMPT_VERSION, ROLES, build_system_prompt

SAMPLE_PATH = ROOT / "data" / "eval" / "sample_50.yaml"
GOLD_PATH = ROOT / "data" / "eval" / "gold_50.yaml"


def parse_model_spec(spec: str) -> tuple[str, str | None]:
    """Parse ``model`` or ``model@reasoning_effort`` into ``(model, effort)``."""
    if "@" in spec:
        model, effort = spec.split("@", 1)
        return model.strip(), effort.strip() or None
    return spec.strip(), None


def load_eval_context(
    *,
    sample_path: Path = SAMPLE_PATH,
    gold_path: Path = GOLD_PATH,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
) -> dict[str, Any]:
    products = {p.id: p for p in catalog.load_catalog(catalog_path)}
    cap_data = read_yaml(capabilities_path) or {}
    active_caps = {c["id"]: c for c in cap_data["capabilities"] if c.get("status") == "active"}
    sample_rows = (read_yaml(sample_path) or {}).get("releases") or []
    gold_rows = (read_yaml(gold_path) or {}).get("annotations") or []
    gold_by_rid = {g["release_id"]: g for g in gold_rows}

    releases_by_rid: dict[str, dict[str, Any]] = {}
    corpus_buckets: Counter[str] = Counter()
    corpus_chars = 0
    corpus_chunks = 0
    corpus_releases = 0
    for pid in products:
        for rel in release_store.read_releases(pid, releases_dir):
            body = rel.get("body") or ""
            corpus_releases += 1
            corpus_chars += len(body)
            corpus_chunks += len(prepare_chunks(body))
            corpus_buckets[size_bucket(len(body))] += 1
            if rel["id"] in gold_by_rid or any(s["release_id"] == rel["id"] for s in sample_rows):
                releases_by_rid[rel["id"]] = rel

    return {
        "products": products,
        "cap_data": cap_data,
        "active_caps": active_caps,
        "sample_rows": sample_rows,
        "gold_by_rid": gold_by_rid,
        "releases_by_rid": releases_by_rid,
        "corpus": {
            "releases": corpus_releases,
            "chars": corpus_chars,
            "chunks": corpus_chunks,
            "buckets": dict(corpus_buckets),
        },
    }


def validate_gold(ctx: dict[str, Any]) -> list[str]:
    """Return a list of schema/integrity errors for sample_50 and gold_50."""
    errors: list[str] = []
    sample_rows = ctx["sample_rows"]
    gold_by_rid = ctx["gold_by_rid"]
    releases_by_rid = ctx["releases_by_rid"]
    products = ctx["products"]
    active_caps = ctx["active_caps"]

    sample_ids = [s["release_id"] for s in sample_rows]
    if len(sample_ids) != len(set(sample_ids)):
        errors.append("sample_50.yaml contains duplicate release_id entries")
    if set(sample_ids) != set(gold_by_rid):
        missing = sorted(set(sample_ids) - set(gold_by_rid))
        extra = sorted(set(gold_by_rid) - set(sample_ids))
        if missing:
            errors.append(f"gold_50.yaml missing release_ids: {missing}")
        if extra:
            errors.append(f"gold_50.yaml has unknown release_ids: {extra}")

    for s in sample_rows:
        rid = s["release_id"]
        rel = releases_by_rid.get(rid)
        if rel is None:
            errors.append(f"{rid}: release not found in data/releases")
            continue
        prod = products.get(rel["product"])
        if prod is None:
            errors.append(f"{rid}: unknown product {rel['product']!r}")
            continue
        g = gold_by_rid.get(rid)
        if g is None:
            continue

        req = set(g.get("required_capabilities") or [])
        allw = set(g.get("allowed_capabilities") or [])
        forb = set(g.get("forbidden_capabilities") or [])
        if req & forb:
            errors.append(f"{rid}: overlap between required and forbidden: {sorted(req & forb)}")
        if allw & forb:
            errors.append(f"{rid}: overlap between allowed and forbidden: {sorted(allw & forb)}")

        for field_name in ("required_capabilities", "allowed_capabilities", "forbidden_capabilities"):
            for cid in g.get(field_name) or []:
                cap = active_caps.get(cid)
                if cap is None:
                    errors.append(f"{rid}: {field_name} references non-active capability {cid!r}")
                elif prod.form not in cap["forms"]:
                    errors.append(
                        f"{rid}: {field_name} capability {cid!r} not applicable to form {prod.form!r}"
                    )

        body_lower = (rel.get("body") or "").casefold()
        for kc in g.get("key_changes") or []:
            kcid = kc.get("id") or "?"
            match_any = kc.get("match_any") or []
            if not match_any:
                errors.append(f"{rid}/{kcid}: empty match_any")
            elif not any(str(m).casefold() in body_lower for m in match_any):
                errors.append(f"{rid}/{kcid}: none of match_any found in release body: {match_any}")
            for field_name in ("expected_caps", "allowed_extra_caps"):
                for cid in kc.get(field_name) or []:
                    cap = active_caps.get(cid)
                    if cap is None or prod.form not in cap["forms"]:
                        errors.append(f"{rid}/{kcid}: invalid {field_name} {cid!r} for form {prod.form!r}")
            for lv in kc.get("expected_levels") or []:
                if lv not in LEVELS:
                    errors.append(f"{rid}/{kcid}: invalid level {lv!r}")
            for kd in kc.get("expected_kinds") or []:
                if kd not in KINDS:
                    errors.append(f"{rid}/{kcid}: invalid kind {kd!r}")
    return errors


def verify_change_invariants(
    change: dict[str, Any],
    release: dict[str, Any],
    product: catalog.Product,
    active_caps: dict[str, dict[str, Any]],
) -> list[str]:
    """Mirror pipeline/validate.py hard constraints on a single extracted Change."""
    errs: list[str] = []
    if change.get("product") != product.id:
        errs.append("product mismatch")
    if change.get("release_id") != release["id"]:
        errs.append("release_id mismatch")
    if change.get("date") != release["date"]:
        errs.append("date mismatch")
    span = change.get("quote_span")
    quote = change.get("quote", "")
    if (
        not isinstance(span, list)
        or len(span) != 2
        or not all(isinstance(x, int) for x in span)
        or span[0] < 0
        or span[1] <= span[0]
        or release["body"][span[0] : span[1]] != quote
    ):
        errs.append("quote_not_verbatim_span")
    title = str(change.get("title", ""))
    title_err = change_guards.validate_title(title)
    if title_err:
        errs.append(title_err)
    if change.get("level") not in LEVELS:
        errs.append("invalid level")
    if change.get("kind") not in KINDS:
        errs.append("invalid kind")
    if change.get("role") not in ROLES:
        errs.append("invalid role")
    caps = change.get("capabilities")
    if not isinstance(caps, list) or len(caps) != len(set(caps)):
        errs.append("invalid capabilities list")
    else:
        for cid in caps:
            cap = active_caps.get(cid)
            if cap is None or product.form not in cap["forms"]:
                errs.append(f"invalid_or_out_of_form_cap:{cid}")
        if not caps and change.get("role") != "none":
            errs.append("empty_caps_non_none_role")
    llm = change.get("llm") or {}
    if not all(llm.get(k) for k in ("model", "prompt_version", "input_hash")):
        errs.append("missing llm provenance")
    return errs


def _matches_key_change(change: dict[str, Any], kc: dict[str, Any]) -> bool:
    quote_l = (change.get("quote") or "").casefold()
    title_l = (change.get("title") or "").casefold()
    for needle in kc.get("match_any") or []:
        n = str(needle).casefold()
        if n in quote_l or n in title_l:
            return True
    return False


def score_results(
    results_by_rid: dict[str, ExtractionResult],
    ctx: dict[str, Any],
    latencies_ms: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Compute full M2 metrics + error diagnostics from per-release ExtractionResults."""
    sample_rows = ctx["sample_rows"]
    gold_by_rid = ctx["gold_by_rid"]
    releases_by_rid = ctx["releases_by_rid"]
    products = ctx["products"]
    active_caps = ctx["active_caps"]
    corpus = ctx["corpus"]

    total_changes = 0
    raw_items = 0
    dropped_total = 0
    dropped_by_reason: Counter[str] = Counter()
    errors_total = 0
    hard_violations: list[dict[str, Any]] = []
    truncated_titles = 0

    rel_cap_tp = 0
    rel_cap_fp = 0
    req_cap_hit = 0
    req_cap_total = 0
    assign_cap_tp = 0
    assign_cap_total = 0

    false_positives: list[dict[str, Any]] = []
    false_negatives: list[dict[str, Any]] = []
    assign_fps: list[dict[str, Any]] = []

    kc_total = 0
    kc_recalled = 0
    kc_cap_exact_or_allowed = 0
    kc_cap_tp = 0
    kc_cap_pred = 0
    kc_cap_gold = 0
    kc_level_hits = 0
    kc_kind_hits = 0
    kc_misses: list[dict[str, Any]] = []
    kc_cap_mismatches: list[dict[str, Any]] = []

    traps_total = 0
    traps_passed = 0
    trap_failures: list[dict[str, Any]] = []

    no_major_total = 0
    no_major_passed = 0
    no_major_violations: list[dict[str, Any]] = []
    minimal_total = 0
    minimal_passed = 0

    bucket_costs: dict[str, list[float]] = defaultdict(list)
    total_usage = TokenUsage()
    total_cost = 0.0
    total_calls = 0
    total_cache_hits = 0
    sample_chunks = 0
    sample_chars = 0

    for s in sample_rows:
        rid = s["release_id"]
        rel = releases_by_rid[rid]
        prod = products[rel["product"]]
        gold = gold_by_rid[rid]
        res = results_by_rid[rid]

        body = rel.get("body") or ""
        sample_chars += len(body)
        sample_chunks += len(prepare_chunks(body))
        bucket_costs[size_bucket(len(body))].append(res.cost_usd)

        total_cost += res.cost_usd
        total_calls += res.calls
        total_cache_hits += res.cache_hits
        total_usage = TokenUsage(
            input_tokens=total_usage.input_tokens + res.usage.input_tokens,
            cached_input_tokens=total_usage.cached_input_tokens + res.usage.cached_input_tokens,
            output_tokens=total_usage.output_tokens + res.usage.output_tokens,
            reasoning_tokens=total_usage.reasoning_tokens + res.usage.reasoning_tokens,
        )

        raw_items += res.raw_item_count
        errors_total += len(res.errors)
        for d in res.dropped:
            dropped_total += 1
            dropped_by_reason[d.reason] += 1

        changes = res.changes
        total_changes += len(changes)
        for ch in changes:
            errs = verify_change_invariants(ch, rel, prod, active_caps)
            if errs:
                hard_violations.append({"release_id": rid, "change_id": ch.get("id"), "errors": errs})
            title = str(ch.get("title", "")).rstrip()
            if title.endswith("…") or title.endswith("..."):
                truncated_titles += 1

        req = set(gold.get("required_capabilities") or [])
        allw = set(gold.get("allowed_capabilities") or [])
        valid_caps = req | allw
        forb = set(gold.get("forbidden_capabilities") or [])
        key_changes = gold.get("key_changes") or []

        pred_caps_to_sample: dict[str, dict[str, Any]] = {}
        for ch in changes:
            matched_kcs = [kc for kc in key_changes if _matches_key_change(ch, kc)]
            for cid in ch.get("capabilities") or []:
                pred_caps_to_sample.setdefault(cid, ch)
                assign_cap_total += 1
                if cid not in valid_caps:
                    assign_fps.append(
                        {
                            "release_id": rid,
                            "product": prod.id,
                            "cap": cid,
                            "reason": "not_in_release_gold",
                            "title": ch.get("title"),
                            "quote": (ch.get("quote") or "")[:140],
                        }
                    )
                elif matched_kcs and not any(
                    cid in (set(kc.get("expected_caps") or []) | set(kc.get("allowed_extra_caps") or []))
                    for kc in matched_kcs
                ):
                    assign_fps.append(
                        {
                            "release_id": rid,
                            "product": prod.id,
                            "cap": cid,
                            "reason": "wrong_cap_on_key_change",
                            "key_change": [kc["id"] for kc in matched_kcs],
                            "title": ch.get("title"),
                            "quote": (ch.get("quote") or "")[:140],
                        }
                    )
                else:
                    assign_cap_tp += 1

        pred_caps = set(pred_caps_to_sample)
        rel_cap_tp += len(pred_caps & valid_caps)
        rel_cap_fp += len(pred_caps - valid_caps)
        for cid in sorted(pred_caps - valid_caps):
            ch = pred_caps_to_sample[cid]
            false_positives.append(
                {
                    "release_id": rid,
                    "product": prod.id,
                    "cap": cid,
                    "title": ch.get("title"),
                    "quote": (ch.get("quote") or "")[:160],
                }
            )

        req_cap_total += len(req)
        req_cap_hit += len(pred_caps & req)
        for cid in sorted(req - pred_caps):
            false_negatives.append({"release_id": rid, "product": prod.id, "missing_cap": cid})

        for fcid in sorted(forb):
            traps_total += 1
            if fcid not in pred_caps:
                traps_passed += 1
            else:
                ch = pred_caps_to_sample[fcid]
                trap_failures.append(
                    {
                        "release_id": rid,
                        "product": prod.id,
                        "forbidden_cap": fcid,
                        "title": ch.get("title"),
                        "quote": (ch.get("quote") or "")[:160],
                    }
                )

        if gold.get("expect_no_major"):
            no_major_total += 1
            majors = [ch for ch in changes if ch.get("level") == "major"]
            if not majors:
                no_major_passed += 1
            else:
                no_major_violations.append(
                    {"release_id": rid, "product": prod.id, "majors": [m["title"] for m in majors]}
                )
        if gold.get("expect_empty_or_minimal"):
            minimal_total += 1
            if len(changes) <= 2 and not any(ch.get("level") == "major" for ch in changes):
                minimal_passed += 1

        for kc in key_changes:
            kc_total += 1
            matched = [ch for ch in changes if _matches_key_change(ch, kc)]
            if not matched:
                kc_misses.append({"release_id": rid, "product": prod.id, "key_change": kc["id"]})
                continue
            kc_recalled += 1
            exp_caps = set(kc.get("expected_caps") or [])
            allw_extra = set(kc.get("allowed_extra_caps") or [])
            kc_valid = exp_caps | allw_extra
            got_caps = set().union(*(set(ch.get("capabilities") or []) for ch in matched))
            if exp_caps.issubset(got_caps) and got_caps.issubset(kc_valid):
                kc_cap_exact_or_allowed += 1
            else:
                kc_cap_mismatches.append(
                    {
                        "release_id": rid,
                        "product": prod.id,
                        "key_change": kc["id"],
                        "expected": sorted(exp_caps),
                        "allowed_extra": sorted(allw_extra),
                        "got": sorted(got_caps),
                        "titles": [ch["title"] for ch in matched],
                    }
                )
            kc_cap_tp += len(got_caps & kc_valid)
            kc_cap_pred += len(got_caps)
            kc_cap_gold += len(exp_caps)
            if any(ch.get("level") in set(kc.get("expected_levels") or []) for ch in matched):
                kc_level_hits += 1
            if any(ch.get("kind") in set(kc.get("expected_kinds") or []) for ch in matched):
                kc_kind_hits += 1

    def _ratio(num: int, den: int) -> float:
        return round(num / den, 4) if den else 1.0

    rel_prec = _ratio(rel_cap_tp, rel_cap_tp + rel_cap_fp)
    req_rec = _ratio(req_cap_hit, req_cap_total)
    rel_f1 = round(2 * rel_prec * req_rec / (rel_prec + req_rec), 4) if (rel_prec + req_rec) else 0.0
    assign_prec = _ratio(assign_cap_tp, assign_cap_total)

    # Stratified size-bucket projection for all 3,919 releases (unbiased w.r.t. oversampled mega/long).
    stratified_cost = 0.0
    bucket_breakdown: dict[str, dict[str, Any]] = {}
    for bucket, corpus_cnt in sorted(corpus["buckets"].items()):
        costs = bucket_costs.get(bucket) or []
        avg_cost = sum(costs) / len(costs) if costs else 0.0
        est = avg_cost * corpus_cnt
        stratified_cost += est
        bucket_breakdown[bucket] = {
            "sample_n": len(costs),
            "corpus_n": corpus_cnt,
            "avg_cost_usd": round(avg_cost, 6),
            "projected_cost_usd": round(est, 4),
        }

    chunk_scaled_cost = total_cost * (corpus["chunks"] / sample_chunks) if sample_chunks else 0.0
    lat_values = list((latencies_ms or {}).values())

    return {
        "counts": {
            "releases": len(sample_rows),
            "sample_chars": sample_chars,
            "sample_chunks": sample_chunks,
            "raw_items": raw_items,
            "accepted_changes": total_changes,
            "dropped_total": dropped_total,
            "dropped_by_reason": dict(dropped_by_reason),
            "errors": errors_total,
        },
        "hard_constraints": {
            "pass_rate": _ratio(total_changes - len(hard_violations), total_changes),
            "violations": len(hard_violations),
            "truncated_titles": truncated_titles,
            "raw_verbatim_pass_rate": _ratio(
                raw_items - dropped_by_reason.get("quote_not_verbatim", 0), raw_items
            ),
            "raw_accept_rate": _ratio(raw_items - dropped_total, raw_items),
        },
        "capabilities": {
            "release_precision": rel_prec,
            "release_tp": rel_cap_tp,
            "release_fp": rel_cap_fp,
            "required_recall": req_rec,
            "required_hit": req_cap_hit,
            "required_total": req_cap_total,
            "f1": rel_f1,
            "assignment_precision": assign_prec,
            "assignment_tp": assign_cap_tp,
            "assignment_total": assign_cap_total,
        },
        "key_changes": {
            "total": kc_total,
            "recalled": kc_recalled,
            "recall": _ratio(kc_recalled, kc_total),
            "cap_exact_or_allowed_rate": _ratio(kc_cap_exact_or_allowed, kc_recalled),
            "cap_precision": _ratio(kc_cap_tp, kc_cap_pred),
            "level_agreement": _ratio(kc_level_hits, kc_recalled),
            "kind_agreement": _ratio(kc_kind_hits, kc_recalled),
        },
        "traps": {
            "total": traps_total,
            "passed": traps_passed,
            "pass_rate": _ratio(traps_passed, traps_total),
        },
        "hygiene": {
            "no_major_passed": no_major_passed,
            "no_major_total": no_major_total,
            "minimal_passed": minimal_passed,
            "minimal_total": minimal_total,
        },
        "cost_and_latency": {
            "calls": total_calls,
            "cache_hits": total_cache_hits,
            "usage": total_usage.to_dict(),
            "prompt_cache_hit_ratio": _ratio(total_usage.cached_input_tokens, total_usage.input_tokens),
            "reasoning_token_ratio": _ratio(total_usage.reasoning_tokens, total_usage.output_tokens),
            "sample_cost_usd": round(total_cost, 6),
            "projected_full_backfill_stratified_usd": round(stratified_cost, 4),
            "projected_full_backfill_chunk_scaled_usd": round(chunk_scaled_cost, 4),
            "corpus_releases": corpus["releases"],
            "corpus_chunks": corpus["chunks"],
            "bucket_breakdown": bucket_breakdown,
            "median_release_ms": int(statistics.median(lat_values)) if lat_values else 0,
            "p95_release_ms": (
                int(sorted(lat_values)[min(len(lat_values) - 1, int(len(lat_values) * 0.95))])
                if lat_values
                else 0
            ),
        },
        "diagnostics": {
            "hard_violations": hard_violations,
            "trap_failures": trap_failures,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "assignment_fps": assign_fps,
            "kc_misses": kc_misses,
            "kc_cap_mismatches": kc_cap_mismatches,
            "no_major_violations": no_major_violations,
        },
    }


def run_benchmark(
    model_specs: list[str],
    *,
    workers: int = 6,
    use_cache: bool = True,
    provider: LLMProvider | None = None,
    cache: DiskCache | None = None,
    sample_path: Path = SAMPLE_PATH,
    gold_path: Path = GOLD_PATH,
    save_dir: Path | None = RUNS_DIR,
) -> dict[str, Any]:
    load_dotenv()
    ctx = load_eval_context(sample_path=sample_path, gold_path=gold_path)
    gold_errors = validate_gold(ctx)
    if gold_errors:
        raise ValueError("Invalid gold_50.yaml:\n" + "\n".join(f"  - {e}" for e in gold_errors))

    sys_prompt = build_system_prompt(ctx["cap_data"])
    llm_provider = provider or OpenAIProvider()
    disk_cache = cache if cache is not None else DiskCache(DEFAULT_CACHE_DIR)

    runs: list[dict[str, Any]] = []
    for spec in model_specs:
        model, effort = parse_model_spec(spec)
        t_start = time.monotonic()
        results_by_rid: dict[str, ExtractionResult] = {}
        latencies_ms: dict[str, int] = {}

        # Warm the prompt cache with release #1 before fanning out across workers.
        sample_rows = ctx["sample_rows"]

        def _exec_one(row: dict[str, Any]) -> tuple[str, ExtractionResult, int]:
            rid = row["release_id"]
            rel = ctx["releases_by_rid"][rid]
            prod = ctx["products"][rel["product"]]
            t0 = time.monotonic()
            res = extract_release(
                rel,
                product=prod,
                capabilities_data=ctx["cap_data"],
                provider=llm_provider,
                model=model,
                system_prompt=sys_prompt,
                prompt_version=PROMPT_VERSION,
                cache=disk_cache,
                use_cache=use_cache,
                reasoning_effort=effort,
            )
            return rid, res, int((time.monotonic() - t0) * 1000)

        first_rid, first_res, first_ms = _exec_one(sample_rows[0])
        results_by_rid[first_rid] = first_res
        latencies_ms[first_rid] = first_ms

        rest = sample_rows[1:]
        if workers > 1 and len(rest) > 1:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for rid, res, ms in pool.map(_exec_one, rest):
                    results_by_rid[rid] = res
                    latencies_ms[rid] = ms
        else:
            for row in rest:
                rid, res, ms = _exec_one(row)
                results_by_rid[rid] = res
                latencies_ms[rid] = ms

        wall_sec = round(time.monotonic() - t_start, 2)
        report = score_results(results_by_rid, ctx, latencies_ms)
        entry = {
            "spec": spec,
            "model": model,
            "reasoning_effort": effort,
            "prompt_version": PROMPT_VERSION,
            "wall_sec": wall_sec,
            "finished_at": utc_timestamp(),
            "report": report,
        }
        runs.append(entry)
        if save_dir is not None:
            safe_spec = spec.replace("/", "_").replace("@", "__")
            write_json(save_dir / f"eval-{PROMPT_VERSION}-{safe_spec}.json", entry)

    return {"prompt_version": PROMPT_VERSION, "runs": runs}


def format_summary_table(benchmark_out: dict[str, Any]) -> str:
    header = (
        f"{'Model Spec':22} {'Chg':>4} {'Drop':>4} {'Hard':>6} {'Verb':>6} "
        f"{'RelP':>6} {'ReqR':>6} {'F1':>6} {'AsgnP':>6} {'Trap':>6} "
        f"{'KCRec':>6} {'KCLvl':>6} {'50$':>7} {'3919$':>7} {'Wall':>6}"
    )
    lines = [header, "-" * len(header)]
    for run in benchmark_out["runs"]:
        r = run["report"]
        c = r["counts"]
        h = r["hard_constraints"]
        cap = r["capabilities"]
        kc = r["key_changes"]
        tr = r["traps"]
        cl = r["cost_and_latency"]
        lines.append(
            f"{run['spec']:22} "
            f"{c['accepted_changes']:4d} "
            f"{c['dropped_total']:4d} "
            f"{h['pass_rate']*100:5.1f}% "
            f"{h['raw_verbatim_pass_rate']*100:5.1f}% "
            f"{cap['release_precision']*100:5.1f}% "
            f"{cap['required_recall']*100:5.1f}% "
            f"{cap['f1']*100:5.1f}% "
            f"{cap['assignment_precision']*100:5.1f}% "
            f"{tr['passed']:2d}/{tr['total']:<3d} "
            f"{kc['recall']*100:5.1f}% "
            f"{kc['level_agreement']*100:5.1f}% "
            f"${cl['sample_cost_usd']:6.4f} "
            f"${cl['projected_full_backfill_stratified_usd']:6.2f} "
            f"{run['wall_sec']:5.1f}s"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.eval.benchmark", description=__doc__)
    parser.add_argument(
        "--models",
        nargs="+",
        required=True,
        help="Model specs like gpt-6-luna gpt-6-luna@low gpt-5.4-nano@low",
    )
    parser.add_argument("--workers", type=int, default=6, help="concurrent workers (default: 6)")
    parser.add_argument("--no-cache", action="store_true", help="bypass disk cache")
    parser.add_argument("--show-errors", action="store_true", help="print FP/FN/trap diagnostics")
    args = parser.parse_args(argv)

    out = run_benchmark(args.models, workers=args.workers, use_cache=not args.no_cache)
    print(format_summary_table(out))
    if args.show_errors:
        for run in out["runs"]:
            d = run["report"]["diagnostics"]
            print(f"\n=== Diagnostics: {run['spec']} ===")
            print(f"Trap failures ({len(d['trap_failures'])}):")
            for x in d["trap_failures"]:
                print(f"  TRAP {x['product']}/{x['forbidden_cap']}: {x['title']} | {x['quote']}")
            print(f"Release FPs ({len(d['false_positives'])}):")
            for x in d["false_positives"][:25]:
                print(f"  FP   {x['product']}/{x['cap']}: {x['title']} | {x['quote']}")
            print(f"Required FNs ({len(d['false_negatives'])}):")
            for x in d["false_negatives"][:25]:
                print(f"  FN   {x['product']}/{x['missing_cap']} ({x['release_id']})")
            print(f"Key-change cap mismatches ({len(d['kc_cap_mismatches'])}):")
            for x in d["kc_cap_mismatches"][:15]:
                print(
                    f"  KC   {x['product']}/{x['key_change']}: exp={x['expected']} "
                    f"got={x['got']} titles={x['titles']}"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
