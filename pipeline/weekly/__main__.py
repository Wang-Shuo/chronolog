"""CLI entry point for ChronoLog Stage 3, Stage 4, and Buttondown weekly delivery.

Examples::

    # Run Stage 3 (capability proposals) + Stage 4 (weekly draft) together
    python -m pipeline.weekly run --week 2026-w50 --pr-body _runs/weekly-pr.md

    # Dry-run draft generation without writing content/weekly/*.md
    python -m pipeline.weekly draft --week 2026-w48 --dry-run

    # Preview Buttondown email Markdown locally (no API call)
    python -m pipeline.weekly buttondown --week 2026-w49 --dry-run

    # Send M5 beta test email only to yourself
    python -m pipeline.weekly buttondown --week 2026-w49 --mode test --to you@example.com
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pipeline.collect.common import write_json
from pipeline.firsts.adjudicate import DEFAULT_STRONG_EFFORT, DEFAULT_STRONG_MODEL
from pipeline.process.extract import RUNS_DIR
from pipeline.weekly import default_target_week
from pipeline.weekly.buttondown import ButtondownError, deliver_weekly_email
from pipeline.weekly.draft import (
    DEFAULT_EDITORIAL_AUTHOR,
    generate_weekly_draft,
    render_weekly_pr_body,
)
from pipeline.weekly.propose import propose_capabilities, render_proposals_markdown


def _add_llm_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--model", help=f"strong OpenAI model (default: {DEFAULT_STRONG_MODEL})")
    p.add_argument("--reasoning-effort", help=f"reasoning_effort (default: {DEFAULT_STRONG_EFFORT})")
    p.add_argument("--no-cache", action="store_true", help="bypass disk cache")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.weekly", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prop = sub.add_parser("propose", help="Stage 3: propose candidate capabilities from unmapped changes")
    p_prop.add_argument("--week", default=default_target_week(), help="ISO week id (YYYY-wNN)")
    p_prop.add_argument("--apply-candidates", action="store_true", help="append status:candidate rows to capabilities.yaml")
    p_prop.add_argument("--md-out", help="optional path to write Markdown report")
    _add_llm_args(p_prop)

    p_draft = sub.add_parser("draft", help="Stage 4: generate content/weekly/<week>.md draft")
    p_draft.add_argument("--week", default=default_target_week(), help="ISO week id (YYYY-wNN)")
    p_draft.add_argument("--author", default=DEFAULT_EDITORIAL_AUTHOR, help="editorial author name")
    p_draft.add_argument("--dry-run", action="store_true", help="do not write content/weekly/<week>.md")
    p_draft.add_argument("--force", action="store_true", help="overwrite existing weekly file")
    p_draft.add_argument("--pr-body", help="optional path to write weekly PR description Markdown")
    _add_llm_args(p_draft)

    p_run = sub.add_parser("run", help="Run Stage 3 + Stage 4 together (used by weekly.yml)")
    p_run.add_argument("--week", default=default_target_week(), help="ISO week id (YYYY-wNN)")
    p_run.add_argument("--author", default=DEFAULT_EDITORIAL_AUTHOR, help="editorial author name")
    p_run.add_argument("--apply-candidates", action="store_true", help="append status:candidate rows to capabilities.yaml")
    p_run.add_argument("--dry-run", action="store_true", help="do not write weekly markdown or capabilities.yaml")
    p_run.add_argument("--force", action="store_true", help="overwrite existing weekly file")
    p_run.add_argument("--pr-body", help="optional path to write combined PR description Markdown")
    _add_llm_args(p_run)

    p_bd = sub.add_parser("buttondown", help="Render and deliver a weekly issue via Buttondown API v1")
    p_bd.add_argument("--week", required=True, help="ISO week id (YYYY-wNN)")
    p_bd.add_argument("--mode", choices=("draft", "test", "send"), default="draft")
    p_bd.add_argument("--to", help="recipient email for mode=test (defaults to BUTTONDOWN_TEST_EMAIL)")
    p_bd.add_argument("--dry-run", action="store_true", help="render locally without calling Buttondown API")
    p_bd.add_argument("--md-out", help="optional path to write rendered email Markdown")

    args = parser.parse_args(argv)

    if args.cmd == "propose":
        res = propose_capabilities(
            args.week,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            apply_candidates=args.apply_candidates,
            use_cache=not args.no_cache,
        )
        write_json(RUNS_DIR / f"stage3-{args.week}.json", res.to_dict())
        md = render_proposals_markdown(res)
        if args.md_out:
            Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.md_out).write_text(md + "\n", encoding="utf-8")
        print(md)
        return 1 if res.error else 0

    if args.cmd == "draft":
        draft, week_changes, rels, prods = generate_weekly_draft(
            args.week,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            author=args.author,
            dry_run=args.dry_run,
            force=args.force,
            use_cache=not args.no_cache,
        )
        write_json(RUNS_DIR / f"stage4-{args.week}.json", draft.to_dict())
        if draft.error:
            print(f"Stage 4 error: {draft.error}", file=sys.stderr)
            return 1
        pr_md = render_weekly_pr_body(
            draft,
            week_changes_by_id=week_changes,
            releases_by_id=rels,
            products_by_id=prods,
        )
        if args.pr_body:
            Path(args.pr_body).parent.mkdir(parents=True, exist_ok=True)
            Path(args.pr_body).write_text(pr_md, encoding="utf-8")
        print(
            f"Stage 4 OK week={draft.week} issue=#{draft.issue_number} items={len(draft.items)} "
            f"featured={draft.featured_capability} wrote={draft.wrote_file} cost=${draft.cost_usd:.4f}"
        )
        return 0

    if args.cmd == "run":
        prop = propose_capabilities(
            args.week,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            apply_candidates=args.apply_candidates and not args.dry_run,
            use_cache=not args.no_cache,
        )
        write_json(RUNS_DIR / f"stage3-{args.week}.json", prop.to_dict())
        draft, week_changes, rels, prods = generate_weekly_draft(
            args.week,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            author=args.author,
            dry_run=args.dry_run,
            force=args.force,
            use_cache=not args.no_cache,
        )
        write_json(RUNS_DIR / f"stage4-{args.week}.json", draft.to_dict())
        if prop.error or draft.error:
            print(f"Weekly pipeline failed: stage3={prop.error!r} stage4={draft.error!r}", file=sys.stderr)
            return 1
        pr_md = render_weekly_pr_body(
            draft,
            week_changes_by_id=week_changes,
            releases_by_id=rels,
            products_by_id=prods,
            proposals=prop,
        )
        if args.pr_body:
            Path(args.pr_body).parent.mkdir(parents=True, exist_ok=True)
            Path(args.pr_body).write_text(pr_md, encoding="utf-8")
        print(
            f"Weekly OK week={draft.week} issue=#{draft.issue_number} items={len(draft.items)} "
            f"candidates={len(prop.candidates)} aliases={len(prop.alias_suggestions)} "
            f"wrote={draft.wrote_file} cost=${prop.cost_usd + draft.cost_usd:.4f}"
        )
        return 0

    if args.cmd == "buttondown":
        try:
            res = deliver_weekly_email(
                args.week,
                mode=args.mode,
                test_email=args.to,
                dry_run=args.dry_run,
            )
        except ButtondownError as exc:
            print(f"Buttondown error: {exc}", file=sys.stderr)
            return 1
        if args.md_out and "body" in res:
            Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.md_out).write_text(res["body"], encoding="utf-8")
        summary = {k: v for k, v in res.items() if k != "body"}
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
