"""Tests for v2 data validation (capabilities, releases, firsts, overrides)."""

import pytest
import yaml

from pipeline import validate
from pipeline.collect import catalog, store


def test_real_repository_data_is_valid():
    summary = validate.validate_all()
    assert summary["products"] == 22
    assert summary["capabilities"] == 60
    assert summary["releases"] > 3000
    assert set(summary["by_product"]) == {p.id for p in catalog.load_catalog()}
    caps = validate.validate_capabilities()["capabilities"]
    assert sum(1 for c in caps if c["tier"] == "core") == 30
    assert all(c["status"] == "active" for c in caps)


def test_capabilities_rejects_bad_group_form_or_duplicate_aliases(tmp_path):
    bad = {
        "groups": [{"id": "g1", "name": "Group 1"}],
        "capabilities": [{
            "id": "cap-a", "name": "Cap A", "name_zh": "能力 A", "group": "missing",
            "tier": "core", "forms": ["cli"], "definition": "d", "include": "i", "exclude": "e",
            "aliases": ["Foo", "foo"], "status": "candidate",
        }],
    }
    path = tmp_path / "capabilities.yaml"
    path.write_text(yaml.safe_dump(bad, allow_unicode=True), encoding="utf-8")
    with pytest.raises(validate.DataError, match="unknown group"):
        validate.validate_capabilities(path)

    bad["capabilities"][0]["group"] = "g1"
    bad["capabilities"][0]["forms"] = ["invalid-form"]
    path.write_text(yaml.safe_dump(bad, allow_unicode=True), encoding="utf-8")
    with pytest.raises(validate.DataError, match="invalid forms"):
        validate.validate_capabilities(path)

    bad["capabilities"][0]["forms"] = ["cli"]
    path.write_text(yaml.safe_dump(bad, allow_unicode=True), encoding="utf-8")
    with pytest.raises(validate.DataError, match="duplicate aliases"):
        validate.validate_capabilities(path)


def test_releases_validation_checks_missing_and_sort_order(tmp_path):
    products = catalog.select(catalog.load_catalog(), "cursor")
    with pytest.raises(validate.DataError, match="missing release store"):
        validate.validate_releases(products, tmp_path)

    store.merge("cursor", [{
        "release_id": "cursor-2023-03-14-a", "product": "cursor", "date": "2023-03-14",
        "version": "0.1", "title": "0.1", "body": "notes", "source_url": "https://cursor.com/changelog",
        "source_type": "cursor_changelog",
    }], today="2026-12-07", root=tmp_path)
    stats = validate.validate_releases(products, tmp_path)
    assert stats["cursor"]["count"] == 1
    assert stats["cursor"]["earliest"] == "2023-03-14"


def test_firsts_validation_checks_references_and_required_fields(tmp_path):
    products = catalog.select(catalog.load_catalog(), "cursor")
    cap_data = validate.validate_capabilities()
    path = tmp_path / "firsts.yaml"
    path.write_text(yaml.safe_dump({"firsts": [{"capability": "hooks", "product": "cursor", "status": "confirmed"}]}))
    with pytest.raises(validate.DataError, match="requires change_id"):
        validate.validate_firsts(products, cap_data, path)

    path.write_text(yaml.safe_dump({"firsts": [{"capability": "hooks", "product": "cursor", "status": "pre_coverage"}]}))
    assert validate.validate_firsts(products, cap_data, path) == 1
