"""Evidence-grounded paper summary and structured extraction routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.analysis.service import PaperAnalysisService
from app.analysis.comparator import PaperComparator
from app.core.config import Settings, get_settings
from app.db.database import get_db
from app.models.schemas import AnalysisResponse, CitationResponse, ComparisonCellResponse, ComparisonPaperResponse, ComparisonRequest, ComparisonResponse, ComparisonRowResponse, ResearchInformationResponse
from app.rag.citation_validator import generate_citations

router = APIRouter(prefix="/papers", tags=["analysis"])


def _response(document_id: str, service: PaperAnalysisService) -> AnalysisResponse:
    summary, evidence = service.summarize(document_id)
    citations = generate_citations(evidence)
    information = summary.information
    return AnalysisResponse(document_id=document_id, information=ResearchInformationResponse(problem=information.problem, motivation=information.motivation, methodology=information.methodology, datasets=information.datasets, models=information.models, metrics=information.metrics, results=information.results, limitations=information.limitations, future_work=information.future_work), citations=[CitationResponse(marker=item.marker, chunk_id=item.chunk_id, document_id=item.document_id, paper_title=item.paper_title, page_number=item.page_number, excerpt=item.excerpt) for item in citations])


@router.post("/{document_id}/summarize", response_model=AnalysisResponse)
def summarize(document_id: str, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> AnalysisResponse:
    try:
        return _response(document_id, PaperAnalysisService(db, settings))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{document_id}/extract", response_model=AnalysisResponse)
def extract(document_id: str, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> AnalysisResponse:
    try:
        return _response(document_id, PaperAnalysisService(db, settings))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/compare", response_model=ComparisonResponse)
def compare(request: ComparisonRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> ComparisonResponse:
    try:
        comparison = PaperComparator(db, settings).compare(request.document_ids)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    return ComparisonResponse(papers=[ComparisonPaperResponse(document_id=paper.document_id, title=paper.title) for paper in comparison.papers], rows=[ComparisonRowResponse(aspect=row.aspect, cells=[ComparisonCellResponse(text=cell.text, citation_markers=cell.citation_markers) for cell in row.cells]) for row in comparison.rows], citations=[CitationResponse(marker=citation.marker, chunk_id=citation.chunk_id, document_id=citation.document_id, paper_title=citation.paper_title, page_number=citation.page_number, excerpt=citation.excerpt) for citation in comparison.citations])
