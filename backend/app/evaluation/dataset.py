"""Evaluation dataset loading and schema validation."""

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class EvaluationCase:
    question: str
    expected_answer: str
    expected_document: str
    expected_pages: list[int]


def load_dataset(path: Path) -> list[EvaluationCase]:
    """Load explicit question/answer/document expectations from JSON."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Evaluation dataset must be a JSON array.")
    cases: list[EvaluationCase] = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict) or not isinstance(item.get("question"), str):
            raise ValueError(f"Invalid evaluation case at index {index}.")
        pages = item.get("expected_pages", [])
        if not isinstance(pages, list) or not all(isinstance(page, int) and page > 0 for page in pages):
            raise ValueError(f"Invalid expected_pages at index {index}.")
        cases.append(EvaluationCase(question=item["question"], expected_answer=str(item.get("expected_answer", "")), expected_document=str(item.get("expected_document", "")), expected_pages=pages))
    return cases
