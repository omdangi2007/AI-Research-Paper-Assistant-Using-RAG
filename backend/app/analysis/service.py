"""Document-scoped analysis service with metadata-safe evidence construction."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analysis.summarizer import PaperSummary, summarize_paper
from app.core.config import Settings
from app.db.models import Chunk, Document
from app.retrieval.types import ChunkMetadata, RetrievedChunk


class PaperAnalysisService:
    """Loads one paper's chunks and creates an evidence-bounded analysis."""

    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def summarize(self, document_id: str) -> tuple[PaperSummary, list[RetrievedChunk]]:
        document = self.db.get(Document, document_id)
        if document is None:
            raise ValueError("Document not found.")
        statement = select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.page_number, Chunk.chunk_index)
        evidence = [RetrievedChunk(metadata=ChunkMetadata(chunk_id=chunk.id, document_id=document.id, filename=document.filename, title=document.title, page_number=chunk.page_number, section=chunk.section, text=chunk.text), semantic_score=0.0, bm25_score=0.0, hybrid_score=1.0) for chunk in self.db.scalars(statement).all()]
        return summarize_paper(evidence, self.settings), evidence
