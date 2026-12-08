"""Stage 1 extractor: split official releases into guarded Change records."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pipeline.collect import catalog
from pipeline.collect import store as release_store
from pipeline.collect.common import ROOT, content_hash, read_yaml, utc_timestamp, write_json
from pipeline.llm import (
    DEFAULT_CACHE_DIR,
    DiskCache,
    LLMError,
    LLMProvider,
    OpenAIProvider,
    TokenUsage,
    estimate_cost_usd,
    load_dotenv,
)
from pipeline.process import store as change_store
from pipeline.process.guards import DroppedItem, guard_changes
from pipeline.process.schema import (
    PROMPT_VERSION,
    STAGE1_SCHEMA,
    build_system_prompt,
    build_user_prompt,
)
CAPABILITIES_PATH = ROOT / "data" / "capabilities.yaml"
RUNS_DIR = ROOT / "_runs"
DEFAULT_FAST_MODEL = "gpt-6-luna"
DEFAULT_REASONING_EFFORT = "medium"
MAX_CHUNK_CHARS = 14000
NOISE_LINE_RE = re.compile(
    r"^\s*[-*]\s+(?:refactor|chore|ci|test|tests|build|style|lint|deps)(?:\([^)]*\))?[:\s]",
    re.I,
)
HEADING_RE = re.compile(r"^#{1,4}\s+\S")


def prepare_chunks(body: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split a release body into verbatim line chunks within ``max_chars``.

    Short releases (95% of the archive) are returned untouched as a single chunk.
    Only mega-releases (> ``max_chars``) drop obvious internal conventional-commit
    noise lines (``refactor:``, ``chore:``, ``ci:``, ``test:``) before splitting
    on line boundaries so every kept line remains a verbatim substring of ``body``.
    """
    if not body or not body.strip():
        return []
    if len(body) <= max_chars:
        return [body]

    raw_lines = body.splitlines()
    kept = [line for line in raw_lines if not NOISE_LINE_RE.match(line)]
    lines = kept if any(ln.strip() for ln in kept) else raw_lines

    chunks: list[str] = []
    buf: list[str] = []
    buf_len = 0
    current_heading: str | None = None

    for line in lines:
        if HEADING_RE.match(line):
            current_heading = line
        # Single pathological line longer than max_chars: keep intact in its own chunk.
        add_len = len(line) + (1 if buf else 0)
        if buf and buf_len + add_len > max_chars:
            chunks.append("\n".join(buf))
            buf = [current_heading] if (current_heading and current_heading != line) else []
            buf_len = len(buf[0]) if buf else 0
        buf.append(line)
        buf_len += len(line) + (1 if len(buf) > 1 else 0)
    if buf:
        chunks.append("\n".join(buf))
    return chunks


@dataclass
class ExtractionResult:
    release_id: str
    product: str
    changes: list[dict[str, Any]] = field(default_factory=list)
    dropped: list[DroppedItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[dict[str, str]] = field(default_factory=list)
    usage: TokenUsage = field(default_factory=TokenUsage)
    cost_usd: float = 0.0
    calls: int = 0
    cache_hits: int = 0
    raw_item_count: int = 0


def _sum_usage(a: TokenUsage, b: TokenUsage) -> TokenUsage:
    return TokenUsage(
        input_tokens=a.input_tokens + b.input_tokens,
        cached_input_tokens=a.cached_input_tokens + b.cached_input_tokens,
        output_tokens=a.output_tokens + b.output_tokens,
        reasoning_tokens=a.reasoning_tokens + b.reasoning_tokens,
    )


def _call_chunk(
    *,
    provider: LLMProvider,
    model: str,
    system_prompt: str,
    user_prompt: str,
    prompt_version: str,
    cache: DiskCache | None,
    use_cache: bool,
    reasoning_effort: str | None,
) -> tuple[dict[str, Any], str, str, TokenUsage, bool]:
    """Run one chunk with disk caching and a single retry on invalid structure."""
    cache_model = f"{model}@{reasoning_effort}" if reasoning_effort else model
    input_hash = content_hash(system_prompt, user_prompt)
    if use_cache and cache is not None:
        cached = cache.get(cache_model, prompt_version, input_hash)
        if cached is not None and isinstance(cached.get("data"), dict):
            return (
                cached["data"],
                str(cached.get("resolved_model") or model),
                input_hash,
                TokenUsage.from_dict(cached.get("usage")),
                True,
            )

    last_exc: Exception | None = None
    for _attempt in range(2):
        try:
            response = provider.complete_json(
                model=model,
                system=system_prompt,
                user=user_prompt,
                schema_name="chronolog_stage1_changes",
                schema=STAGE1_SCHEMA,
                reasoning_effort=reasoning_effort,
            )
            if not isinstance(response.data.get("changes"), list):
                raise LLMError("response JSON missing 'changes' list")
            if cache is not None:
                cache.set(
                    cache_model,
                    prompt_version,
                    input_hash,
                    {
                        "model": model,
                        "reasoning_effort": reasoning_effort,
                        "resolved_model": response.resolved_model,
                        "prompt_version": prompt_version,
                        "input_hash": input_hash,
                        "cached_at": utc_timestamp(),
                        "usage": response.usage.to_dict(),
                        "latency_ms": response.latency_ms,
                        "data": response.data,
                    },
                )
            return response.data, response.resolved_model, input_hash, response.usage, False
        except LLMError as exc:
            last_exc = exc
    raise LLMError(str(last_exc))


def extract_release(
    release: dict[str, Any],
    *,
    product: catalog.Product,
    capabilities_data: dict[str, Any],
    provider: LLMProvider,
    model: str,
    system_prompt: str | None = None,
    prompt_version: str = PROMPT_VERSION,
    cache: DiskCache | None = None,
    use_cache: bool = True,
    reasoning_effort: str | None = None,
    max_chunk_chars: int = MAX_CHUNK_CHARS,
) -> ExtractionResult:
    """Extract and hard-guard all changes from a single release."""
    out = ExtractionResult(release_id=release["id"], product=product.id)
    chunks = prepare_chunks(release.get("body") or "", max_chars=max_chunk_chars)
    if not chunks:
        return out

    sys_prompt = system_prompt if system_prompt is not None else build_system_prompt(capabilities_data)
    active_caps = {
        c["id"]: c for c in capabilities_data["capabilities"] if c.get("status") == "active"
    }
    applicable_ids = [cid for cid, cap in active_caps.items() if product.form in cap["forms"]]

    all_raw: list[dict[str, Any]] = []
    chunk_hashes: list[str] = []
    resolved_model = model

    for idx, chunk in enumerate(chunks, 1):
        user_prompt = build_user_prompt(product, release, applicable_ids, chunk, idx, len(chunks))
        try:
            data, resolved, ih, usage, was_cached = _call_chunk(
                provider=provider,
                model=model,
                system_prompt=sys_prompt,
                user_prompt=user_prompt,
                prompt_version=prompt_version,
                cache=cache,
                use_cache=use_cache,
                reasoning_effort=reasoning_effort,
            )
        except LLMError as exc:
            out.errors.append({"release_id": release["id"], "chunk": f"{idx}/{len(chunks)}", "error": str(exc)})
            continue

        resolved_model = resolved
        chunk_hashes.append(ih)
        out.calls += 1
        if was_cached:
            out.cache_hits += 1
        out.usage = _sum_usage(out.usage, usage)
        out.cost_usd += estimate_cost_usd(model, usage)
        all_raw.extend(data.get("changes") or [])

    out.raw_item_count = len(all_raw)
    if not all_raw:
        return out

    release_input_hash = chunk_hashes[0] if len(chunk_hashes) == 1 else content_hash(*chunk_hashes)
    llm_meta = {
        "model": model,
        "resolved_model": resolved_model,
        "prompt_version": prompt_version,
        "input_hash": release_input_hash,
    }
    guarded = guard_changes(
        all_raw,
        release=release,
        product=product,
        active_caps=active_caps,
        llm_meta=llm_meta,
    )
    out.changes = guarded.changes
    out.dropped = guarded.dropped
    out.warnings = guarded.warnings
    return out


def compute_release_input_hash(
    release: dict[str, Any],
    *,
    product: catalog.Product,
    applicable_ids: list[str],
    system_prompt: str,
    max_chunk_chars: int = MAX_CHUNK_CHARS,
) -> str | None:
    """Compute the deterministic Stage 1 ``llm.input_hash`` for a release without calling the LLM."""
    chunks = prepare_chunks(release.get("body") or "", max_chars=max_chunk_chars)
    if not chunks:
        return None
    chunk_hashes = [
        content_hash(
            system_prompt,
            build_user_prompt(product, release, applicable_ids, chunk, idx, len(chunks)),
        )
        for idx, chunk in enumerate(chunks, 1)
    ]
    return chunk_hashes[0] if len(chunk_hashes) == 1 else content_hash(*chunk_hashes)


def _load_release_id_filter(path: Path) -> set[str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return {str(x) for x in raw if x}
    if isinstance(raw, dict):
        ids: set[str] = set()
        for vals in raw.values():
            if isinstance(vals, list):
                ids.update(str(x) for x in vals if x)
        return ids
    raise ValueError(f"Unsupported release-ids-file JSON structure in {path}")


def process_products(
    *,
    products_arg: str | None = None,
    model: str | None = None,
    limit: int | None = None,
    workers: int = 4,
    dry_run: bool = False,
    force: bool = False,
    release_ids_filter: set[str] | None = None,
    use_cache: bool = True,
    reasoning_effort: str | None = None,
    progress: bool = False,
    provider: LLMProvider | None = None,
    cache: DiskCache | None = None,
    catalog_path: Path = catalog.CATALOG_PATH,
    capabilities_path: Path = CAPABILITIES_PATH,
    releases_dir: Path = release_store.RELEASES_DIR,
    changes_dir: Path = change_store.CHANGES_DIR,
    overrides_path: Path = change_store.OVERRIDES_PATH,
) -> dict[str, Any]:
    load_dotenv()
    resolved_model = model or os.environ.get("CHRONOLOG_MODEL_FAST") or DEFAULT_FAST_MODEL
    resolved_effort = (
        reasoning_effort
        if reasoning_effort is not None
        else (os.environ.get("CHRONOLOG_REASONING_EFFORT") or DEFAULT_REASONING_EFFORT)
    )
    chosen = catalog.select(catalog.load_catalog(catalog_path), products_arg)
    cap_data = read_yaml(capabilities_path) or {}
    active_caps = {
        c["id"]: c for c in cap_data.get("capabilities", []) if c.get("status") == "active"
    }
    sys_prompt = build_system_prompt(cap_data)
    llm_provider = provider
    disk_cache = cache if cache is not None else DiskCache(DEFAULT_CACHE_DIR)
    overrides = change_store.load_overrides(overrides_path)

    total_usage = TokenUsage()
    total_cost = 0.0
    total_calls = 0
    total_cache_hits = 0
    total_skipped_existing = 0
    dropped_all: list[dict[str, Any]] = []
    errors_all: list[dict[str, Any]] = []
    warnings_all: list[str] = []
    per_product: list[dict[str, Any]] = []
    warmed_prompt_cache = False
    t_run_start = time.monotonic()

    for product in chosen:
        t_prod_start = time.monotonic()
        releases = release_store.read_releases(product.id, releases_dir)
        if release_ids_filter is not None:
            releases = [r for r in releases if r["id"] in release_ids_filter]
        if limit is not None:
            releases = releases[-limit:]

        # Skip releases already extracted into git-tracked data/changes/<product>.jsonl
        # with the exact same prompt+body input_hash unless --force is passed.
        applicable_ids = [cid for cid, cap in active_caps.items() if product.form in cap["forms"]]
        existing_hashes_by_rid: dict[str, set[str]] = defaultdict(set)
        if not force and releases:
            for ch in change_store.read_changes(product.id, changes_dir):
                llm_info = ch.get("llm") or {}
                if llm_info.get("prompt_version") == PROMPT_VERSION and llm_info.get("input_hash"):
                    existing_hashes_by_rid[ch["release_id"]].add(str(llm_info["input_hash"]))

        pending: list[dict[str, Any]] = []
        skipped_existing = 0
        for rel in releases:
            if not force and rel["id"] in existing_hashes_by_rid:
                expected_hash = compute_release_input_hash(
                    rel,
                    product=product,
                    applicable_ids=applicable_ids,
                    system_prompt=sys_prompt,
                )
                if expected_hash is None or expected_hash in existing_hashes_by_rid[rel["id"]]:
                    skipped_existing += 1
                    continue
            pending.append(rel)
        total_skipped_existing += skipped_existing

        if pending and llm_provider is None:
            llm_provider = OpenAIProvider()

        def _run_one(rel: dict[str, Any]) -> ExtractionResult:
            assert llm_provider is not None
            return extract_release(
                rel,
                product=product,
                capabilities_data=cap_data,
                provider=llm_provider,
                model=resolved_model,
                system_prompt=sys_prompt,
                cache=disk_cache,
                use_cache=use_cache,
                reasoning_effort=resolved_effort,
            )

        results: list[ExtractionResult] = []
        if not warmed_prompt_cache and pending:
            first_res = _run_one(pending[0])
            results.append(first_res)
            pending = pending[1:]
            warmed_prompt_cache = True

        if workers > 1 and len(pending) > 1:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                results.extend(pool.map(_run_one, pending))
        else:
            results.extend(_run_one(rel) for rel in pending)

        prod_changes: list[dict[str, Any]] = []
        processed_ids: set[str] = set()
        prod_dropped = 0
        prod_errors = 0
        prod_cost = 0.0
        prod_calls = 0
        prod_cache_hits = 0
        for res in results:
            total_usage = _sum_usage(total_usage, res.usage)
            total_cost += res.cost_usd
            prod_cost += res.cost_usd
            total_calls += res.calls
            prod_calls += res.calls
            total_cache_hits += res.cache_hits
            prod_cache_hits += res.cache_hits
            warnings_all.extend(res.warnings)
            for d in res.dropped:
                prod_dropped += 1
                dropped_all.append({"product": product.id, "release_id": res.release_id, **d.to_dict()})
            if res.errors:
                prod_errors += len(res.errors)
                errors_all.extend({"product": product.id, **e} for e in res.errors)
            else:
                processed_ids.add(res.release_id)
                prod_changes.extend(res.changes)

        merged_info = None
        if not dry_run and processed_ids:
            merge_res = change_store.merge_for_releases(
                product.id,
                processed_ids,
                prod_changes,
                overrides=overrides,
                root=changes_dir,
            )
            merged_info = {
                "written_changes": merge_res.written_changes,
                "changed_file": merge_res.changed_file,
                "preserved_human": merge_res.preserved_human,
            }

        row_summary = {
            "product": product.id,
            "releases": len(releases),
            "skipped_existing": skipped_existing,
            "processed": len(processed_ids),
            "changes": len(prod_changes),
            "dropped": prod_dropped,
            "errors": prod_errors,
            "calls": prod_calls,
            "cache_hits": prod_cache_hits,
            "cost_usd": round(prod_cost, 6),
            "elapsed_sec": round(time.monotonic() - t_prod_start, 1),
            "merged": merged_info,
        }
        per_product.append(row_summary)
        if progress and (releases or skipped_existing):
            print(
                f"[{len(per_product):2d}/{len(chosen):2d}] {product.id:22} "
                f"rel={len(processed_ids):4d}/{len(releases):<4d} skip={skipped_existing:<4d} chg={len(prod_changes):5d} "
                f"drop={prod_dropped:3d} err={prod_errors:2d} cache={prod_cache_hits}/{prod_calls} "
                f"cost=${prod_cost:.4f} (cum=${total_cost:.4f}) "
                f"t={row_summary['elapsed_sec']:.1f}s (total={time.monotonic() - t_run_start:.0f}s)",
                flush=True,
            )

    return {
        "finished_at": utc_timestamp(),
        "model": resolved_model,
        "reasoning_effort": resolved_effort,
        "prompt_version": PROMPT_VERSION,
        "dry_run": dry_run,
        "calls": total_calls,
        "cache_hits": total_cache_hits,
        "skipped_existing": total_skipped_existing,
        "usage": total_usage.to_dict(),
        "estimated_cost_usd": round(total_cost, 6),
        "products": per_product,
        "dropped": dropped_all,
        "errors": errors_all,
        "warnings_count": len(warnings_all),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.process", description=__doc__)
    parser.add_argument("--products", help="comma-separated product ids (default: all)")
    parser.add_argument("--model", help=f"OpenAI model id (default: $CHRONOLOG_MODEL_FAST or {DEFAULT_FAST_MODEL})")
    parser.add_argument("--limit", type=int, help="process only the latest N releases per product")
    parser.add_argument("--workers", type=int, default=4, help="concurrent LLM workers (default: 4)")
    parser.add_argument(
        "--reasoning-effort",
        help=f"reasoning_effort parameter (default: $CHRONOLOG_REASONING_EFFORT or {DEFAULT_REASONING_EFFORT})",
    )
    parser.add_argument(
        "--release-ids-file",
        help="JSON file from `pipeline.collect --changed-ids-out` restricting Stage 1 to newly added/updated releases",
    )
    parser.add_argument("--force", action="store_true", help="re-extract even if already stored in data/changes/")
    parser.add_argument("--dry-run", action="store_true", help="extract and report without writing data/changes/")
    parser.add_argument("--no-cache", action="store_true", help="bypass disk cache")
    args = parser.parse_args(argv)

    release_ids_filter = (
        _load_release_id_filter(Path(args.release_ids_file)) if args.release_ids_file else None
    )
    report = process_products(
        products_arg=args.products,
        model=args.model,
        limit=args.limit,
        workers=args.workers,
        dry_run=args.dry_run,
        force=args.force,
        release_ids_filter=release_ids_filter,
        use_cache=not args.no_cache,
        reasoning_effort=args.reasoning_effort,
        progress=True,
    )
    stamp = report["finished_at"].replace(":", "").replace("-", "")
    write_json(RUNS_DIR / f"process-{stamp}.json", report)
    print(
        f"DONE model={report['model']}@{report['reasoning_effort']} "
        f"calls={report['calls']} (cache={report['cache_hits']}, skip_existing={report['skipped_existing']}) "
        f"tokens_in={report['usage']['input_tokens']} (cached={report['usage']['cached_input_tokens']}) "
        f"tokens_out={report['usage']['output_tokens']} est_cost=${report['estimated_cost_usd']:.4f} "
        f"errors={len(report['errors'])}"
    )
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
