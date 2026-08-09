import json

import pytest

from contractKit.errors import MalformedModelOutputError
from contractKit.summarizer import summarize_contract
from conftest import FakeClient

BULLETS_JSON = json.dumps(
    {
        "summary": [
            "Both parties agree to a 30-day notice period.",
            "Confidential terms must not be disclosed.",
        ]
    }
)


def test_returns_bullet_points():
    client = FakeClient([BULLETS_JSON])

    summary = summarize_contract("Some contract text.", _client=client)

    assert summary == [
        "Both parties agree to a 30-day notice period.",
        "Confidential terms must not be disclosed.",
    ]


def test_handles_summary_as_string():
    client = FakeClient([json.dumps({"summary": "- point one\n- point two"})])

    summary = summarize_contract("text", _client=client)

    assert summary == ["point one", "point two"]


def test_raises_on_repeated_malformed_json():
    client = FakeClient(["nope", "still nope"])

    with pytest.raises(MalformedModelOutputError):
        summarize_contract("text", _client=client)


def test_empty_text_raises_value_error():
    with pytest.raises(ValueError):
        summarize_contract("", _client=FakeClient([BULLETS_JSON]))
