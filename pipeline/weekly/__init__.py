"""Weekly edition pipeline: Stage 3 capability proposals, Stage 4 draft, and Buttondown delivery."""

from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import yaml

from pipeline.collect.common import ROOT

WEEKLY_DIR = ROOT / "content" / "weekly"
WEEK_ID_RE = re.compile(r"^(\d{4})-w(\d{2})$")


def parse_iso_week(week_id: str) -> tuple[date, date]:
    """Return ``(monday, sunday)`` dates for an ISO week id like ``2026-w49``."""
    m = WEEK_ID_RE.fullmatch(week_id.strip().lower())
    if not m:
        raise ValueError(f"Invalid ISO week id {week_id!r}; expected YYYY-wNN (e.g. 2026-w49)")
    year, week_num = int(m.group(1)), int(m.group(2))
    monday = date.fromisocalendar(year, week_num, 1)
    sunday = monday + timedelta(days=6)
    return monday, sunday


def format_iso_week(d: date) -> str:
    """Return ``YYYY-wNN`` for the ISO week containing date ``d``."""
    iso = d.isocalendar()
    return f"{iso.year}-w{iso.week:02d}"


def default_target_week(today: date | None = None) -> str:
    """Pick the natural target week for Sunday evening or Monday morning runs.

    - On Sunday (weekday 6), the week ending today is the target week.
    - On Monday–Saturday (weekday 0–5), the most recently completed week (ending last Sunday)
      is the target week.
    """
    ref = today or date.today()
    if ref.weekday() == 6:
        return format_iso_week(ref)
    last_sunday = ref - timedelta(days=ref.weekday() + 1)
    return format_iso_week(last_sunday)


def parse_weekly_markdown(path: Path) -> tuple[dict[str, Any], str]:
    """Parse YAML frontmatter and Markdown body from a ``content/weekly/*.md`` file."""
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", raw, re.DOTALL)
    if not m:
        raise ValueError(f"{path}: missing YAML frontmatter delimited by ---")
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: frontmatter must be a YAML mapping")
    return meta, m.group(2).strip()


def next_issue_number(weekly_dir: Path = WEEKLY_DIR, week_id: str | None = None) -> int:
    """Determine the issue number for ``week_id`` (reusing existing number if regenerating)."""
    max_num = 0
    if weekly_dir.exists():
        for path in sorted(weekly_dir.glob("*.md")):
            try:
                meta, _ = parse_weekly_markdown(path)
            except ValueError:
                continue
            num = int(meta.get("issue_number") or 0)
            if week_id and str(meta.get("week") or "").lower() == week_id.lower() and num > 0:
                return num
            if num > max_num:
                max_num = num
    return max_num + 1
