"""Structured research-information extraction with a deterministic offline fallback."""

import json
import re
from dataclasses import dataclass

from app.llm.base import ChatMessage
from app.llm.factory import create_llm_provider
from app.analysis.prompts import ANALYSIS_SYSTEM_PROMPT
from app.core.config import Settings
from app.retrieval.types import RetrievedChunk

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


@dataclass(frozen=True)
class ResearchInformation:
    problem: str
    motivation: str
    methodology: str
    datasets: list[str]
    models: list[str]
    metrics: list[str]
    results: str
    limitations: str
    future_work: str


def extract_research_information(evidence: list[RetrievedChunk], context: str, settings: Settings) -> ResearchInformation:
    """Extract documented research fields; malformed LLM JSON falls back to local evidence heuristics."""
    if not evidence:
        return ResearchInformation("", "", "", [], [], [], "", "", "")
    if not settings.demo_mode:
        completion = create_llm_provider(settings).complete([ChatMessage(role="system", content=ANALYSIS_SYSTEM_PROMPT.format(context=context)), ChatMessage(role="user", content="Extract the research information as JSON.")], settings.chat_max_tokens)
        parsed = _parse_json(completion.content)
        if parsed is not None:
            return parsed
    return _heuristic_extract(evidence)


def _parse_json(content: str) -> ResearchInformation | None:
    try:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.I)
        raw = json.loads(cleaned)
        if not isinstance(raw, dict):
            return None
        return ResearchInformation(problem=_string(raw, "problem"), motivation=_string(raw, "motivation"), methodology=_string(raw, "methodology"), datasets=_strings(raw, "datasets"), models=_strings(raw, "models"), metrics=_strings(raw, "metrics"), results=_string(raw, "results"), limitations=_string(raw, "limitations"), future_work=_string(raw, "future_work"))
    except (json.JSONDecodeError, TypeError):
        return None


def _string(data: dict[str, object], key: str) -> str:
    value = data.get(key, "")
    return value.strip() if isinstance(value, str) else ""


def _strings(data: dict[str, object], key: str) -> list[str]:
    value = data.get(key, [])
    if isinstance(value, list):
        return [item.strip() for item in value if isinstance(item, str) and item.strip()][:8]
    return [value.strip()] if isinstance(value, str) and value.strip() else []


def _heuristic_extract(evidence: list[RetrievedChunk]) -> ResearchInformation:
    sentences = [(item.metadata.section or "", sentence.strip()) for item in evidence for sentence in _SENTENCE_RE.split(item.metadata.text) if sentence.strip()]
    return ResearchInformation(
        problem=_best(sentences, ("abstract", "introduction"), ("problem", "study", "address", "propose")),
        motivation=_best(sentences, ("abstract", "introduction"), ("motivat", "challenge", "need", "aim")),
        methodology=_best(sentences, ("method", "methodology", "approach"), ("method", "pipeline", "use", "evaluate")),
        datasets=_matching(sentences, ("dataset", "benchmark", "corpus", "cifar", "imagenet")),
        models=_matching(sentences, ("model", "transformer", "bert", "resnet", "embedding")),
        metrics=_matching(sentences, ("accuracy", "precision", "recall", "f1", "metric")),
        results=_best(sentences, ("results", "experiments"), ("improve", "outperform", "result", "accuracy")),
        limitations=_best(sentences, ("limitations", "discussion"), ("limitation", "however", "constraint", "drawback")),
        future_work=_best(sentences, ("future work", "conclusion"), ("future", "further", "next")),
    )


def _best(sentences: list[tuple[str, str]], preferred_sections: tuple[str, ...], keywords: tuple[str, ...]) -> str:
    for section, sentence in sentences:
        if any(name in section.lower() for name in preferred_sections) and any(keyword in sentence.lower() for keyword in keywords):
            return sentence
    for _, sentence in sentences:
        if any(keyword in sentence.lower() for keyword in keywords):
            return sentence
    return ""


def _matching(sentences: list[tuple[str, str]], keywords: tuple[str, ...]) -> list[str]:
    matches = [sentence for _, sentence in sentences if any(keyword in sentence.lower() for keyword in keywords)]
    return list(dict.fromkeys(matches))[:3]
