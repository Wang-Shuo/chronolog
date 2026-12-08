"""Small shared helpers for the collection layer."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]


def slugify(value: str) -> str:
    text = value.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "untitled"


def normalize_text(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", " ", value.strip().lower())
    return re.sub(r"\s+", " ", text).strip()


def short_hash(value: str, length: int = 6) -> str:
    return hashlib.sha256(normalize_text(value).encode("utf-8")).hexdigest()[:length]


def release_id_for(product: str, release_date: str, identity: str) -> str:
    """Stable, readable release id. Kept identical to v1 so archived ids survive."""
    readable = slugify(identity)[:64].strip("-") or "release"
    return (
        f"{slugify(product)}-{release_date}-{readable}-"
        f"{short_hash(identity, length=8)}"
    )


def content_hash(*parts: str) -> str:
    """Exact (not normalized) SHA-256 over the given text parts."""
    digest = hashlib.sha256()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\x00")
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def parse_date(value: str) -> date:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return parsedate_to_datetime(value).date()


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
