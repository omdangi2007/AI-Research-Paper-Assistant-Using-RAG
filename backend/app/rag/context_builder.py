"""Build a bounded evidence context from retrieved chunks."""

from dataclasses import dataclass

from app.retrieval.types import RetrievedChunk


@dataclass(frozen=True)
class ContextBuild:
    text: str
    evidence: list[RetrievedChunk]


def build_context(chunks: list[RetrievedChunk], max_tokens: int) -> ContextBuild:
    """Fit page-preserving evidence into an approximate token budget."""
    remaining = max_tokens * 4
    sections: list[str] = []
    included: list[RetrievedChunk] = []
    for index, chunk in enumerate(chunks, start=1):
        header = f"[E{index}] {chunk.metadata.title} | page {chunk.metadata.page_number}"
        if chunk.metadata.section:
            header += f" | {chunk.metadata.section}"
        body = chunk.metadata.text.strip()
        candidate = f"{header}\n{body}"
        if len(candidate) > remaining:
            if not included:
                candidate = candidate[:remaining].rsplit(" ", 1)[0]
            else:
                break
        sections.append(candidate)
        included.append(chunk)
        remaining -= len(candidate)
        if remaining <= 0:
            break
    return ContextBuild(text="\n\n".join(sections), evidence=included)
