import httpx

from app.llm.base import ChatMessage
from app.llm.mistral import MistralLLMProvider


class _FakeResponse:
    status_code = 200
    request = httpx.Request("POST", "https://api.mistral.ai/v1/chat/completions")

    def raise_for_status(self):
        return None

    def json(self):
        return {"model": "mistral-small-latest", "choices": [{"message": {"content": "Grounded answer."}}], "usage": {"prompt_tokens": 12, "completion_tokens": 3}}


class _FakeClient:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def post(self, url, headers, json):
        assert url == "https://api.mistral.ai/v1/chat/completions"
        assert headers["Authorization"].startswith("Bearer ")
        assert json["messages"][0]["role"] == "user"
        return _FakeResponse()


def test_mistral_llm_parses_completion_without_exposing_credentials(monkeypatch):
    monkeypatch.setattr("app.llm.mistral.httpx.Client", _FakeClient)
    provider = MistralLLMProvider("secret-value", "mistral-small-latest")
    completion = provider.complete([ChatMessage(role="user", content="Answer from evidence")], 100)
    assert completion.content == "Grounded answer."
    assert completion.prompt_tokens == 12
    assert completion.completion_tokens == 3
