from app.retrieval.bm25 import BM25Index
from app.retrieval.types import ChunkMetadata


def _record(identifier: str, text: str, document_id: str = "document-1") -> ChunkMetadata:
    return ChunkMetadata(chunk_id=identifier, document_id=document_id, filename=f"{document_id}.pdf", title=document_id, page_number=1, section="Methodology", text=text)


def test_bm25_prioritizes_lexically_relevant_chunk():
    relevant = _record("relevant", "The transformer baseline uses a contrastive objective and BM25 retrieval.")
    irrelevant = _record("irrelevant", "The laboratory measured humidity and temperature over seven days.")
    results = BM25Index([irrelevant, relevant]).search("BM25 contrastive retrieval", limit=2)
    assert results[0][0].chunk_id == "relevant"
    assert results[0][1] > 0


def test_upload_indexes_and_hybrid_search_returns_evidence(client, research_pdf_bytes):
    uploaded = client.post("/api/documents/upload", files={"file": ("study.pdf", research_pdf_bytes, "application/pdf")})
    assert uploaded.status_code == 201, uploaded.text
    document_id = uploaded.json()["document"]["id"]

    response = client.post("/api/search", json={"query": "What combines semantic and lexical retrieval?", "top_k": 3, "document_ids": [document_id], "section": "Introduction"})
    assert response.status_code == 200, response.text
    results = response.json()["results"]
    assert results
    assert results[0]["document_id"] == document_id
    assert results[0]["page_number"] == 1
    assert results[0]["section"] == "Introduction"
    assert results[0]["hybrid_score"] >= 0


def test_faiss_store_persists_between_instances(tmp_path):
    from app.embeddings.local import LocalEmbeddingProvider
    from app.retrieval.vector_store import FaissVectorStore

    provider = LocalEmbeddingProvider(128)
    record = _record("chunk-one", "Semantic similarity finds related research papers.")
    first = FaissVectorStore(tmp_path, 128)
    first.add_documents(provider.embed_documents([record.text]), [record])
    second = FaissVectorStore(tmp_path, 128)
    results = second.search(provider.embed_query("related research"))
    assert len(results) == 1
    assert results[0][0].chunk_id == "chunk-one"
