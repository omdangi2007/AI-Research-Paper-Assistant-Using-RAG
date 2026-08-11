"""Grounded conversational research-answer endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.database import get_db
from app.models.schemas import ChatDebugResponse, ChatRequest, ChatResponse, CitationResponse, EvidenceResponse
from app.rag.pipeline import RAGPipeline

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> ChatResponse:
    try:
        result = RAGPipeline(db, settings).answer(request.question, request.conversation_id, request.document_ids)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="The answer-generation service is unavailable.") from exc
    evidence = [EvidenceResponse(chunk_id=item.metadata.chunk_id, document_id=item.metadata.document_id, filename=item.metadata.filename, title=item.metadata.title, page_number=item.metadata.page_number, section=item.metadata.section, text=item.metadata.text, semantic_score=item.semantic_score, bm25_score=item.bm25_score, hybrid_score=item.hybrid_score) for item in result.evidence]
    debug = ChatDebugResponse(query_type=result.query_type, rewritten_query=result.rewritten_query, context=result.context) if request.debug else None
    citations = [CitationResponse(marker=item.marker, chunk_id=item.chunk_id, document_id=item.document_id, paper_title=item.paper_title, page_number=item.page_number, excerpt=item.excerpt) for item in result.citations]
    return ChatResponse(conversation_id=result.conversation_id, answer=result.answer, model=result.model, evidence=evidence, citations=citations, latency_ms=result.latency_ms, debug=debug)
