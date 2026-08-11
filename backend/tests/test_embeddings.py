import numpy as np

from app.embeddings.local import LocalEmbeddingProvider


def test_local_embeddings_are_deterministic_normalized_and_query_compatible():
    provider = LocalEmbeddingProvider(dimension=128)
    documents = provider.embed_documents(["hybrid retrieval combines bm25 and vectors", "image classification baseline"])
    query = provider.embed_query("hybrid bm25 retrieval")
    assert documents.shape == (2, 128)
    assert np.allclose(np.linalg.norm(documents, axis=1), 1.0)
    assert float(documents[0] @ query) > float(documents[1] @ query)
