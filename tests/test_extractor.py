import json

import pytest

from contractKit.errors import MalformedModelOutputError
from contractKit.extractor import extract_clauses
from contractKit.models import Clause
from conftest import FakeClient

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
    client = FakeClient([CLAUSES_JSON])

    clauses = extract_clauses("Some contract text.", _client=client)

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
    client = FakeClient(["not json at all", '{"clauses": []}'])

    clauses = extract_clauses("text", _client=client)

    assert clauses == []


def test_raises_after_repeated_malformed_json():
    client = FakeClient(["nope", "still nope"])

    with pytest.raises(MalformedModelOutputError):
        extract_clauses("text", _client=client)


def test_empty_text_raises_value_error():
    with pytest.raises(ValueError):
        extract_clauses("   ", _client=FakeClient([CLAUSES_JSON]))


def test_truncates_long_text_to_budget():
    long_text = "x" * 10_000
    client = FakeClient([CLAUSES_JSON])

    extract_clauses(long_text, max_text_chars=100, _client=client)

    prompt = client.last_kwargs["messages"][0]["content"]
    assert "x" * 100 in prompt
    assert "x" * 101 not in prompt
