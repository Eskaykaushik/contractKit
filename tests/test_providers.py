import asyncio

import pytest

from conftest import FakeOpenAICompatClient
from contractKit import create_provider
from contractKit.errors import (
    InvalidApiKeyError,
    ProviderError,
    ProviderRateLimitError,
)
from contractKit.llm.base import LLMMessage
from contractKit.llm.providers import (
    AnthropicProvider,
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)


def test_create_provider_returns_registered_types():
    assert isinstance(create_provider("openai", api_key="k"), OpenAIProvider)
    assert isinstance(create_provider("groq", api_key="k"), GroqProvider)
    assert isinstance(create_provider("anthropic", api_key="k"), AnthropicProvider)
    assert isinstance(create_provider("gemini", api_key="k"), GeminiProvider)
    assert isinstance(create_provider("ollama"), OllamaProvider)


def test_providers_require_api_key():
    with pytest.raises(InvalidApiKeyError):
        OpenAIProvider(api_key=None)
    with pytest.raises(InvalidApiKeyError):
        GroqProvider(api_key=None)
    with pytest.raises(InvalidApiKeyError):
        AnthropicProvider(api_key=None)
    with pytest.raises(InvalidApiKeyError):
        GeminiProvider(api_key=None)


def test_openai_provider_generate_and_agenerate(monkeypatch):
    provider = OpenAIProvider(api_key="sk-test")
    sync_fake = FakeOpenAICompatClient(content='{"clauses": []}')
    async_fake = FakeOpenAICompatClient(content='{"clauses": []}', async_=True)
    monkeypatch.setattr(provider, "_sync_client", lambda: sync_fake)
    monkeypatch.setattr(provider, "_async_client", lambda: async_fake)

    sync = provider.generate(
        [LLMMessage(role="user", content="hi")], json_mode=True
    )
    assert sync.content == '{"clauses": []}'
    assert sync.model == "gpt-4o-mini"

    async_result = asyncio.run(
        provider.agenerate([LLMMessage(role="user", content="hi")], json_mode=True)
    )
    assert async_result.content == '{"clauses": []}'


def test_openai_provider_maps_rate_limit(monkeypatch):
    import httpx
    import openai

    provider = OpenAIProvider(api_key="sk-test")
    request = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
    response = httpx.Response(429, request=request)
    exc = openai.RateLimitError(
        "Rate limited", response=response, body={"error": {"message": "rate"}}
    )
    fake = FakeOpenAICompatClient(error=exc)
    monkeypatch.setattr(provider, "_sync_client", lambda: fake)

    with pytest.raises(ProviderRateLimitError):
        provider.generate([LLMMessage(role="user", content="hi")])


def test_groq_provider_generate(monkeypatch):
    provider = GroqProvider(api_key="gsk-test")
    sync_fake = FakeOpenAICompatClient(content='{"clauses": []}')
    async_fake = FakeOpenAICompatClient(content='{"clauses": []}', async_=True)
    monkeypatch.setattr(provider, "_sync_client", lambda: sync_fake)
    monkeypatch.setattr(provider, "_async_client", lambda: async_fake)

    sync = provider.generate([LLMMessage(role="user", content="hi")], json_mode=True)
    assert sync.content == '{"clauses": []}'
    async_result = asyncio.run(
        provider.agenerate([LLMMessage(role="user", content="hi")])
    )
    assert async_result.content == '{"clauses": []}'


class _FakeAnthropicMessages:
    def __init__(self, content=None, error=None, async_=False):
        self._content = content
        self._error = error
        self._async_ = async_

    def _result(self, **kwargs):
        if self._error:
            raise self._error
        return _FakeAnthropicResponse(self._content)

    def create(self, **kwargs):
        return self._result(**kwargs)

    async def acreate(self, **kwargs):
        return self._result(**kwargs)


class _FakeAsyncAnthropicMessages(_FakeAnthropicMessages):
    async def create(self, **kwargs):
        return self._result(**kwargs)


class _FakeAnthropicBlock:
    def __init__(self, text):
        self.type = "text"
        self.text = text


class _FakeAnthropicResponse:
    def __init__(self, text):
        self.content = [_FakeAnthropicBlock(text)]


class _FakeAnthropicClient:
    def __init__(self, content="", error=None, async_=False):
        messages_cls = _FakeAsyncAnthropicMessages if async_ else _FakeAnthropicMessages
        self.messages = messages_cls(content=content, error=error, async_=async_)


def test_anthropic_provider_generate_and_agenerate(monkeypatch):
    provider = AnthropicProvider(api_key="sk-ant-test")
    sync_fake = _FakeAnthropicClient(content='{"clauses": []}')
    async_fake = _FakeAnthropicClient(content='{"clauses": []}', async_=True)
    monkeypatch.setattr(provider, "_sync_client", lambda: sync_fake)
    monkeypatch.setattr(provider, "_async_client", lambda: async_fake)

    sync = provider.generate([LLMMessage(role="user", content="hi")], json_mode=True)
    assert sync.content == '{"clauses": []}'

    async_result = asyncio.run(
        provider.agenerate([LLMMessage(role="user", content="hi")])
    )
    assert async_result.content == '{"clauses": []}'


class _FakeGeminiModel:
    def __init__(self, *args, **kwargs):
        pass

    def generate_content(self, content, generation_config=None):
        return _FakeGeminiResponse()

    async def generate_content_async(self, content, generation_config=None):
        return _FakeGeminiResponse()


class _FakeGeminiResponse:
    text = '{"summary": ["ok"]}'


def test_gemini_provider_generate_and_agenerate(monkeypatch):
    import google.generativeai as genai

    monkeypatch.setattr(genai, "configure", lambda **kwargs: None)
    monkeypatch.setattr(genai, "GenerativeModel", _FakeGeminiModel)

    provider = GeminiProvider(api_key="g-test")

    sync = provider.generate([LLMMessage(role="user", content="hi")], json_mode=True)
    assert sync.content == '{"summary": ["ok"]}'

    async_result = asyncio.run(
        provider.agenerate([LLMMessage(role="user", content="hi")])
    )
    assert async_result.content == '{"summary": ["ok"]}'


def test_ollama_provider_generate_and_agenerate(monkeypatch):
    import ollama

    class _FakeOllamaMessage:
        content = '{"clauses": []}'

    class _FakeOllamaResponse:
        message = _FakeOllamaMessage()

    class _FakeChatClient:
        def chat(self, **kwargs):
            return _FakeOllamaResponse()

    class _FakeAsyncChatClient:
        async def chat(self, **kwargs):
            return _FakeOllamaResponse()

    monkeypatch.setattr(ollama, "Client", lambda *a, **k: _FakeChatClient())
    monkeypatch.setattr(ollama, "AsyncClient", lambda *a, **k: _FakeAsyncChatClient())

    provider = OllamaProvider()

    sync = provider.generate([LLMMessage(role="user", content="hi")], json_mode=True)
    assert sync.content == '{"clauses": []}'

    async_result = asyncio.run(
        provider.agenerate([LLMMessage(role="user", content="hi")])
    )
    assert async_result.content == '{"clauses": []}'


def test_ollama_without_sdk_raises_informative_error(monkeypatch):
    import sys

    monkeypatch.setitem(sys.modules, "ollama", None)
    with pytest.raises(ProviderError, match="contractkit\\[ollama\\]"):
        OllamaProvider()
