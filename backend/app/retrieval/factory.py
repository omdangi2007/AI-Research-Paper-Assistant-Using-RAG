"""Factories for persistent retrieval services."""

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.embeddings.factory import create_embedding_provider
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.vector_store import FaissVectorStore


def create_retriever(db: Session, settings: Settings) -> HybridRetriever:
    """Construct a retrieval service with matching embedding and index dimensions."""
    embeddings = create_embedding_provider(settings)
    vector_store = FaissVectorStore(settings.vector_db_path, embeddings.dimension)
    return HybridRetriever(db, embeddings, vector_store, settings.hybrid_alpha)
