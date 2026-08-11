"""Read endpoint for the latest persisted RAG evaluation run."""

import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import crud
from app.db.database import get_db
from app.models.schemas import EvaluationResponse

router = APIRouter(tags=["evaluation"])


@router.get("/evaluation", response_model=EvaluationResponse | None)
def latest_evaluation(db: Session = Depends(get_db)) -> EvaluationResponse | None:
    result = crud.latest_evaluation_result(db)
    if result is None:
        return None
    return EvaluationResponse(id=result.id, dataset_name=result.dataset_name, question_count=result.question_count, retrieval_precision=result.retrieval_precision, retrieval_recall=result.retrieval_recall, faithfulness=result.faithfulness, citation_accuracy=result.citation_accuracy, average_latency_ms=result.average_latency_ms, details=json.loads(result.details_json), created_at=result.created_at)
