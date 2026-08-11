"""Shared retrieval data structures."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChunkMetadata:
    chunk_id: str
    document_id: str
    filename: str
    title: str
    page_number: int
    section: str | None
    text: str


@dataclass(frozen=True)
class RetrievedChunk:
    metadata: ChunkMetadata
    semantic_score: float
    bm25_score: float
    hybrid_score: float
