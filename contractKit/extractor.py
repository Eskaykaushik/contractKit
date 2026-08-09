from __future__ import annotations

import json
from typing import List, Optional

from .constants import DEFAULT_MODEL, DEFAULT_TEMPERATURE, MAX_TEXT_CHARS
from .errors import MalformedModelOutputError
from .models import Clause

DEFAULT_MODEL = DEFAULT_MODEL
DEFAULT_TEMPERATURE = DEFAULT_TEMPERATURE
MAX_TEXT_CHARS = MAX_TEXT_CHARS


def parse_clauses(content: str) -> List[Clause]:
    """Parse a model JSON response into a list of :class:`Clause` objects."""
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise MalformedModelOutputError("Model returned invalid JSON.") from exc

    raw = data.get("clauses", data) if isinstance(data, dict) else data

    if isinstance(raw, dict):
        raw = raw.get("clauses", [raw])

    if not isinstance(raw, list):
        raise MalformedModelOutputError("Model output is not a list of clauses.")

    clauses = []
    for item in raw:
        if isinstance(item, dict):
            clauses.append(
                Clause(
                    type=str(item.get("type", "")).strip(),
                    text=str(item.get("text", "")).strip(),
                    summary=str(item.get("summary", "")).strip(),
                )
            )

    return clauses


def extract_clauses(
    contract_text: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_text_chars: int = MAX_TEXT_CHARS,
    provider=None,
) -> List[Clause]:
    """Extract structured clauses from contract text using an LLM.

    Returns a list of :class:`Clause` objects. Defaults to the OpenAI provider;
    pass a ``provider`` (from :func:`create_provider`) for Anthropic, Groq,
    Gemini, Ollama, or an OpenAI-compatible endpoint.
    """
    from .client import ContractClient

    client = ContractClient(
        provider=provider,
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_text_chars=max_text_chars,
    )
    return client.extract_clauses(contract_text)


async def extract_clauses_async(
    contract_text: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_text_chars: int = MAX_TEXT_CHARS,
    provider=None,
) -> List[Clause]:
    from .client import ContractClient

    client = ContractClient(
        provider=provider,
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_text_chars=max_text_chars,
    )
    return await client.extract_clauses_async(contract_text)
