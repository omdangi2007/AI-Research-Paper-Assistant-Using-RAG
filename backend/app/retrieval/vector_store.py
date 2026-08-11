"""FAISS-backed persistent vector store with explicit metadata mapping."""

import json
from pathlib import Path
from threading import RLock

import faiss
import numpy as np

from app.retrieval.types import ChunkMetadata


class FaissVectorStore:
    """A small, persistent cosine-similarity store appropriate for local libraries."""

    def __init__(self, directory: Path, dimension: int) -> None:
        self.directory = directory
        self.dimension = dimension
        self.index_path = directory / "chunks.faiss"
        self.metadata_path = directory / "chunks.json"
        self._lock = RLock()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.index = faiss.IndexFlatIP(dimension)
        self.records: list[ChunkMetadata] = []
        self._load()

    def _load(self) -> None:
        if self.index_path.exists() and self.metadata_path.exists():
            loaded = faiss.read_index(str(self.index_path))
            if loaded.d != self.dimension:
                raise ValueError("Stored FAISS index dimension differs from configured embedding provider.")
            raw_records = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            self.records = [ChunkMetadata(**record) for record in raw_records]
            if loaded.ntotal != len(self.records):
                raise ValueError("FAISS index and metadata mapping are inconsistent.")
            self.index = loaded

    def add_documents(self, vectors: np.ndarray, records: list[ChunkMetadata]) -> None:
        """Add unique chunks and persist both vectors and citation metadata."""
        if len(vectors) != len(records):
            raise ValueError("Embedding count does not match metadata count.")
        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError("Embedding dimension does not match the FAISS index.")
        with self._lock:
            existing = {record.chunk_id for record in self.records}
            rows = [index for index, record in enumerate(records) if record.chunk_id not in existing]
            if not rows:
                return
            additions = np.ascontiguousarray(vectors[rows], dtype=np.float32)
            faiss.normalize_L2(additions)
            self.index.add(additions)
            self.records.extend(records[index] for index in rows)
            self.save()

    def search(self, query_vector: np.ndarray, limit: int = 20) -> list[tuple[ChunkMetadata, float]]:
        """Return highest cosine-similarity chunks from the persisted index."""
        if self.index.ntotal == 0:
            return []
        vector = np.ascontiguousarray(query_vector.reshape(1, -1), dtype=np.float32)
        if vector.shape[1] != self.dimension:
            raise ValueError("Query embedding dimension does not match the FAISS index.")
        faiss.normalize_L2(vector)
        scores, positions = self.index.search(vector, min(limit, self.index.ntotal))
        return [(self.records[position], float(score)) for score, position in zip(scores[0], positions[0]) if position >= 0]

    def delete_document(self, document_id: str) -> None:
        """Remove all vectors for a document by rebuilding the flat index."""
        with self._lock:
            retained = [record for record in self.records if record.document_id != document_id]
            if len(retained) == len(self.records):
                return
            positions = [index for index, record in enumerate(self.records) if record.document_id != document_id]
            rebuilt = faiss.IndexFlatIP(self.dimension)
            if positions:
                vectors = np.vstack([self.index.reconstruct(index) for index in positions]).astype(np.float32)
                rebuilt.add(vectors)
            self.index, self.records = rebuilt, retained
            self.save()

    def save(self) -> None:
        faiss.write_index(self.index, str(self.index_path))
        self.metadata_path.write_text(json.dumps([record.__dict__ for record in self.records], ensure_ascii=False), encoding="utf-8")
