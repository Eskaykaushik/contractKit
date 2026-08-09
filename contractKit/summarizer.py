from __future__ import annotations

import json
from typing import Any, List, Optional

from .errors import MalformedModelOutputError
from .extractor import (
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    MAX_TEXT_CHARS,
    _generate,
    _openai_client,
)

SUMMARY_PROMPT = """\
You are a legal assistant. Summarize the following contract text in 5-7 concise
bullet points for a business user.

Respond with a single JSON object in this exact shape:
{"summary": ["bullet one", "bullet two", ...]}

Contract Text:
\"\"\"__CONTRACT_TEXT__\"\"\"
"""


def _parse_summary(content: str) -> List[str]:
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
    model: str = DEFAULT_MODEL,
    temperature: float = DEFAULT_TEMPERATURE,
    max_text_chars: int = MAX_TEXT_CHARS,
    _client: Optional[Any] = None,
) -> List[str]:
    """Summarize contract text into business-friendly bullet points.

    Returns a list of strings. The API key is optional when the
    ``OPENAI_API_KEY`` environment variable is set.
    """
    if not contract_text or not contract_text.strip():
        raise ValueError("contract_text must not be empty.")

    text = contract_text.strip()[:max_text_chars]
    client = _client or _openai_client(api_key)
    prompt = SUMMARY_PROMPT.replace("__CONTRACT_TEXT__", text)

    content = _generate(client, prompt, model, temperature)

    try:
        return _parse_summary(content)
    except MalformedModelOutputError:
        retry = _generate(
            client,
            prompt + "\n\nReturn ONLY valid JSON, no prose.",
            model,
            temperature,
        )
        return _parse_summary(retry)
