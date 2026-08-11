"""Mistral Embeddings API provider with bounded retries and useful failures."""

import logging
import time

import httpx
import numpy as np

from app.embeddings.base import BaseEmbeddingProvider

logger = logging.getLogger(__name__)


class MistralEmbeddingProvider(BaseEmbeddingProvider):
    """Embeds text through Mistral's public REST API without coupling to its SDK."""

    endpoint = "https://api.mistral.ai/v1/embeddings"

    def __init__(self, api_key: str | None, model: str | None, dimension: int | None, timeout_seconds: float = 30.0, retries: int = 2) -> None:
        if not api_key:
            raise ValueError("MISTRAL_API_KEY is required when EMBEDDING_PROVIDER=mistral.")
        if not model:
            raise ValueError("MISTRAL_EMBEDDING_MODEL is required when EMBEDDING_PROVIDER=mistral.")
        if dimension is None:
            raise ValueError("MISTRAL_EMBEDDING_DIMENSION is required when EMBEDDING_PROVIDER=mistral.")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.retries = retries
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not texts:
            known_dimension = self._dimension or 0
            return np.empty((0, known_dimension), dtype=np.float32)
        payload = {"model": self.model, "input": texts}
        for attempt in range(self.retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.post(self.endpoint, headers={"Authorization": f"Bearer {self.api_key}"}, json=payload)
                if response.status_code in {408, 429} or response.status_code >= 500:
                    raise httpx.HTTPStatusError("retryable Mistral response", request=response.request, response=response)
                response.raise_for_status()
                data = response.json().get("data", [])
                vectors = np.asarray([item["embedding"] for item in sorted(data, key=lambda item: item["index"])], dtype=np.float32)
                if vectors.shape[0] != len(texts) or vectors.ndim != 2:
                    raise ValueError("Mistral returned malformed embedding data.")
                norms = np.linalg.norm(vectors, axis=1, keepdims=True)
                vectors = np.divide(vectors, norms, out=vectors, where=norms != 0)
                if vectors.shape[1] != self._dimension:
                    raise ValueError("Mistral response dimension differs from MISTRAL_EMBEDDING_DIMENSION.")
                return vectors
            except (httpx.HTTPError, ValueError) as exc:
                if attempt == self.retries:
                    raise RuntimeError("Embedding request to Mistral failed after retries.") from exc
                time.sleep(0.5 * (2**attempt))
                logger.warning("mistral_embedding_retry attempt=%s", attempt + 1)
        raise AssertionError("unreachable")
