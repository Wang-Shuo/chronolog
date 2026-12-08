from datetime import date
from pathlib import Path

from pipeline.collect.common import (
    content_hash,
    parse_date,
    read_json,
    release_id_for,
    slugify,
    write_json,
)


def test_slugify_normalizes_text_for_paths():
    assert slugify("Cursor Agent Mode!") == "cursor-agent-mode"
    assert slugify("  GPT-4.1 / Claude  ") == "gpt-4-1-claude"


def test_release_id_matches_v1_format():
    # Archived v1 ids must stay valid so links and later change ids survive.
    rid = release_id_for("codex-cli", "2025-06-30", "rust-v0.2.0|github:228899629")
    assert rid == "codex-cli-2025-06-30-rust-v0-2-0-github-228899629-b1970f65"


def test_content_hash_is_exact_and_order_sensitive():
    assert content_hash("a", "b") != content_hash("b", "a")
    assert content_hash("Title", "v1", "body") == content_hash("Title", "v1", "body")
    assert content_hash("ab", "") != content_hash("a", "b")


def test_write_json_creates_parent_directories(tmp_path: Path):
    target = tmp_path / "nested" / "file.json"
    write_json(target, {"run_id": "demo", "day": date(2026, 6, 26).isoformat()})
    assert read_json(target)["run_id"] == "demo"


def test_parse_date_accepts_iso_date():
    assert parse_date("2026-06-26") == date(2026, 6, 26)


def test_parse_date_accepts_iso_datetime():
    assert parse_date("2026-06-26T12:34:56Z") == date(2026, 6, 26)


def test_parse_date_accepts_rss_datetime():
    assert parse_date("Fri, 26 Jun 2026 12:34:56 GMT") == date(2026, 6, 26)
