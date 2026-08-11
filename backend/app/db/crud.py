"""Focused database operations for document ingestion."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Chunk, Conversation, Document, EvaluationResult, Message
from app.ingestion.chunker import ChunkRecord
from app.ingestion.pdf_processor import ExtractedDocument


def get_document_by_hash(db: Session, sha256: str) -> Document | None:
    return db.scalar(select(Document).where(Document.sha256 == sha256))


def create_document(db: Session, *, filename: str, stored_filename: str, sha256: str, extracted: ExtractedDocument, chunks: list[ChunkRecord]) -> Document:
    document = Document(filename=filename, stored_filename=stored_filename, sha256=sha256, title=extracted.title, authors=extracted.authors, abstract=extracted.abstract, page_count=extracted.page_count, status="processed")
    db.add(document)
    db.flush()
    db.add_all([Chunk(document_id=document.id, chunk_index=item.chunk_index, page_number=item.page_number, section=item.section, subsection=item.subsection, text=item.text, char_start=item.char_start, char_end=item.char_end) for item in chunks])
    db.commit()
    db.refresh(document)
    return document


def list_documents(db: Session) -> list[Document]:
    return list(db.scalars(select(Document).order_by(Document.created_at.desc())).all())


def get_document(db: Session, document_id: str) -> Document | None:
    return db.get(Document, document_id)


def get_or_create_conversation(db: Session, conversation_id: str | None = None) -> Conversation:
    """Load a conversation or create a new durable thread."""
    if conversation_id:
        conversation = db.get(Conversation, conversation_id)
        if conversation is None:
            raise ValueError("Conversation not found.")
        return conversation
    conversation = Conversation()
    db.add(conversation)
    db.flush()
    return conversation


def add_message(db: Session, conversation_id: str, role: str, content: str) -> Message:
    message = Message(conversation_id=conversation_id, role=role, content=content)
    db.add(message)
    db.flush()
    return message


def recent_messages(db: Session, conversation_id: str, limit: int) -> list[Message]:
    statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.desc()).limit(limit)
    return list(reversed(list(db.scalars(statement).all())))


def create_evaluation_result(db: Session, result: EvaluationResult) -> EvaluationResult:
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def latest_evaluation_result(db: Session) -> EvaluationResult | None:
    return db.scalar(select(EvaluationResult).order_by(EvaluationResult.created_at.desc()))
