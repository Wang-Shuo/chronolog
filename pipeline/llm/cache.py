"""Content-addressed disk cache for LLM calls.

Keys are ``(model, prompt_version, input_hash)`` so re-running the pipeline on
unchanged releases incurs zero API cost, while bumping ``prompt_version`` or
switching models automatically misses the old cache without deleting it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pipeline.collect.common import ROOT

DEFAULT_CACHE_DIR = ROOT / "_runs" / "llm_cache"
SAFE_PART_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _safe(part: str) -> str:
    return SAFE_PART_RE.sub("_", part.strip()) or "default"


class DiskCache:
    def __init__(self, root: Path = DEFAULT_CACHE_DIR) -> None:
        self.root = root

    def path_for(self, model: str, prompt_version: str, input_hash: str) -> Path:
        return self.root / _safe(model) / _safe(prompt_version) / f"{_safe(input_hash)}.json"

    def get(self, model: str, prompt_version: str, input_hash: str) -> dict[str, Any] | None:
        path = self.path_for(model, prompt_version, input_hash)
        if not path.is_file():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def set(self, model: str, prompt_version: str, input_hash: str, payload: dict[str, Any]) -> Path:
        path = self.path_for(model, prompt_version, input_hash)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
        return path
