"""Multi-paper comparison assembled from independently grounded analyses."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.analysis.service import PaperAnalysisService
from app.core.config import Settings
from app.rag.citation_validator import Citation, generate_citations


@dataclass(frozen=True)
class ComparisonPaper:
    document_id: str
    title: str


@dataclass(frozen=True)
class ComparisonCell:
    text: str
    citation_markers: list[int]


@dataclass(frozen=True)
class ComparisonRow:
    aspect: str
    cells: list[ComparisonCell]


@dataclass(frozen=True)
class PaperComparison:
    papers: list[ComparisonPaper]
    rows: list[ComparisonRow]
    citations: list[Citation]


class PaperComparator:
    """Compares selected papers without allowing one paper's evidence to leak into another."""

    aspects = (
        ("Problem", "problem"),
        ("Motivation", "motivation"),
        ("Methodology", "methodology"),
        ("Dataset", "datasets"),
        ("Model", "models"),
        ("Metrics", "metrics"),
        ("Results", "results"),
        ("Limitations", "limitations"),
    )

    def __init__(self, db: Session, settings: Settings) -> None:
        self.analysis = PaperAnalysisService(db, settings)

    def compare(self, document_ids: list[str]) -> PaperComparison:
        if not 2 <= len(document_ids) <= 5:
            raise ValueError("Select between 2 and 5 papers to compare.")
        if len(set(document_ids)) != len(document_ids):
            raise ValueError("Each selected paper must be unique.")
        summaries = [self.analysis.summarize(document_id) for document_id in document_ids]
        papers = [ComparisonPaper(document_id=document_id, title=evidence[0].metadata.title if evidence else "Untitled paper") for document_id, (_, evidence) in zip(document_ids, summaries)]
        citations: list[Citation] = []
        citation_markers_by_document: dict[str, list[int]] = {}
        for document_id, (_, evidence) in zip(document_ids, summaries):
            document_citations = generate_citations(evidence)
            markers: list[int] = []
            for citation in document_citations:
                marker = len(citations) + 1
                citations.append(Citation(marker=marker, chunk_id=citation.chunk_id, document_id=citation.document_id, paper_title=citation.paper_title, page_number=citation.page_number, excerpt=citation.excerpt))
                markers.append(marker)
            citation_markers_by_document[document_id] = markers
        rows: list[ComparisonRow] = []
        for label, field in self.aspects:
            cells: list[ComparisonCell] = []
            for document_id, (summary, _) in zip(document_ids, summaries):
                value = getattr(summary.information, field)
                text = "; ".join(value) if isinstance(value, list) else value
                cells.append(ComparisonCell(text=text, citation_markers=citation_markers_by_document[document_id] if text else []))
            rows.append(ComparisonRow(aspect=label, cells=cells))
        return PaperComparison(papers=papers, rows=rows, citations=citations)
