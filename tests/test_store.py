import json

import pytest

from pipeline.collect import store


def release(rid="acme-1", date="2026-01-01", body="Ship the thing", url="https://e.com/1", title="v1"):
    return {"release_id": rid, "product": "acme", "date": date, "version": title, "title": title,
            "body": body, "source_url": url, "source_type": "github_releases"}


def test_merge_adds_new_releases_with_first_seen(tmp_path):
    result = store.merge("acme", [release()], today="2026-12-07", root=tmp_path)
    rows = store.read_releases("acme", tmp_path)
    assert result.added == ["acme-1"] and result.changed_file
    assert rows[0]["first_seen"] == "2026-12-07"
    assert rows[0]["url"] == "https://e.com/1"
    assert list(rows[0]) == ["id", "product", "date", "version", "title", "url", "source_type",
                             "content_hash", "first_seen", "body"]


def test_merge_is_idempotent(tmp_path):
    store.merge("acme", [release()], today="2026-12-07", root=tmp_path)
    before = store.path_for("acme", tmp_path).read_bytes()
    result = store.merge("acme", [release()], today="2026-12-08", root=tmp_path)
    assert result.added == [] and result.updated == [] and not result.changed_file
    assert store.path_for("acme", tmp_path).read_bytes() == before


def test_changed_content_updates_but_keeps_first_seen(tmp_path):
    store.merge("acme", [release()], today="2026-12-07", root=tmp_path)
    result = store.merge("acme", [release(body="Ship the thing, now on Windows too")],
                         today="2026-12-09", root=tmp_path)
    row = store.read_releases("acme", tmp_path)[0]
    assert result.updated == ["acme-1"]
    assert row["first_seen"] == "2026-12-07"
    assert row["body"].endswith("Windows too")


def test_much_shorter_recollection_never_overwrites_evidence(tmp_path):
    long_body = "- item\n" * 100
    store.merge("acme", [release(body=long_body)], today="2026-12-07", root=tmp_path)
    result = store.merge("acme", [release(body="- item")], today="2026-12-08", root=tmp_path)
    assert result.suspect == ["acme-1"] and result.updated == []
    assert store.read_releases("acme", tmp_path)[0]["body"] == long_body


def test_dropped_url_fragment_keeps_the_precise_link(tmp_path):
    store.merge("acme", [release(url="https://e.com/notes#v1")], today="2026-12-07", root=tmp_path)
    result = store.merge("acme", [release(url="https://e.com/notes")], today="2026-12-08", root=tmp_path)
    assert result.updated == []
    assert store.read_releases("acme", tmp_path)[0]["url"] == "https://e.com/notes#v1"


def test_complete_traversal_marks_missing_without_deleting(tmp_path):
    store.merge("acme", [release(), release("acme-2", "2026-02-01")], today="2026-12-07", root=tmp_path)
    result = store.merge("acme", [release("acme-2", "2026-02-01")], today="2026-12-08",
                         complete=True, root=tmp_path)
    rows = {r["id"]: r for r in store.read_releases("acme", tmp_path)}
    assert result.missing == ["acme-1"]
    assert rows["acme-1"]["missing_since"] == "2026-12-08"
    # Reappearing upstream clears the marker.
    store.merge("acme", [release()], today="2026-12-09", root=tmp_path)
    assert "missing_since" not in store.read_releases("acme", tmp_path)[0]


def test_partial_batches_never_mark_missing(tmp_path):
    store.merge("acme", [release(), release("acme-2", "2026-02-01")], today="2026-12-07", root=tmp_path)
    result = store.merge("acme", [release("acme-2", "2026-02-01")], today="2026-12-08", root=tmp_path)
    assert result.missing == []
    assert all("missing_since" not in r for r in store.read_releases("acme", tmp_path))


def test_rows_are_sorted_by_date_then_id(tmp_path):
    store.merge("acme", [release("acme-b", "2026-03-01"), release("acme-a", "2026-03-01"),
                         release("acme-0", "2026-01-01")], today="2026-12-07", root=tmp_path)
    assert [r["id"] for r in store.read_releases("acme", tmp_path)] == ["acme-0", "acme-a", "acme-b"]


def test_merge_rejects_releases_of_another_product(tmp_path):
    with pytest.raises(ValueError, match="belongs to"):
        store.merge("other", [release()], today="2026-12-07", root=tmp_path)


def test_unknown_keys_and_invalid_json_are_errors(tmp_path):
    with pytest.raises(ValueError, match="unknown release keys"):
        store.write_releases("acme", [{"id": "x", "date": "2026-01-01", "surprise": 1}], tmp_path)
    store.path_for("acme", tmp_path).write_text("{not json}\n")
    with pytest.raises(ValueError, match="invalid JSON"):
        store.read_releases("acme", tmp_path)


def test_records_are_single_line_utf8_json(tmp_path):
    store.merge("acme", [release(body="新增：中文说明\n第二行")], today="2026-12-07", root=tmp_path)
    lines = store.path_for("acme", tmp_path).read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and "新增" in lines[0]
    assert json.loads(lines[0])["body"] == "新增：中文说明\n第二行"
