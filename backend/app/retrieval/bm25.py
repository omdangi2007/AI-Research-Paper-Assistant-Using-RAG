"""Small BM25 implementation that keeps lexical retrieval local and inspectable."""

from collections import Counter
import math
import re

from app.retrieval.types import ChunkMetadata

_TOKEN_RE = re.compile(r"\b[\w-]+\b", re.UNICODE)


class BM25Index:
    """Okapi BM25 index rebuilt from persistent chunk records when retrieval runs."""

    def __init__(self, records: list[ChunkMetadata], k1: float = 1.5, b: float = 0.75) -> None:
        self.records = records
        self.k1 = k1
        self.b = b
        self.tokens = [[token.lower() for token in _TOKEN_RE.findall(record.text)] for record in records]
        self.lengths = [len(tokens) for tokens in self.tokens]
        self.average_length = sum(self.lengths) / len(self.lengths) if self.lengths else 0.0
        self.document_frequency: Counter[str] = Counter()
        for tokens in self.tokens:
            self.document_frequency.update(set(tokens))

    def search(self, query: str, limit: int = 20) -> list[tuple[ChunkMetadata, float]]:
        query_tokens = set(token.lower() for token in _TOKEN_RE.findall(query))
        if not query_tokens or not self.records:
            return []
        score_rows: list[tuple[int, float]] = []
        count = len(self.records)
        for index, tokens in enumerate(self.tokens):
            frequencies = Counter(tokens)
            score = 0.0
            for token in query_tokens:
                frequency = frequencies[token]
                if not frequency:
                    continue
                idf = math.log(1 + (count - self.document_frequency[token] + 0.5) / (self.document_frequency[token] + 0.5))
                denominator = frequency + self.k1 * (1 - self.b + self.b * self.lengths[index] / self.average_length)
                score += idf * frequency * (self.k1 + 1) / denominator
            if score > 0:
                score_rows.append((index, score))
        return [(self.records[index], score) for index, score in sorted(score_rows, key=lambda row: row[1], reverse=True)[:limit]]
