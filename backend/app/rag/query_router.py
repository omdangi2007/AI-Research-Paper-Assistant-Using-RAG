"""Lightweight deterministic routing for research-oriented questions."""

from enum import StrEnum


class QueryType(StrEnum):
    FACTUAL = "factual"
    METHODOLOGY = "methodology"
    DATASET = "dataset"
    RESULTS = "results"
    LIMITATIONS = "limitations"
    COMPARISON = "comparison"
    SUMMARIZATION = "summarization"


def classify_query(query: str) -> QueryType:
    """Classify likely query intent without an extra LLM request."""
    lowered = query.lower()
    if any(word in lowered for word in ("compare", "difference", "versus", " vs. ", " vs ")):
        return QueryType.COMPARISON
    if any(word in lowered for word in ("summarize", "summary", "overview")):
        return QueryType.SUMMARIZATION
    if any(word in lowered for word in ("method", "methodology", "approach", "architecture")):
        return QueryType.METHODOLOGY
    if any(word in lowered for word in ("dataset", "data set", "benchmark", "corpus")):
        return QueryType.DATASET
    if any(word in lowered for word in ("result", "accuracy", "metric", "performance", "score")):
        return QueryType.RESULTS
    if any(word in lowered for word in ("limitation", "drawback", "weakness", "future work")):
        return QueryType.LIMITATIONS
    return QueryType.FACTUAL
