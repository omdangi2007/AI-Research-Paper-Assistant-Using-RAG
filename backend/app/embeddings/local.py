"""Dependency-light deterministic local embeddings for demo mode and testing."""

import hashlib
import re

import numpy as np

from app.embeddings.base import BaseEmbeddingProvider

_TOKEN_RE = re.compile(r"\b[\w-]+\b", re.UNICODE)


class LocalEmbeddingProvider(BaseEmbeddingProvider):
    """Feature-hashing embedding provider with word and bigram semantic signals.

    It is intentionally local, deterministic, and requires no model download. Production
    users can select the Mistral provider for higher-quality embeddings.
    """

    def __init__(self, dimension: int = 384) -> None:
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        vectors = np.zeros((len(texts), self.dimension), dtype=np.float32)
        for row, text in enumerate(texts):
            tokens = [token.lower() for token in _TOKEN_RE.findall(text)]
            features = tokens + [f"{left}_{right}" for left, right in zip(tokens, tokens[1:])]
            for feature in features:
                digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
                encoded = int.from_bytes(digest, "big")
                vectors[row, encoded % self.dimension] += -1.0 if encoded & 1 else 1.0
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return np.divide(vectors, norms, out=vectors, where=norms != 0)
