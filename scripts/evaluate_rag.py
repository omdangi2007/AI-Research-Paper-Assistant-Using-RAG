"""Run a labelled evaluation dataset through ResearchRAG and persist aggregate metrics."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.db.database import SessionLocal, init_db  # noqa: E402
from app.evaluation.dataset import load_dataset  # noqa: E402
from app.evaluation.evaluator import RAGEvaluator  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ResearchRAG against a labelled JSON dataset.")
    parser.add_argument("--dataset", type=Path, default=ROOT / "data" / "evaluation" / "questions.json")
    args = parser.parse_args()
    if not args.dataset.exists():
        raise SystemExit(f"Evaluation dataset not found: {args.dataset}")
    get_settings.cache_clear()
    settings = get_settings()
    init_db()
    cases = load_dataset(args.dataset)
    with SessionLocal() as db:
        result = RAGEvaluator(db, settings).evaluate_and_store(cases, args.dataset.name)
    print(json.dumps({"retrieval_precision": result.retrieval_precision, "retrieval_recall": result.retrieval_recall, "faithfulness": result.faithfulness, "citation_accuracy": result.citation_accuracy, "average_latency_ms": result.average_latency_ms, "question_count": result.question_count}, indent=2))


if __name__ == "__main__":
    main()
