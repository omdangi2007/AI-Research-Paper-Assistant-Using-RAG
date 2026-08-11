from app.rag.citation_validator import append_verified_citations, generate_citations, validate_citations
from app.retrieval.types import ChunkMetadata, RetrievedChunk


def _evidence() -> list[RetrievedChunk]:
    metadata = ChunkMetadata(chunk_id="chunk-1", document_id="doc-1", filename="paper.pdf", title="Evidence Paper", page_number=4, section="Results", text="The reported result is supported by this evidence.")
    return [RetrievedChunk(metadata=metadata, semantic_score=0.8, bm25_score=0.4, hybrid_score=0.7)]


def test_generated_citations_are_validated_against_retrieved_evidence():
    evidence = _evidence()
    citations = generate_citations(evidence)
    answer = append_verified_citations("The system reports a result.", citations)
    assert answer.endswith("[1]")
    assert citations[0].paper_title == "Evidence Paper"
    assert validate_citations(answer, citations, evidence)


def test_citation_validation_rejects_ungrounded_or_missing_markers():
    evidence = _evidence()
    citations = generate_citations(evidence)
    assert not validate_citations("The system reports a result.", citations, evidence)
