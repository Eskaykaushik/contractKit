from __future__ import annotations

import asyncio
import time
from typing import List, Optional

from .cache import BaseCache, cache_key
from .chunking import chunk_text
from .constants import DEFAULT_TEMPERATURE, MAX_TEXT_CHARS
from .errors import (
    MalformedModelOutputError,
    ProviderConnectionError,
    ProviderRateLimitError,
)
from .extractor import parse_clauses
from .llm.base import LLMMessage
from .llm.registry import create_provider
from .models import Clause, Contract
from .prompts import EXTRACT_PROMPT, RETRY_SUFFIX, SUMMARY_PROMPT
from .summarizer import parse_summary


class ContractClient:
    """Provider-agnostic client with retries, caching, and long-doc support.

    Example:
        client = ContractClient(provider=create_provider("anthropic"))
        result = await client.analyze_async("contract.pdf text")
    """

    def __init__(
        self,
        provider=None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        max_text_chars: int = MAX_TEXT_CHARS,
        max_retries: int = 3,
        cache: Optional[BaseCache] = None,
        chunk: bool = False,
    ):
        if provider is None:
            provider = create_provider("openai", api_key=api_key)

        self.provider = provider
        self.model = model or provider.default_model
        self.temperature = DEFAULT_TEMPERATURE if temperature is None else temperature
        self.max_text_chars = max_text_chars
        self.max_retries = max_retries
        self.cache = cache
        self.chunk = chunk

    # ---------------------------------------------------------- sync API

    def extract_clauses(self, text: str) -> List[Clause]:
        if not text or not text.strip():
            raise ValueError("contract_text must not be empty.")

        prompt = EXTRACT_PROMPT.replace("__CONTRACT_TEXT__", text.strip()[: self.max_text_chars])

        content = self._generate(prompt, json_mode=True)
        try:
            return parse_clauses(content)
        except MalformedModelOutputError:
            content = self._generate(prompt + RETRY_SUFFIX, json_mode=True)
            return parse_clauses(content)

    def summarize_contract(self, text: str, chunk: Optional[bool] = None) -> List[str]:
        if not text or not text.strip():
            raise ValueError("contract_text must not be empty.")

        use_chunk = self.chunk if chunk is None else chunk

        if use_chunk and len(text) > self.max_text_chars:
            return self._summarize_long(text)

        prompt = SUMMARY_PROMPT.replace("__CONTRACT_TEXT__", text.strip()[: self.max_text_chars])

        content = self._generate(prompt, json_mode=True)
        try:
            return parse_summary(content)
        except MalformedModelOutputError:
            content = self._generate(prompt + RETRY_SUFFIX, json_mode=True)
            return parse_summary(content)

    def analyze(self, text: str) -> Contract:
        return Contract(
            text=text,
            clauses=self.extract_clauses(text),
            summary=self.summarize_contract(text),
        )

    # ---------------------------------------------------------- async API

    async def extract_clauses_async(self, text: str) -> List[Clause]:
        if not text or not text.strip():
            raise ValueError("contract_text must not be empty.")

        prompt = EXTRACT_PROMPT.replace("__CONTRACT_TEXT__", text.strip()[: self.max_text_chars])

        content = await self._generate_async(prompt, json_mode=True)
        try:
            return parse_clauses(content)
        except MalformedModelOutputError:
            content = await self._generate_async(prompt + RETRY_SUFFIX, json_mode=True)
            return parse_clauses(content)

    async def summarize_contract_async(self, text: str, chunk: Optional[bool] = None) -> List[str]:
        if not text or not text.strip():
            raise ValueError("contract_text must not be empty.")

        use_chunk = self.chunk if chunk is None else chunk

        if use_chunk and len(text) > self.max_text_chars:
            return await self._summarize_long_async(text)

        prompt = SUMMARY_PROMPT.replace("__CONTRACT_TEXT__", text.strip()[: self.max_text_chars])

        content = await self._generate_async(prompt, json_mode=True)
        try:
            return parse_summary(content)
        except MalformedModelOutputError:
            content = await self._generate_async(prompt + RETRY_SUFFIX, json_mode=True)
            return parse_summary(content)

    async def analyze_async(self, text: str) -> Contract:
        clauses, summary = await asyncio.gather(
            self.extract_clauses_async(text),
            self.summarize_contract_async(text),
        )
        return Contract(text=text, clauses=clauses, summary=summary)

    # ---------------------------------------------------------- internals

    def _summarize_long(self, text: str) -> List[str]:
        chunk_size = max(self.max_text_chars // 4, 1)
        chunks = chunk_text(text, max_chars=chunk_size)

        partials: List[str] = []
        for chunk in chunks:
            partials.extend(self.summarize_contract(chunk, chunk=False))

        combined = "\n".join(partials)

        if len(combined) > self.max_text_chars:
            return self.summarize_contract(combined[: self.max_text_chars], chunk=False)

        return self.summarize_contract(combined, chunk=False)

    async def _summarize_long_async(self, text: str) -> List[str]:
        chunk_size = max(self.max_text_chars // 4, 1)
        chunks = chunk_text(text, max_chars=chunk_size)

        partials = await asyncio.gather(
            *[self.summarize_contract_async(chunk, chunk=False) for chunk in chunks]
        )

        combined = "\n".join(item for group in partials for item in group)

        if len(combined) > self.max_text_chars:
            return await self.summarize_contract_async(combined[: self.max_text_chars], chunk=False)

        return await self.summarize_contract_async(combined, chunk=False)

    def _generate(self, prompt: str, json_mode: bool = False) -> str:
        key = None

        if self.cache is not None:
            key = cache_key(self.provider.name, self.model, self.temperature, prompt, json_mode)
            cached = self.cache.get(key)
            if cached is not None:
                return cached

        content = self._call(prompt, json_mode)

        if self.cache is not None:
            self.cache.set(key, content)

        return content

    async def _generate_async(self, prompt: str, json_mode: bool = False) -> str:
        key = None

        if self.cache is not None:
            key = cache_key(self.provider.name, self.model, self.temperature, prompt, json_mode)
            cached = self.cache.get(key)
            if cached is not None:
                return cached

        content = await self._call_async(prompt, json_mode)

        if self.cache is not None:
            self.cache.set(key, content)

        return content

    def _call(self, prompt: str, json_mode: bool) -> str:
        attempt = 0

        while True:
            try:
                response = self.provider.generate(
                    [LLMMessage(role="user", content=prompt)],
                    model=self.model,
                    temperature=self.temperature,
                    json_mode=json_mode,
                )
                return response.content
            except (ProviderRateLimitError, ProviderConnectionError) as exc:
                if attempt >= self.max_retries:
                    raise
                time.sleep(min(2 ** attempt * 0.5, 8))
                attempt += 1

    async def _call_async(self, prompt: str, json_mode: bool) -> str:
        attempt = 0

        while True:
            try:
                response = await self.provider.agenerate(
                    [LLMMessage(role="user", content=prompt)],
                    model=self.model,
                    temperature=self.temperature,
                    json_mode=json_mode,
                )
                return response.content
            except (ProviderRateLimitError, ProviderConnectionError) as exc:
                if attempt >= self.max_retries:
                    raise
                await asyncio.sleep(min(2 ** attempt * 0.5, 8))
                attempt += 1
