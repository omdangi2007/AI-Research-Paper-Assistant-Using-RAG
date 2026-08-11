"""Provider selection from application settings."""

from app.core.config import Settings
from app.embeddings.base import BaseEmbeddingProvider
from app.embeddings.local import LocalEmbeddingProvider
from app.embeddings.mistral import MistralEmbeddingProvider


def create_embedding_provider(settings: Settings) -> BaseEmbeddingProvider:
    """Create the configured embedding provider, preserving an offline demo path."""
    provider = settings.embedding_provider.lower()
    if provider == "local" or settings.demo_mode:
        return LocalEmbeddingProvider(settings.local_embedding_dimension)
    if provider == "mistral":
        return MistralEmbeddingProvider(settings.mistral_api_key, settings.mistral_embedding_model, settings.mistral_embedding_dimension, settings.embedding_timeout_seconds)
    raise ValueError(f"Unsupported EMBEDDING_PROVIDER: {settings.embedding_provider}")
