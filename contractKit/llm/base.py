from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List


@dataclass
class LLMMessage:
    """A single message in a provider chat."""

    role: str
    content: str


@dataclass
class LLMResponse:
    """The result of a provider call."""

    content: str
    model: str = ""
    usage: dict = field(default_factory=dict)


class LLMProvider(ABC):
    """Protocol implemented by every LLM backend.

    Implement ``generate`` and ``agenerate``. Subclasses set ``name`` and
    ``default_model`` and are registered in :data:`contractkit.PROVIDERS`.
    """

    name: str = "base"
    default_model: str = ""
    default_max_tokens: int = 2048

    @abstractmethod
    def generate(
        self,
        messages: List[LLMMessage],
        model: str = None,
        temperature: float = 0.3,
        json_mode: bool = False,
        max_tokens: int = None,
    ) -> LLMResponse:
        """Run a sync completion and return the response text."""

    @abstractmethod
    async def agenerate(
        self,
        messages: List[LLMMessage],
        model: str = None,
        temperature: float = 0.3,
        json_mode: bool = False,
        max_tokens: int = None,
    ) -> LLMResponse:
        """Run an async completion and return the response text."""
