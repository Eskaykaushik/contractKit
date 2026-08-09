from __future__ import annotations

import os
from typing import List, Optional

from ..errors import (
    ContextLengthError,
    InvalidApiKeyError,
    ProviderConnectionError,
    ProviderError,
    ProviderRateLimitError,
)
from .base import LLMProvider, LLMMessage, LLMResponse


class OpenAIProvider(LLMProvider):
    """OpenAI, or any OpenAI-compatible endpoint via ``base_url``."""

    name = "openai"
    default_model = "gpt-4o-mini"

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url
        if not self.api_key:
            self.api_key = "EMPTY" if base_url else None
        if not self.api_key:
            raise InvalidApiKeyError(
                "OPENAI_API_KEY not set and no api_key provided."
            )
        self._sync = None
        self._async = None

    def _sync_client(self):
        if self._sync is None:
            from openai import OpenAI

            self._sync = (
                OpenAI(api_key=self.api_key)
                if not self.base_url
                else OpenAI(api_key=self.api_key, base_url=self.base_url)
            )
        return self._sync

    def _async_client(self):
        if self._async is None:
            from openai import AsyncOpenAI

            self._async = (
                AsyncOpenAI(api_key=self.api_key)
                if not self.base_url
                else AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            )
        return self._async

    @staticmethod
    def _map_error(exc: Exception) -> ContractKitError:
        import openai

        if isinstance(exc, openai.AuthenticationError):
            return InvalidApiKeyError("Invalid OpenAI API key.")
        if isinstance(exc, openai.RateLimitError):
            return ProviderRateLimitError("OpenAI API rate limit exceeded.")
        if isinstance(exc, openai.APIConnectionError):
            return ProviderConnectionError("Could not connect to OpenAI.")
        if "maximum context length" in str(exc).lower():
            return ContextLengthError("Contract text exceeds the model's context window.")
        return ProviderError(f"OpenAI request failed: {exc}")

    def generate(
        self,
        messages,
        model=None,
        temperature=0.3,
        json_mode=False,
        max_tokens=None,
    ):
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        try:
            response = self._sync_client().chat.completions.create(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                **kwargs,
            )
            return LLMResponse(
                content=response.choices[0].message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def agenerate(
        self,
        messages,
        model=None,
        temperature=0.3,
        json_mode=False,
        max_tokens=None,
    ):
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        try:
            response = await self._async_client().chat.completions.create(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                **kwargs,
            )
            return LLMResponse(
                content=response.choices[0].message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc


class GroqProvider(LLMProvider):
    """Groq's fast inference endpoints (OpenAI-compatible SDK)."""

    name = "groq"
    default_model = "llama-3.3-70b-versatile"

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.base_url = base_url
        if not self.api_key:
            raise InvalidApiKeyError("GROQ_API_KEY not set and no api_key provided.")
        self._sync = None
        self._async = None

    def _sync_client(self):
        if self._sync is None:
            from groq import Groq

            self._sync = (
                Groq(api_key=self.api_key)
                if not self.base_url
                else Groq(api_key=self.api_key, base_url=self.base_url)
            )
        return self._sync

    def _async_client(self):
        if self._async is None:
            from groq import AsyncGroq

            self._async = (
                AsyncGroq(api_key=self.api_key)
                if not self.base_url
                else AsyncGroq(api_key=self.api_key, base_url=self.base_url)
            )
        return self._async

    @staticmethod
    def _map_error(exc: Exception) -> ContractKitError:
        import groq

        if isinstance(exc, groq.AuthenticationError):
            return InvalidApiKeyError("Invalid Groq API key.")
        if isinstance(exc, groq.RateLimitError):
            return ProviderRateLimitError("Groq API rate limit exceeded.")
        if isinstance(exc, groq.APIConnectionError):
            return ProviderConnectionError("Could not connect to Groq.")
        return ProviderError(f"Groq request failed: {exc}")

    def generate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        try:
            response = self._sync_client().chat.completions.create(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                **kwargs,
            )
            return LLMResponse(
                content=response.choices[0].message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def agenerate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        try:
            response = await self._async_client().chat.completions.create(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                **kwargs,
            )
            return LLMResponse(
                content=response.choices[0].message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc


class AnthropicProvider(LLMProvider):
    """Anthropic Claude via the official SDK."""

    name = "anthropic"
    default_model = "claude-3-5-haiku-latest"

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.base_url = base_url
        if not self.api_key:
            raise InvalidApiKeyError(
                "ANTHROPIC_API_KEY not set and no api_key provided."
            )
        self._sync = None
        self._async = None

    def _sync_client(self):
        if self._sync is None:
            from anthropic import Anthropic

            self._sync = (
                Anthropic(api_key=self.api_key)
                if not self.base_url
                else Anthropic(api_key=self.api_key, base_url=self.base_url)
            )
        return self._sync

    def _async_client(self):
        if self._async is None:
            from anthropic import AsyncAnthropic

            self._async = (
                AsyncAnthropic(api_key=self.api_key)
                if not self.base_url
                else AsyncAnthropic(api_key=self.api_key, base_url=self.base_url)
            )
        return self._async

    @staticmethod
    def _map_error(exc: Exception) -> ContractKitError:
        import anthropic

        if isinstance(exc, anthropic.AuthenticationError):
            return InvalidApiKeyError("Invalid Anthropic API key.")
        if isinstance(exc, anthropic.RateLimitError):
            return ProviderRateLimitError("Anthropic API rate limit exceeded.")
        if isinstance(exc, anthropic.APIConnectionError):
            return ProviderConnectionError("Could not connect to Anthropic.")
        if "prompt is too long" in str(exc).lower():
            return ContextLengthError("Contract text exceeds the model's context window.")
        return ProviderError(f"Anthropic request failed: {exc}")

    def generate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        system = "\n\n".join(m.content for m in messages if m.role == "system") or None
        user = [{"role": "user", "content": m.content} for m in messages if m.role != "system"]
        try:
            response = self._sync_client().messages.create(
                model=model or self.default_model,
                max_tokens=max_tokens or self.default_max_tokens,
                system=system,
                messages=user,
                temperature=temperature,
            )
            text = "".join(
                block.text
                for block in response.content
                if getattr(block, "type", "") == "text"
            )
            return LLMResponse(content=text, model=model or self.default_model)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def agenerate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        system = "\n\n".join(m.content for m in messages if m.role == "system") or None
        user = [{"role": "user", "content": m.content} for m in messages if m.role != "system"]
        try:
            response = await self._async_client().messages.create(
                model=model or self.default_model,
                max_tokens=max_tokens or self.default_max_tokens,
                system=system,
                messages=user,
                temperature=temperature,
            )
            text = "".join(
                block.text
                for block in response.content
                if getattr(block, "type", "") == "text"
            )
            return LLMResponse(content=text, model=model or self.default_model)
        except Exception as exc:
            raise self._map_error(exc) from exc


class GeminiProvider(LLMProvider):
    """Google Gemini via google-generativeai."""

    name = "gemini"
    default_model = "gemini-2.5-flash"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise InvalidApiKeyError("GEMINI_API_KEY not set and no api_key provided.")
        self._genai = None

    def _module(self):
        if self._genai is None:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            self._genai = genai
        return self._genai

    @staticmethod
    def _map_error(exc: Exception) -> ContractKitError:
        try:
            from google.api_core import exceptions as gcp

            if isinstance(exc, gcp.ResourceExhausted):
                return ProviderRateLimitError("Gemini API rate limit exceeded.")
            if isinstance(exc, gcp.PermissionDenied):
                return InvalidApiKeyError("Invalid Gemini API key.")
            if isinstance(exc, gcp.GoogleAPIError):
                return ProviderError(f"Gemini request failed: {exc}")
        except ImportError:
            pass
        return ProviderError(f"Gemini request failed: {exc}")

    def _config(self, genai, temperature, json_mode, max_tokens):
        kwargs = {"temperature": temperature}
        if json_mode:
            kwargs["response_mime_type"] = "application/json"
        if max_tokens:
            kwargs["max_output_tokens"] = max_tokens
        return genai.types.GenerationConfig(**kwargs)

    def generate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        genai = self._module()
        model_obj = genai.GenerativeModel(model or self.default_model)
        config = self._config(genai, temperature, json_mode, max_tokens)
        content = "\n\n".join(m.content for m in messages)
        try:
            response = model_obj.generate_content(content, generation_config=config)
            return LLMResponse(content=response.text or "", model=model or self.default_model)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def agenerate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        genai = self._module()
        model_obj = genai.GenerativeModel(model or self.default_model)
        config = self._config(genai, temperature, json_mode, max_tokens)
        content = "\n\n".join(m.content for m in messages)
        try:
            response = await model_obj.generate_content_async(
                content, generation_config=config
            )
            return LLMResponse(content=response.text or "", model=model or self.default_model)
        except Exception as exc:
            raise self._map_error(exc) from exc


class OllamaProvider(LLMProvider):
    """Local Ollama models (offline, no API key)."""

    name = "ollama"
    default_model = "llama3.2"

    def __init__(self, base_url: Optional[str] = None, host: Optional[str] = None):
        try:
            import ollama
        except ImportError as exc:
            raise ProviderError(
                "Ollama support requires `pip install contractkit[ollama]`."
            ) from exc
        self._ollama = ollama
        self.host = base_url or host or os.getenv("OLLAMA_HOST")
        self._sync = None
        self._async = None

    def _sync_client(self):
        if self._sync is None:
            self._sync = (
                self._ollama.Client(host=self.host)
                if self.host
                else self._ollama.Client()
            )
        return self._sync

    def _async_client(self):
        if self._async is None:
            self._async = (
                self._ollama.AsyncClient(host=self.host)
                if self.host
                else self._ollama.AsyncClient()
            )
        return self._async

    def _map_error(self, exc: Exception) -> ContractKitError:
        if isinstance(exc, self._ollama.ResponseError) and exc.status_code in (429, 503):
            return ProviderRateLimitError("Ollama is rate limiting requests.")
        return ProviderError(f"Ollama request failed: {exc}")

    def _options(self, temperature, max_tokens):
        options = {"temperature": temperature}
        if max_tokens:
            options["num_predict"] = max_tokens
        return options

    def generate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        try:
            response = self._sync_client().chat(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                format="json" if json_mode else None,
                options=self._options(temperature, max_tokens),
            )
            return LLMResponse(
                content=response.message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def agenerate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        try:
            response = await self._async_client().chat(
                model=model or self.default_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                format="json" if json_mode else None,
                options=self._options(temperature, max_tokens),
            )
            return LLMResponse(
                content=response.message.content or "",
                model=model or self.default_model,
            )
        except Exception as exc:
            raise self._map_error(exc) from exc
