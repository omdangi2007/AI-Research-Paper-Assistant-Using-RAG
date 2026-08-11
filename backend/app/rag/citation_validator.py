"""Backend-owned citation creation and validation for retrieved evidence."""

from dataclasses import dataclass
import re

from app.retrieval.types import RetrievedChunk

_MARKER_RE = re.compile(r"\[(\d+)]")


@dataclass(frozen=True)
class Citation:
    marker: int
    chunk_id: str
    document_id: str
    paper_title: str
    page_number: int
    excerpt: str


def generate_citations(evidence: list[RetrievedChunk], maximum: int = 3) -> list[Citation]:
    """Create stable citation records exclusively from retrieved chunk metadata."""
    citations: list[Citation] = []
    seen: set[str] = set()
    for item in evidence:
        if item.metadata.chunk_id in seen:
            continue
        seen.add(item.metadata.chunk_id)
        citations.append(Citation(marker=len(citations) + 1, chunk_id=item.metadata.chunk_id, document_id=item.metadata.document_id, paper_title=item.metadata.title, page_number=item.metadata.page_number, excerpt=item.metadata.text[:500]))
        if len(citations) == maximum:
            break
    return citations


def append_verified_citations(answer: str, citations: list[Citation]) -> str:
    """Append backend-generated markers, leaving insufficient-evidence replies unchanged."""
    if not citations:
        return answer
    suffix = " ".join(f"[{citation.marker}]" for citation in citations)
    return f"{answer.rstrip()} {suffix}"


def validate_citations(answer: str, citations: list[Citation], evidence: list[RetrievedChunk]) -> bool:
    """Verify marker presence and that every citation maps to a retrieved valid page."""
    evidence_by_id = {item.metadata.chunk_id: item for item in evidence}
    markers = {int(marker) for marker in _MARKER_RE.findall(answer)}
    if not citations:
        return not markers
    if markers != {citation.marker for citation in citations}:
        return False
    return all(citation.page_number > 0 and citation.chunk_id in evidence_by_id and evidence_by_id[citation.chunk_id].metadata.document_id == citation.document_id for citation in citations)
