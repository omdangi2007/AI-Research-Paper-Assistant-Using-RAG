"""Common chat-completion interface for configurable LLM providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ChatCompletion:
    content: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class BaseLLMProvider(ABC):
    """Generates one assistant message from trusted system and user messages."""

    @abstractmethod
    def complete(self, messages: list[ChatMessage], max_tokens: int) -> ChatCompletion:
        """Return a completed answer or raise a safe provider error."""
