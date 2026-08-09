from __future__ import annotations

from typing import Optional

from .providers import (
    AnthropicProvider,
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)

PROVIDERS = {
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "groq": GroqProvider,
    "gemini": GeminiProvider,
    "ollama": OllamaProvider,
}


def create_provider(
    name: str = "openai",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> OpenAIProvider:
    """Instantiate a provider by name (``openai``, ``anthropic``, ``groq``,
    ``gemini``, or ``ollama``).

    ``base_url`` is honored by OpenAI-compatible providers (``openai`` and
    ``groq``), which lets a single adapter target local or compatible endpoints.
    """
    key = (name or "openai").lower()

    if key not in PROVIDERS:
        raise ValueError(
            f"Unknown provider {name!r}. Choose from: {', '.join(sorted(PROVIDERS))}"
        )

    if key == "ollama":
        return PROVIDERS[key](base_url=base_url)  # type: ignore[call-arg]
    if key == "gemini":
        return PROVIDERS[key](api_key=api_key)  # type: ignore[call-arg]

    return PROVIDERS[key](api_key=api_key, base_url=base_url)  # type: ignore[call-arg]
