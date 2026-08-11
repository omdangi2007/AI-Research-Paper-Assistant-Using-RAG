"""Mistral Chat Completions provider with strict response parsing and retries."""

import logging
import time

import httpx

from app.llm.base import BaseLLMProvider, ChatCompletion, ChatMessage

logger = logging.getLogger(__name__)


class MistralLLMProvider(BaseLLMProvider):
    """Mistral REST chat provider; credentials are used only in request headers."""

    endpoint = "https://api.mistral.ai/v1/chat/completions"

    def __init__(self, api_key: str | None, model: str | None, timeout_seconds: float = 45.0, retries: int = 2) -> None:
        if not api_key:
            raise ValueError("MISTRAL_API_KEY is required when DEMO_MODE=false.")
        if not model:
            raise ValueError("MISTRAL_CHAT_MODEL is required when DEMO_MODE=false.")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.retries = retries

    def complete(self, messages: list[ChatMessage], max_tokens: int) -> ChatCompletion:
        payload = {"model": self.model, "messages": [message.__dict__ for message in messages], "temperature": 0.0, "max_tokens": max_tokens}
        for attempt in range(self.retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.post(self.endpoint, headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}, json=payload)
                if response.status_code in {408, 429} or response.status_code >= 500:
                    raise httpx.HTTPStatusError("retryable Mistral response", request=response.request, response=response)
                response.raise_for_status()
                body = response.json()
                content = _extract_content(body)
                usage = body.get("usage") or {}
                return ChatCompletion(content=content, model=body.get("model") or self.model, prompt_tokens=usage.get("prompt_tokens"), completion_tokens=usage.get("completion_tokens"))
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                if attempt == self.retries:
                    raise RuntimeError("Chat request to Mistral failed after retries.") from exc
                logger.warning("mistral_chat_retry attempt=%s", attempt + 1)
                time.sleep(0.5 * (2**attempt))
        raise AssertionError("unreachable")


def _extract_content(body: dict[str, object]) -> str:
    try:
        content = body["choices"][0]["message"]["content"]  # type: ignore[index]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("Mistral returned a malformed chat response.") from exc
    if isinstance(content, str) and content.strip():
        return content.strip()
    if isinstance(content, list):
        text = "".join(part.get("text", "") for part in content if isinstance(part, dict)).strip()
        if text:
            return text
    raise ValueError("Mistral returned an empty chat response.")
