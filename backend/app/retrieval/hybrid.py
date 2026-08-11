"""Hybrid semantic and lexical retrieval over indexed document chunks."""

import logging
import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.embeddings.base import BaseEmbeddingProvider
from app.retrieval.bm25 import BM25Index
from app.retrieval.types import ChunkMetadata, RetrievedChunk
from app.retrieval.vector_store import FaissVectorStore

logger = logging.getLogger(__name__)


class HybridRetriever:
    """Combines normalized FAISS and BM25 scores with metadata filtering."""

    def __init__(self, db: Session, embeddings: BaseEmbeddingProvider, vector_store: FaissVectorStore, alpha: float = 0.7) -> None:
        self.db = db
        self.embeddings = embeddings
        self.vector_store = vector_store
        self.alpha = alpha

    def sync(self) -> None:
        """Index chunks absent from FAISS, supporting upgrades from earlier phases."""
        records = self._all_records()
        missing = [record for record in records if record.chunk_id not in {item.chunk_id for item in self.vector_store.records}]
        if missing:
            self.vector_store.add_documents(self.embeddings.embed_documents([record.text for record in missing]), missing)

    def search(self, query: str, top_k: int = 8, document_ids: list[str] | None = None, section: str | None = None) -> list[RetrievedChunk]:
        started = time.perf_counter()
        self.sync()
        allowed = set(document_ids or [])
        def matches(record: ChunkMetadata) -> bool:
            return (not allowed or record.document_id in allowed) and (section is None or (record.section or "").lower() == section.lower())
        semantic_results = [(record, score) for record, score in self.vector_store.search(self.embeddings.embed_query(query), limit=max(top_k * 4, 20)) if matches(record)]
        lexical_records = [record for record in self._all_records() if matches(record)]
        bm25_results = BM25Index(lexical_records).search(query, limit=max(top_k * 4, 20))
        semantic_scores = self._normalize(dict((record.chunk_id, score) for record, score in semantic_results))
        bm25_scores = self._normalize(dict((record.chunk_id, score) for record, score in bm25_results))
        records = {record.chunk_id: record for record, _ in semantic_results + bm25_results}
        results = [RetrievedChunk(metadata=record, semantic_score=semantic_scores.get(chunk_id, 0.0), bm25_score=bm25_scores.get(chunk_id, 0.0), hybrid_score=self.alpha * semantic_scores.get(chunk_id, 0.0) + (1 - self.alpha) * bm25_scores.get(chunk_id, 0.0)) for chunk_id, record in records.items()]
        results.sort(key=lambda item: item.hybrid_score, reverse=True)
        logger.info("hybrid_retrieval chunks=%s latency_ms=%.2f", len(results[:top_k]), (time.perf_counter() - started) * 1000)
        return results[:top_k]

    def _all_records(self) -> list[ChunkMetadata]:
        from app.db.models import Chunk, Document
        statement = select(Chunk, Document).join(Document, Chunk.document_id == Document.id)
        return [ChunkMetadata(chunk_id=chunk.id, document_id=document.id, filename=document.filename, title=document.title, page_number=chunk.page_number, section=chunk.section, text=chunk.text) for chunk, document in self.db.execute(statement).all()]

    @staticmethod
    def _normalize(scores: dict[str, float]) -> dict[str, float]:
        if not scores:
            return {}
        minimum, maximum = min(scores.values()), max(scores.values())
        if maximum == minimum:
            return {key: 1.0 for key in scores}
        return {key: (value - minimum) / (maximum - minimum) for key, value in scores.items()}
