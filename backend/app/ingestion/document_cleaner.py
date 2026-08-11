"""Conservative text normalization for extracted academic PDFs."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace and dehyphenate line-wraps without changing prose."""
    text = text.replace("\x00", "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]*\n+", "\n\n", text)
    return text.strip()
