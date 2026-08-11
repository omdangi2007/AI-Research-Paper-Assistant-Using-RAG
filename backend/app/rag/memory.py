"""Conversation storage mapped to safe LLM message objects."""

from sqlalchemy.orm import Session

from app.db import crud
from app.llm.base import ChatMessage


def load_history(db: Session, conversation_id: str, limit: int) -> list[ChatMessage]:
    """Load recent turns for query disambiguation, never as retrieval evidence."""
    return [ChatMessage(role=message.role, content=message.content) for message in crud.recent_messages(db, conversation_id, limit)]
