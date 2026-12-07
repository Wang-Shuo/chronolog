"""Product catalog: load and validate ``data/products.yaml``.

The catalog is the single source of product metadata (form, vendor, colour,
coverage) and of each product's collection settings (``source``). Collectors
still take the v1 feed-config shape, produced here by :func:`feed_config`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pipeline.collect.common import ROOT, read_yaml

CATALOG_PATH = ROOT / "data" / "products.yaml"
FORMS = ("cli", "ide", "desktop", "cloud", "orchestrator", "assistant")
GROUPS = ("coding", "orchestrator", "assistant")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COLOR_RE = re.compile(r"^#[0-9a-f]{6}$")


class CatalogError(ValueError):
    pass


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    vendor: str
    form: str
    group: str
    color: str
    source: dict[str, Any]
    coverage: dict[str, str]
    aliases: tuple[str, ...] = ()
    related: tuple[str, ...] = ()
    homepage: str = ""
    enabled: bool = True
    notes: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


REQUIRED = ("id", "name", "vendor", "form", "group", "color", "source", "coverage")
OPTIONAL = ("aliases", "related", "homepage", "enabled", "notes")


def _check(product: dict[str, Any], index: int) -> None:
    where = product.get("id") or f"#{index}"
    missing = [key for key in REQUIRED if key not in product]
    if missing:
        raise CatalogError(f"{where}: missing {', '.join(missing)}")
    unknown = set(product) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        raise CatalogError(f"{where}: unknown keys {sorted(unknown)}")
    if not ID_RE.fullmatch(product["id"]):
        raise CatalogError(f"{where}: id must be kebab-case")
    if product["form"] not in FORMS:
        raise CatalogError(f"{where}: form must be one of {FORMS}")
    if product["group"] not in GROUPS:
        raise CatalogError(f"{where}: group must be one of {GROUPS}")
    if not COLOR_RE.fullmatch(str(product["color"])):
        raise CatalogError(f"{where}: color must be #rrggbb (lowercase)")
    source = product["source"]
    if not isinstance(source, dict) or "feed_type" not in source:
        raise CatalogError(f"{where}: source.feed_type is required")
    if source["feed_type"] == "github_releases" and "repo" not in source:
        raise CatalogError(f"{where}: github_releases needs source.repo")
    if source["feed_type"] != "github_releases" and "url" not in source:
        raise CatalogError(f"{where}: source.url is required")
    coverage = product["coverage"]
    if not isinstance(coverage, dict) or not coverage.get("scope") or not coverage.get("known_gaps"):
        raise CatalogError(f"{where}: coverage.scope and coverage.known_gaps are required")
    if "start" in coverage and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(coverage["start"])):
        raise CatalogError(f"{where}: coverage.start must be YYYY-MM-DD")


def load_catalog(path: Path = CATALOG_PATH, *, include_disabled: bool = False) -> list[Product]:
    data = read_yaml(path) or {}
    raw = data.get("products")
    if not isinstance(raw, list) or not raw:
        raise CatalogError("products.yaml must define a non-empty products list")
    products: list[Product] = []
    seen_ids: set[str] = set()
    seen_colors: dict[str, str] = {}
    for index, item in enumerate(raw):
        _check(item, index)
        if item["id"] in seen_ids:
            raise CatalogError(f"duplicate product id: {item['id']}")
        seen_ids.add(item["id"])
        if item["color"] in seen_colors:
            raise CatalogError(f"{item['id']}: color already used by {seen_colors[item['color']]}")
        seen_colors[item["color"]] = item["id"]
        products.append(Product(
            id=item["id"], name=item["name"], vendor=item["vendor"], form=item["form"],
            group=item["group"], color=item["color"], source=dict(item["source"]),
            coverage=dict(item["coverage"]), aliases=tuple(item.get("aliases") or ()),
            related=tuple(item.get("related") or ()), homepage=item.get("homepage", ""),
            enabled=bool(item.get("enabled", True)), notes=item.get("notes", ""),
        ))
    for product in products:
        unknown = [rid for rid in product.related if rid not in seen_ids]
        if unknown:
            raise CatalogError(f"{product.id}: related ids not in catalog: {unknown}")
    return [p for p in products if include_disabled or p.enabled]


def feed_config(product: Product) -> dict[str, Any]:
    """The dict shape the v1 feed parsers expect (``name`` is the product id)."""
    return {"name": product.id, "display_name": product.name, "known_gaps": product.coverage["known_gaps"],
            **product.source}


def select(products: list[Product], requested: str | None) -> list[Product]:
    """Filter by comma-separated ids or names (case-insensitive). ``None``/``all`` keeps all."""
    if not requested or requested == "all":
        return products
    wanted = {item.strip().casefold() for item in requested.split(",") if item.strip()}
    chosen = [p for p in products if p.id.casefold() in wanted or p.name.casefold() in wanted]
    matched = {v for p in chosen for v in (p.id.casefold(), p.name.casefold())}
    missing = sorted(wanted - matched)
    if missing:
        raise CatalogError(f"unknown product(s): {', '.join(missing)}")
    return chosen
