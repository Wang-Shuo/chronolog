from pathlib import Path

import pytest
import yaml

from pipeline.collect import catalog


def write_catalog(tmp_path: Path, products: list[dict]) -> Path:
    path = tmp_path / "products.yaml"
    path.write_text(yaml.safe_dump({"products": products}, allow_unicode=True), encoding="utf-8")
    return path


def product(**overrides) -> dict:
    base = {
        "id": "acme", "name": "Acme", "vendor": "Acme Inc", "form": "cli", "group": "coding",
        "color": "#123456", "source": {"feed_type": "github_releases", "repo": "acme/acme"},
        "coverage": {"scope": "Acme releases.", "known_gaps": "None known."},
    }
    return {**base, **overrides}


def test_real_catalog_has_22_valid_products():
    products = catalog.load_catalog()
    assert len(products) == 22
    assert {p.group for p in products} == {"coding", "orchestrator", "assistant"}
    assert {"qoder-cn", "codebuddy-code", "t3-code", "cindy", "orca"} <= {p.id for p in products}
    assert len({p.color for p in products}) == 22
    assert all(p.coverage.get("start") for p in products)


def test_feed_config_uses_id_as_name_and_passes_source_options():
    config = catalog.feed_config(catalog.select(catalog.load_catalog(), "codex-cli")[0])
    assert config["name"] == "codex-cli"
    assert config["display_name"] == "Codex CLI"
    assert config["repo"] == "openai/codex"
    assert config["include_prereleases"] is False


@pytest.mark.parametrize("overrides, message", [
    ({"form": "plugin"}, "form must be one of"),
    ({"group": "misc"}, "group must be one of"),
    ({"color": "#ABCDEF"}, "lowercase"),
    ({"id": "Acme Tool"}, "kebab-case"),
    ({"source": {"feed_type": "github_releases"}}, "needs source.repo"),
    ({"source": {"feed_type": "cursor_changelog"}}, "source.url is required"),
    ({"coverage": {"scope": "x"}}, "known_gaps"),
    ({"extra": 1}, "unknown keys"),
])
def test_invalid_entries_are_rejected(tmp_path, overrides, message):
    with pytest.raises(catalog.CatalogError, match=message):
        catalog.load_catalog(write_catalog(tmp_path, [product(**overrides)]))


def test_duplicate_ids_colors_and_unknown_related_are_rejected(tmp_path):
    with pytest.raises(catalog.CatalogError, match="duplicate product id"):
        catalog.load_catalog(write_catalog(tmp_path, [product(), product(color="#654321")]))
    with pytest.raises(catalog.CatalogError, match="color already used"):
        catalog.load_catalog(write_catalog(tmp_path, [product(), product(id="other")]))
    with pytest.raises(catalog.CatalogError, match="related ids not in catalog"):
        catalog.load_catalog(write_catalog(tmp_path, [product(related=["ghost"])]))


def test_disabled_products_are_skipped_unless_requested(tmp_path):
    path = write_catalog(tmp_path, [product(), product(id="off", color="#000001", enabled=False)])
    assert [p.id for p in catalog.load_catalog(path)] == ["acme"]
    assert len(catalog.load_catalog(path, include_disabled=True)) == 2


def test_select_matches_ids_and_names_case_insensitively():
    products = catalog.load_catalog()
    assert [p.id for p in catalog.select(products, "Cursor,orca")] == ["cursor", "orca"]
    assert catalog.select(products, None) == products
    with pytest.raises(catalog.CatalogError, match="unknown product"):
        catalog.select(products, "aider")
