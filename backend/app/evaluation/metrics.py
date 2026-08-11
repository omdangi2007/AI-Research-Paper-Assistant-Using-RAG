"""Transparent, dependency-light metrics for early RAG regression testing."""

import re

from app.retrieval.types import RetrievedChunk

_TOKEN_RE = re.compile(r"\b[a-zA-Z]{3,}\b")
_STOPWORDS = {"the", "and", "for", "that", "this", "with", "from", "based", "retrieved", "evidence", "paper", "answer"}


def relevant_to_expectation(item: RetrievedChunk, expected_document: str, expected_pages: list[int]) -> bool:
    """Match retrieved evidence to declared document/page ground truth."""
    expected = expected_document.strip().lower()
    document_matches = not expected or expected in {item.metadata.document_id.lower(), item.metadata.title.lower(), item.metadata.filename.lower()}
    page_matches = not expected_pages or item.metadata.page_number in expected_pages
    return document_matches and page_matches


def precision(retrieved: list[RetrievedChunk], expected_document: str, expected_pages: list[int]) -> float:
    if not retrieved:
        return 0.0
    return sum(relevant_to_expectation(item, expected_document, expected_pages) for item in retrieved) / len(retrieved)


def recall(retrieved: list[RetrievedChunk], expected_document: str, expected_pages: list[int]) -> float:
    return float(any(relevant_to_expectation(item, expected_document, expected_pages) for item in retrieved))


def faithfulness(answer: str, evidence: list[RetrievedChunk]) -> float:
    """Approximate claim support by measuring substantive answer-token evidence overlap."""
    answer_tokens = {token.lower() for token in _TOKEN_RE.findall(re.sub(r"\[\d+]", "", answer)) if token.lower() not in _STOPWORDS}
    if not answer_tokens:
        return 1.0
    evidence_tokens = {token.lower() for item in evidence for token in _TOKEN_RE.findall(item.metadata.text)}
    return len(answer_tokens & evidence_tokens) / len(answer_tokens)
