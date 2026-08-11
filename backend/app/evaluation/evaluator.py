"""Evaluation orchestration and persistence."""

import json
from dataclasses import dataclass
from statistics import mean

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.db import crud
from app.db.models import EvaluationResult
from app.evaluation.dataset import EvaluationCase
from app.evaluation.metrics import faithfulness, precision, recall
from app.rag.citation_validator import validate_citations
from app.rag.pipeline import RAGPipeline


@dataclass(frozen=True)
class EvaluationMetrics:
    question_count: int
    retrieval_precision: float
    retrieval_recall: float
    faithfulness: float
    citation_accuracy: float
    average_latency_ms: float
    case_details: list[dict[str, object]]


class RAGEvaluator:
    """Runs a labelled evaluation set through the same production RAG pipeline."""

    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def evaluate(self, cases: list[EvaluationCase]) -> EvaluationMetrics:
        if not cases:
            return EvaluationMetrics(0, 0.0, 0.0, 0.0, 0.0, 0.0, [])
        precisions: list[float] = []
        recalls: list[float] = []
        faithfulness_scores: list[float] = []
        citation_scores: list[float] = []
        latencies: list[float] = []
        details: list[dict[str, object]] = []
        for case in cases:
            result = RAGPipeline(self.db, self.settings).answer(case.question)
            precisions.append(precision(result.evidence, case.expected_document, case.expected_pages))
            recalls.append(recall(result.evidence, case.expected_document, case.expected_pages))
            faithfulness_scores.append(faithfulness(result.answer, result.evidence))
            citation_scores.append(float(validate_citations(result.answer, result.citations, result.evidence)))
            latencies.append(result.latency_ms)
            details.append({"question": case.question, "retrieved_chunk_ids": [item.metadata.chunk_id for item in result.evidence], "retrieval_precision": precisions[-1], "retrieval_recall": recalls[-1], "faithfulness": faithfulness_scores[-1], "citation_accuracy": citation_scores[-1], "latency_ms": latencies[-1]})
        return EvaluationMetrics(question_count=len(cases), retrieval_precision=mean(precisions), retrieval_recall=mean(recalls), faithfulness=mean(faithfulness_scores), citation_accuracy=mean(citation_scores), average_latency_ms=mean(latencies), case_details=details)

    def evaluate_and_store(self, cases: list[EvaluationCase], dataset_name: str) -> EvaluationResult:
        metrics = self.evaluate(cases)
        record = EvaluationResult(dataset_name=dataset_name, question_count=metrics.question_count, retrieval_precision=metrics.retrieval_precision, retrieval_recall=metrics.retrieval_recall, faithfulness=metrics.faithfulness, citation_accuracy=metrics.citation_accuracy, average_latency_ms=metrics.average_latency_ms, details_json=json.dumps(metrics.case_details))
        return crud.create_evaluation_result(self.db, record)
