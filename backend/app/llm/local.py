"""Offline extractive answer provider for safe demo-mode development."""

import re

from app.llm.base import BaseLLMProvider, ChatCompletion, ChatMessage


class LocalGroundedLLMProvider(BaseLLMProvider):
    """Returns the strongest supplied evidence sentence rather than inventing facts."""

    def complete(self, messages: list[ChatMessage], max_tokens: int) -> ChatCompletion:
        system_message = next((message.content for message in messages if message.role == "system"), "")
        evidence = re.findall(r"\[E\d+\][^\n]*\n(.+?)(?=\n\[E\d+\]|\Z)", system_message, re.S)
        if not evidence:
            answer = "I couldn't find sufficient evidence in the uploaded papers to answer this."
        else:
            sentence = re.split(r"(?<=[.!?])\s+", evidence[0].strip())[0]
            answer = f"Based on the retrieved evidence: {sentence}"
        return ChatCompletion(content=answer[: max_tokens * 5], model="local-grounded-demo")
