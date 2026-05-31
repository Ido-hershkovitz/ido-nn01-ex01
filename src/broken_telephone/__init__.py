"""Broken-telephone multi-agent translation chain.

This package contains the deterministic *Tool 4* of the assignment: a
sentence-embedding based distance meter used to score how far a sentence
drifts after the EN -> FR -> HE -> EN translation round trip.

The translation agents themselves live as Claude Code Skills under
``.claude/skills`` and are driven by the orchestrator agent under
``.claude/agents``. This Python package is the one piece that must be a
real, reproducible program rather than an LLM judgement call.
"""

from .measure_distance import (
    DEFAULT_MODEL,
    cosine_distance,
    measure,
    quality_label,
)

__all__ = ["DEFAULT_MODEL", "cosine_distance", "measure", "quality_label"]
