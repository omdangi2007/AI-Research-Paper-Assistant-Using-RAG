"""Paper summary assembly from extracted, evidence-backed research fields."""

from dataclasses import dataclass

from app.analysis.extractor import ResearchInformation, extract_research_information
from app.core.config import Settings
from app.rag.context_builder import build_context
from app.retrieval.types import RetrievedChunk


@dataclass(frozen=True)
class PaperSummary:
    information: ResearchInformation
    context: str


def summarize_paper(evidence: list[RetrievedChunk], settings: Settings) -> PaperSummary:
    """Produce a structured summary with empty fields where a paper lacks evidence."""
    context = build_context(evidence, settings.max_context_tokens)
    return PaperSummary(information=extract_research_information(context.evidence, context.text, settings), context=context.text)
