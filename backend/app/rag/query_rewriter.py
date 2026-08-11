"""Conversation-aware query expansion that never asserts unsupported facts."""

import re

from app.llm.base import ChatMessage

_REFERENCE_RE = re.compile(r"\b(it|they|them|this paper|that paper|the paper|the authors)\b", re.I)


def rewrite_query(question: str, history: list[ChatMessage]) -> str:
    """Append the latest user topic only when the question is explicitly referential."""
    if not _REFERENCE_RE.search(question):
        return question
    previous_questions = [message.content for message in history if message.role == "user"]
    if not previous_questions:
        return question
    return f"{question}\nPrevious user topic for retrieval disambiguation: {previous_questions[-1]}"
