"""Focused database operations for document ingestion."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Chunk, Document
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
