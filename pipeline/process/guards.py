"""Deterministic hard guards for Stage 1 LLM outputs.

Every invariant from Section 5.2 of the implementation plan is enforced in Python
here rather than trusted to prompt compliance:
- Quotes must be exact verbatim substrings of ``release["body"]`` (verified by
  exact slice equality ``body[start:end] == quote``).
- Dates are always copied from ``release["date"]``.
- Capability IDs must exist in ``capabilities.yaml``, have ``status == "active"``,
  and apply to ``product.form``. Unknown IDs are demoted to ``proposed_capabilities``.
- Titles must be complete (no ellipsis truncation, no raw URLs or PR handles).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Any

from pipeline.collect.catalog import Product
from pipeline.collect.common import slugify
from pipeline.process.schema import KINDS, LEVELS, ROLES

URL_RE = re.compile(r"https?://\S+", re.I)
TRUNCATED_RE = re.compile(r"(?:\.\.\.|…)\s*$")
FIRST_PERSON_RE = re.compile(r"^(?:we(?:'re| are)\s+(?:excited|thrilled|pleased|happy)|我们很高兴)", re.I)
PROPOSED_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass
class DroppedItem:
    reason: str
    raw: dict[str, Any]
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"reason": self.reason, "detail": self.detail, "raw": self.raw}


@dataclass
class GuardResult:
    changes: list[dict[str, Any]] = field(default_factory=list)
    dropped: list[DroppedItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def change_id_for(product_id: str, release_date: str, release_id: str, span: list[int]) -> str:
    """Initial span-based ID. The store preserves it when a unique quote moves."""
    digest = hashlib.sha256(f"{release_id}|{span[0]}:{span[1]}".encode("utf-8")).hexdigest()[:8]
    return f"{slugify(product_id)}-{release_date}-{digest}"


def _build_lf_map(body: str) -> tuple[str, list[int]]:
    """Convert CRLF/CR to LF while mapping each normalized index back to raw ``body``."""
    chars: list[str] = []
    index_map: list[int] = []
    i = 0
    n = len(body)
    while i < n:
        ch = body[i]
        if ch == "\r":
            index_map.append(i)
            chars.append("\n")
            if i + 1 < n and body[i + 1] == "\n":
                i += 2
            else:
                i += 1
        else:
            index_map.append(i)
            chars.append(ch)
            i += 1
    index_map.append(n)
    return "".join(chars), index_map


def locate_verbatim_quote(
    body: str,
    raw_quote: str,
    *,
    claimed_spans: set[tuple[int, int]] | None = None,
) -> tuple[str, list[int]] | None:
    """Locate ``raw_quote`` verbatim in ``body``.

    Returns ``(exact_slice, [start, end])`` where ``body[start:end] == exact_slice``,
    or ``None`` when the quote is not a verbatim substring. Handles CRLF line-ending
    differences in raw GitHub release bodies without ever altering characters.
    """
    quote = raw_quote.strip()
    if not quote:
        return None
    claimed = claimed_spans or set()

    # 1. Exact match in raw body (prefer first unclaimed occurrence).
    pos = body.find(quote)
    first_match: tuple[int, int] | None = None
    while pos != -1:
        span = (pos, pos + len(quote))
        if first_match is None:
            first_match = span
        if span not in claimed:
            assert body[span[0]:span[1]] == quote
            return quote, [span[0], span[1]]
        pos = body.find(quote, pos + 1)
    if first_match is not None:
        return body[first_match[0]:first_match[1]], [first_match[0], first_match[1]]

    # 2. Line-ending equivalence ONLY (\r\n or \r in raw body vs \n from LLM).
    if "\r" in body and "\n" in quote:
        norm_body, idx_map = _build_lf_map(body)
        norm_quote = quote.replace("\r\n", "\n").replace("\r", "\n")
        pos = norm_body.find(norm_quote)
        while pos != -1:
            raw_start = idx_map[pos]
            raw_end = idx_map[pos + len(norm_quote)]
            span = (raw_start, raw_end)
            if span not in claimed:
                exact = body[raw_start:raw_end]
                assert body[raw_start:raw_end] == exact
                return exact, [raw_start, raw_end]
            pos = norm_body.find(norm_quote, pos + 1)
    return None


def validate_title(title: str) -> str | None:
    """Return an error reason if ``title`` breaks title rules, else ``None``."""
    clean = " ".join(title.split()).strip()
    if len(clean) < 4:
        return "title too short"
    if len(clean) > 100:
        return "title too long"
    if TRUNCATED_RE.search(clean):
        return "title ends with ellipsis"
    if URL_RE.search(clean):
        return "title contains raw URL"
    if FIRST_PERSON_RE.search(clean):
        return "title uses vendor first-person marketing voice"
    return None


def guard_changes(
    raw_items: list[dict[str, Any]],
    *,
    release: dict[str, Any],
    product: Product,
    active_caps: dict[str, dict[str, Any]],
    llm_meta: dict[str, str],
) -> GuardResult:
    """Enforce all hard constraints on Stage 1 raw items for one release."""
    result = GuardResult()
    body = release.get("body") or ""
    claimed_spans: set[tuple[int, int]] = set()
    seen_ids: set[str] = set()

    for raw in raw_items:
        if not isinstance(raw, dict):
            result.dropped.append(DroppedItem("not_an_object", {"value": raw}))
            continue

        # 1. Verbatim quote check (hard drop on mismatch).
        raw_quote = str(raw.get("quote") or "")
        located = locate_verbatim_quote(body, raw_quote, claimed_spans=claimed_spans)
        if located is None:
            result.dropped.append(
                DroppedItem("quote_not_verbatim", raw, "quote not found verbatim in release.body")
            )
            continue
        exact_quote, span = located
        span_key = (span[0], span[1])

        # 2. Title completeness check.
        title = " ".join(str(raw.get("title") or "").split()).strip()
        title_err = validate_title(title)
        if title_err is not None:
            result.dropped.append(DroppedItem("invalid_title", raw, title_err))
            continue

        # 3. Enum checks.
        level = str(raw.get("level") or "")
        kind = str(raw.get("kind") or "")
        if level not in LEVELS:
            result.dropped.append(DroppedItem("invalid_level", raw, f"level={level!r}"))
            continue
        if kind not in KINDS:
            result.dropped.append(DroppedItem("invalid_kind", raw, f"kind={kind!r}"))
            continue

        # 4. Capability registry + form applicability check.
        raw_caps = raw.get("capabilities") or []
        raw_proposed = raw.get("proposed_capabilities") or []
        valid_caps: list[str] = []
        proposed: list[str] = []

        for cid in raw_caps:
            cid_s = str(cid).strip()
            if not cid_s:
                continue
            cap = active_caps.get(cid_s)
            if cap is None:
                slug = slugify(cid_s)
                if slug not in proposed:
                    proposed.append(slug)
                result.warnings.append(f"{release['id']}: unknown capability {cid_s!r} demoted to proposed")
                continue
            if product.form not in cap["forms"]:
                result.warnings.append(
                    f"{release['id']}: capability {cid_s!r} not applicable to form {product.form!r}, stripped"
                )
                continue
            if cid_s not in valid_caps:
                valid_caps.append(cid_s)
        valid_caps = valid_caps[:3]

        for pc in raw_proposed:
            slug = slugify(str(pc))
            if slug and slug != "untitled" and PROPOSED_ID_RE.fullmatch(slug):
                if slug not in active_caps and slug not in proposed:
                    proposed.append(slug)

        # 5. Role consistency check.
        role = str(raw.get("role") or "none")
        if role not in ROLES:
            role = "none" if not valid_caps else "evolution"
        if not valid_caps:
            role = "none"
        elif role == "none":
            role = "evolution"

        cid_change = change_id_for(product.id, release["date"], release["id"], span)
        if cid_change in seen_ids:
            # Duplicate extraction of the same span (e.g., across overlapping chunks).
            continue
        seen_ids.add(cid_change)
        claimed_spans.add(span_key)

        record = {
            "id": cid_change,
            "release_id": release["id"],
            "product": product.id,
            "date": release["date"],
            "title": title,
            "quote": exact_quote,
            "quote_span": span,
            "level": level,
            "kind": kind,
            "capabilities": valid_caps,
            "role": role,
            "proposed_capabilities": proposed,
            "llm": dict(llm_meta),
            "review": {"status": "auto", "by": None, "at": None},
        }
        result.changes.append(record)

    return result
