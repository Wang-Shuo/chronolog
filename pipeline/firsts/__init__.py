"""Stage 2: capability × product first-appearance detection and adjudication."""

from pipeline.firsts.adjudicate import (
    DEFAULT_STRONG_EFFORT,
    DEFAULT_STRONG_MODEL,
    STAGE2_PROMPT_VERSION,
    adjudicate_cell,
    gather_evidence,
    generate_firsts,
    render_audit_markdown,
)
from pipeline.firsts.store import FIRSTS_PATH, merge_candidates, read_firsts, write_firsts

__all__ = [
    "DEFAULT_STRONG_EFFORT",
    "DEFAULT_STRONG_MODEL",
    "FIRSTS_PATH",
    "STAGE2_PROMPT_VERSION",
    "adjudicate_cell",
    "gather_evidence",
    "generate_firsts",
    "merge_candidates",
    "read_firsts",
    "render_audit_markdown",
    "write_firsts",
]
