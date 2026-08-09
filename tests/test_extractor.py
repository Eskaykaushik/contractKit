import asyncio
import json

import pytest

from conftest import FakeProvider
from contractKit import extract_clauses, extract_clauses_async
from contractKit.errors import MalformedModelOutputError
from contractKit.models import Clause

CLAUSES_JSON = json.dumps(
    {
        "clauses": [
            {
                "type": "Termination",
                "text": "Either party may terminate with 30 days notice.",
                "summary": "Allows termination with notice.",
            },
            {
                "type": "Confidentiality",
                "text": "The parties agree to keep terms private.",
                "summary": "Obliges secrecy.",
            },
        ]
    }
)


def test_returns_structured_clauses():
    provider = FakeProvider([CLAUSES_JSON])

    clauses = extract_clauses("Some contract text.", provider=provider)

    assert clauses == [
        Clause(
            type="Termination",
            text="Either party may terminate with 30 days notice.",
            summary="Allows termination with notice.",
        ),
        Clause(
            type="Confidentiality",
            text="The parties agree to keep terms private.",
            summary="Obliges secrecy.",
        ),
    ]
    assert isinstance(clauses[0], Clause)


def test_retries_once_on_malformed_json():
    provider = FakeProvider(["not json at all", '{"clauses": []}'])

    clauses = extract_clauses("text", provider=provider)

    assert clauses == []
    assert len(provider.calls) == 2


def test_raises_after_repeated_malformed_json():
    provider = FakeProvider(["nope", "still nope"])

    with pytest.raises(MalformedModelOutputError):
        extract_clauses("text", provider=provider)


def test_empty_text_raises_value_error():
    with pytest.raises(ValueError):
        extract_clauses("   ", provider=FakeProvider([CLAUSES_JSON]))


def test_truncates_long_text_to_budget():
    long_text = "x" * 10_000
    provider = FakeProvider([CLAUSES_JSON])

    extract_clauses(long_text, max_text_chars=100, provider=provider)

    prompt = provider.calls[0]["messages"][0].content
    assert "x" * 100 in prompt
    assert "x" * 101 not in prompt


def test_async_extract_clauses():
    provider = FakeProvider([CLAUSES_JSON])

    clauses = asyncio.run(extract_clauses_async("text", provider=provider))

    assert clauses == [
        Clause(
            type="Termination",
            text="Either party may terminate with 30 days notice.",
            summary="Allows termination with notice.",
        ),
        Clause(
            type="Confidentiality",
            text="The parties agree to keep terms private.",
            summary="Obliges secrecy.",
        ),
    ]
    assert provider.calls[0]["json_mode"] is True
