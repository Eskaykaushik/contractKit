import asyncio
import json

import pytest

from conftest import FakeProvider
from contractKit import summarize_contract, summarize_contract_async
from contractKit.errors import MalformedModelOutputError

BULLETS_JSON = json.dumps(
    {
        "summary": [
            "Both parties agree to a 30-day notice period.",
            "Confidential terms must not be disclosed.",
        ]
    }
)


def test_returns_bullet_points():
    provider = FakeProvider([BULLETS_JSON])

    summary = summarize_contract("Some contract text.", provider=provider)

    assert summary == [
        "Both parties agree to a 30-day notice period.",
        "Confidential terms must not be disclosed.",
    ]


def test_handles_summary_as_string():
    provider = FakeProvider([json.dumps({"summary": "- point one\n- point two"})])

    summary = summarize_contract("text", provider=provider)

    assert summary == ["point one", "point two"]


def test_raises_on_repeated_malformed_json():
    provider = FakeProvider(["nope", "still nope"])

    with pytest.raises(MalformedModelOutputError):
        summarize_contract("text", provider=provider)


def test_empty_text_raises_value_error():
    with pytest.raises(ValueError):
        summarize_contract("", provider=FakeProvider([BULLETS_JSON]))


def test_async_summarize_contract():
    provider = FakeProvider([BULLETS_JSON])

    summary = asyncio.run(summarize_contract_async("text", provider=provider))

    assert summary == [
        "Both parties agree to a 30-day notice period.",
        "Confidential terms must not be disclosed.",
    ]
