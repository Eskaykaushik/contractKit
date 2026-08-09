from __future__ import annotations

import json
import os
from typing import Any, List, Optional

from openai import OpenAI

from .errors import (
    ContractKitError,
    ContextLengthError,
    InvalidApiKeyError,
    MalformedModelOutputError,
)
from .models import Clause

DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TEMPERATURE = 0.3
MAX_TEXT_CHARS = 100_000

EXTRACT_PROMPT = """\
You are a legal assistant. Extract all key clauses from the following contract text.

For each clause, return an object with:
- type: a label such as Termination, Confidentiality, Payment
- text: the actual clause text
- summary: a short explanation

Respond with a single JSON object in this exact shape:
{"clauses": [{"type": "...", "text": "...", "summary": "..."}]}

Contract Text:
\"\"\"__CONTRACT_TEXT__\"\"\"
"""


def _openai_client(api_key: Optional[str]) -> OpenAI:
    key = api_key or os.getenv("OPENAI_API_KEY")
    return OpenAI(api_key=key)


def _map_error(exc: Exception) -> ContractKitError:
    import openai

    if isinstance(exc, openai.AuthenticationError):
        return InvalidApiKeyError("Invalid or missing OpenAI API key.")
    if isinstance(exc, openai.RateLimitError):
        return ContractKitError("OpenAI API rate limit exceeded. Try again later.")
    if isinstance(exc, openai.APIConnectionError):
        return ContractKitError("Could not connect to the OpenAI API.")

    message = str(exc).lower()
    if "maximum context length" in message or "context_length" in message:
        return ContextLengthError("Contract text exceeds the model's context window.")

    return ContractKitError(f"OpenAI request failed: {exc}")


def _generate(
    client: Any,
    prompt: str,
    model: str,
    temperature: float,
) -> str:
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or ""
    except Exception as exc:
        raise _map_error(exc) from exc


def _parse_clauses(content: str) -> List[Clause]:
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
    model: str = DEFAULT_MODEL,
    temperature: float = DEFAULT_TEMPERATURE,
    max_text_chars: int = MAX_TEXT_CHARS,
    _client: Optional[Any] = None,
) -> List[Clause]:
    """Extract structured clauses from contract text using an LLM.

    Returns a list of :class:`Clause` objects. The API key is optional when
    the ``OPENAI_API_KEY`` environment variable is set.
    """
    if not contract_text or not contract_text.strip():
        raise ValueError("contract_text must not be empty.")

    text = contract_text.strip()[:max_text_chars]
    client = _client or _openai_client(api_key)
    prompt = EXTRACT_PROMPT.replace("__CONTRACT_TEXT__", text)

    content = _generate(client, prompt, model, temperature)

    try:
        return _parse_clauses(content)
    except MalformedModelOutputError:
        retry = _generate(
            client,
            prompt + "\n\nReturn ONLY valid JSON, no prose.",
            model,
            temperature,
        )
        return _parse_clauses(retry)
