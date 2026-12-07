"""Minimal local ``.env`` loader that never logs or exposes secret values."""

from __future__ import annotations

import os
from pathlib import Path

from pipeline.collect.common import ROOT


def load_dotenv(path: Path | None = None) -> None:
    """Populate missing environment variables from the project ``.env`` file.

    Existing process environment variables always win. Quotes around values are
    stripped; comments and blank lines are ignored.
    """
    target = path or (ROOT / ".env")
    if not target.is_file():
        return
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key.startswith("export "):
            key = key[7:].strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value
