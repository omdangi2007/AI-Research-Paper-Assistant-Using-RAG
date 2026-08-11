"""LLM provider selection."""

from app.core.config import Settings
from app.llm.base import BaseLLMProvider
from app.llm.local import LocalGroundedLLMProvider
from app.llm.mistral import MistralLLMProvider


def create_llm_provider(settings: Settings) -> BaseLLMProvider:
    if settings.demo_mode:
        return LocalGroundedLLMProvider()
    return MistralLLMProvider(settings.mistral_api_key, settings.mistral_chat_model, settings.chat_timeout_seconds)
