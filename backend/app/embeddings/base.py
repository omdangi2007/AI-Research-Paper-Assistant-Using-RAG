"""Interfaces shared by all embedding implementations."""

from abc import ABC, abstractmethod

import numpy as np


class BaseEmbeddingProvider(ABC):
    """Turns text into normalized float vectors suitable for cosine similarity."""

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Vector dimensionality emitted by this provider."""

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Embed a batch of document texts as an n-by-d float32 matrix."""

    def embed_text(self, text: str) -> np.ndarray:
        """Embed one piece of text."""
        return self.embed_documents([text])[0]

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a query using the same compatible vector space."""
        return self.embed_text(query)
