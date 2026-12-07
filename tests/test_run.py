from pathlib import Path

import yaml

from pipeline.collect import run as collect_run
from pipeline.collect import store


def setup_catalog(tmp_path: Path) -> Path:
    products = [
        {"id": "good", "name": "Good", "vendor": "G", "form": "cli", "group": "coding", "color": "#000001",
         "source": {"feed_type": "github_releases", "repo": "g/good"},
         "coverage": {"scope": "s", "known_gaps": "k"}},
        {"id": "bad", "name": "Bad", "vendor": "B", "form": "cli", "group": "coding", "color": "#000002",
         "source": {"feed_type": "github_releases", "repo": "b/bad"},
         "coverage": {"scope": "s", "known_gaps": "k"}},
    ]
    path = tmp_path / "products.yaml"
    path.write_text(yaml.safe_dump({"products": products}), encoding="utf-8")
    return path


def fake_collect(products, limit, *, full=False, snapshot_paths=None):
    releases = [{"release_id": "good-1", "product": "good", "date": "2026-12-01", "version": "v1",
                 "title": "v1", "body": "notes", "source_url": "https://e.com", "source_type": "github_releases"}]
    sources = [
        {"product": "good", "status": "success", "complete": full and limit is None, "count": 1, "error": None},
        {"product": "bad", "status": "failed", "complete": False, "count": 0, "error": "boom"},
    ]
    fake_collect.calls.append({"limit": limit, "full": full, "names": [p["name"] for p in products]})
    return {"releases": releases, "errors": [{"product": "bad", "error": "boom"}],
            "mode": "full" if full else "incremental", "sources": sources}


def test_run_merges_successful_sources_and_skips_failed(tmp_path, monkeypatch):
    fake_collect.calls = []
    monkeypatch.setattr(collect_run, "collect_live", fake_collect)
    releases = tmp_path / "releases"
    report = collect_run.run(today="2026-12-07", catalog_path=setup_catalog(tmp_path), releases_dir=releases)
    assert fake_collect.calls == [{"limit": 30, "full": False, "names": ["good", "bad"]}]
    assert [m["product"] for m in report["merges"]] == ["good"]
    assert store.read_releases("good", releases)[0]["first_seen"] == "2026-12-07"
    assert not store.path_for("bad", releases).exists()


def test_full_runs_are_unlimited_unless_a_limit_is_given(tmp_path, monkeypatch):
    fake_collect.calls = []
    monkeypatch.setattr(collect_run, "collect_live", fake_collect)
    catalog_path = setup_catalog(tmp_path)
    collect_run.run(full=True, today="2026-12-07", catalog_path=catalog_path, releases_dir=tmp_path / "r")
    collect_run.run(full=True, limit=5, today="2026-12-07", catalog_path=catalog_path, releases_dir=tmp_path / "r")
    assert [c["limit"] for c in fake_collect.calls] == [None, 5]


def test_dry_run_writes_nothing(tmp_path, monkeypatch):
    fake_collect.calls = []
    monkeypatch.setattr(collect_run, "collect_live", fake_collect)
    releases = tmp_path / "releases"
    report = collect_run.run(dry_run=True, today="2026-12-07", catalog_path=setup_catalog(tmp_path),
                             releases_dir=releases)
    assert report["merges"] == [] and not releases.exists()


def test_cli_requires_full_for_reconcile_and_rejects_bad_limits():
    import pytest
    with pytest.raises(SystemExit):
        collect_run.main(["--reconcile"])
    with pytest.raises(SystemExit):
        collect_run.main(["--limit", "0"])
