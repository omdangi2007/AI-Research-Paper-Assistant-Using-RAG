"""Hybrid retrieval endpoint for the indexed research library."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.database import get_db
from app.models.schemas import SearchRequest, SearchResponse, SearchResult
from app.retrieval.factory import create_retriever

router = APIRouter(tags=["search"])


@router.post("/search", response_model=SearchResponse)
def search_library(request: SearchRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> SearchResponse:
    try:
        retrieved = create_retriever(db, settings).search(request.query, request.top_k or settings.top_k, request.document_ids, request.section)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Search service is unavailable.") from exc
    return SearchResponse(results=[SearchResult(chunk_id=item.metadata.chunk_id, document_id=item.metadata.document_id, filename=item.metadata.filename, title=item.metadata.title, page_number=item.metadata.page_number, section=item.metadata.section, text=item.metadata.text, semantic_score=item.semantic_score, bm25_score=item.bm25_score, hybrid_score=item.hybrid_score) for item in retrieved])
