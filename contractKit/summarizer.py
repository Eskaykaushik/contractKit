from __future__ import annotations

import json
from typing import List, Optional

from .constants import DEFAULT_MODEL, DEFAULT_TEMPERATURE, MAX_TEXT_CHARS
from .errors import MalformedModelOutputError

DEFAULT_MODEL = DEFAULT_MODEL
DEFAULT_TEMPERATURE = DEFAULT_TEMPERATURE
MAX_TEXT_CHARS = MAX_TEXT_CHARS


def parse_summary(content: str) -> List[str]:
    """Parse a model JSON response into a list of summary bullet points."""
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise MalformedModelOutputError("Model returned invalid JSON.") from exc

    if isinstance(data, dict):
        data = data.get("summary", data)

    if isinstance(data, str):
        return [
            line.strip("•- ").strip()
            for line in data.splitlines()
            if line.strip()
        ]

    if isinstance(data, list):
        return [str(item).strip() for item in data if str(item).strip()]

    raise MalformedModelOutputError("Model output is not a list of summary bullets.")


def summarize_contract(
    contract_text: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_text_chars: int = MAX_TEXT_CHARS,
    provider=None,
) -> List[str]:
    """Summarize contract text into business-friendly bullet points.

    Returns a list of strings. Defaults to the OpenAI provider; pass a
    ``provider`` for Anthropic, Groq, Gemini, or Ollama.
    """
    from .client import ContractClient

    client = ContractClient(
        provider=provider,
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_text_chars=max_text_chars,
    )
    return client.summarize_contract(contract_text)


async def summarize_contract_async(
    contract_text: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_text_chars: int = MAX_TEXT_CHARS,
    provider=None,
) -> List[str]:
    from .client import ContractClient

    client = ContractClient(
        provider=provider,
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_text_chars=max_text_chars,
    )
    return await client.summarize_contract_async(contract_text)
