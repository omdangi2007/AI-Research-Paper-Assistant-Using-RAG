"""End-to-end grounded answer orchestration."""

import logging
import time
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.db import crud
from app.llm.base import ChatMessage
from app.llm.factory import create_llm_provider
from app.llm.prompts import RAG_SYSTEM_PROMPT
from app.rag.context_builder import ContextBuild, build_context
from app.rag.citation_validator import Citation, append_verified_citations, generate_citations, validate_citations
from app.rag.memory import load_history
from app.rag.query_rewriter import rewrite_query
from app.rag.query_router import QueryType, classify_query
from app.retrieval.factory import create_retriever
from app.retrieval.types import RetrievedChunk

logger = logging.getLogger(__name__)
INSUFFICIENT_EVIDENCE = "I couldn't find sufficient evidence in the uploaded papers to answer this."


@dataclass(frozen=True)
class RAGResult:
    conversation_id: str
    answer: str
    query_type: QueryType
    rewritten_query: str
    evidence: list[RetrievedChunk]
    context: str
    model: str | None
    latency_ms: float
    citations: list[Citation]


class RAGPipeline:
    """Coordinates memory, retrieval, context construction, and grounded generation."""

    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def answer(self, question: str, conversation_id: str | None = None, document_ids: list[str] | None = None) -> RAGResult:
        started = time.perf_counter()
        conversation = crud.get_or_create_conversation(self.db, conversation_id)
        history = load_history(self.db, conversation.id, self.settings.conversation_history_limit)
        rewritten = rewrite_query(question, history)
        query_type = classify_query(question)
        crud.add_message(self.db, conversation.id, "user", question)
        retrieved = create_retriever(self.db, self.settings).search(rewritten, self.settings.rerank_top_k, document_ids)
        context = build_context(retrieved, self.settings.max_context_tokens)
        if not context.evidence:
            answer, model, citations = INSUFFICIENT_EVIDENCE, None, []
        else:
            completion = create_llm_provider(self.settings).complete([ChatMessage(role="system", content=RAG_SYSTEM_PROMPT.format(context=context.text)), ChatMessage(role="user", content=question)], self.settings.chat_max_tokens)
            citations = generate_citations(context.evidence)
            answer, model = append_verified_citations(completion.content, citations), completion.model
            if not validate_citations(answer, citations, context.evidence):
                raise RuntimeError("Generated answer did not pass citation validation.")
        crud.add_message(self.db, conversation.id, "assistant", answer)
        self.db.commit()
        latency_ms = (time.perf_counter() - started) * 1000
        logger.info("rag_answer conversation_id=%s query_type=%s evidence=%s latency_ms=%.2f", conversation.id, query_type, len(context.evidence), latency_ms)
        return RAGResult(conversation_id=conversation.id, answer=answer, query_type=query_type, rewritten_query=rewritten, evidence=context.evidence, context=context.text, model=model, latency_ms=latency_ms, citations=citations)
