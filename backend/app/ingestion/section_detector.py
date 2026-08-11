"""Heuristics for retaining useful research-paper section context."""

import re

_NUMBERED_HEADING = re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)([A-Z][\w ,:&/()\-]{2,100})$")
_UPPER_HEADING = re.compile(r"^[A-Z][A-Z ,:&/()\-]{2,100}$")
_KNOWN = {"abstract", "introduction", "related work", "background", "method", "methodology", "experiments", "experimental setup", "results", "discussion", "conclusion", "limitations", "references", "appendix"}


def detect_heading(line: str) -> str | None:
    """Return a normalized heading when a line likely names a paper section."""
    candidate = line.strip()
    normalized = candidate.lower().rstrip(".")
    if normalized in _KNOWN:
        return candidate.title()
    match = _NUMBERED_HEADING.match(candidate)
    if match:
        return match.group(1).strip()
    if _UPPER_HEADING.match(candidate) and len(candidate.split()) <= 8:
        return candidate.title()
    return None
