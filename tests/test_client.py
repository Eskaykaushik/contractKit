import asyncio
import json

import pytest

from conftest import FakeProvider
from contractKit import (
    ContractClient,
    MemoryCache,
    create_provider,
)
from contractKit.errors import MalformedModelOutputError, ProviderRateLimitError

CLAUSES_JSON = json.dumps({"clauses": [{"type": "Payment", "text": "Net 30.", "summary": "Pay in 30 days."}]})
SUMMARY_JSON = json.dumps({"summary": ["A 30-day payment term."]})


def test_analyze_builds_contract():
    provider = FakeProvider([CLAUSES_JSON, SUMMARY_JSON])
    client = ContractClient(provider=provider)

    contract = client.analyze("Some text.")

    assert contract.text == "Some text."
    assert contract.clauses[0].type == "Payment"
    assert contract.summary == ["A 30-day payment term."]


def test_sync_retries_on_rate_limit_then_succeeds():
    provider = FakeProvider(
        contents=[CLAUSES_JSON],
        errors=[ProviderRateLimitError("rate limited")],
    )
    client = ContractClient(provider=provider, max_retries=2)

    clauses = client.extract_clauses("text")

    assert clauses[0].type == "Payment"
    assert len(provider.calls) == 2


def test_sync_raises_after_retries_exhausted():
    provider = FakeProvider(
        contents=[],
        errors=[ProviderRateLimitError("nope"), ProviderRateLimitError("nope")],
    )
    client = ContractClient(provider=provider, max_retries=1)

    with pytest.raises(ProviderRateLimitError):
        client.extract_clauses("text")
    assert len(provider.calls) == 2


def test_async_analyze():
    provider = FakeProvider([CLAUSES_JSON, SUMMARY_JSON])
    client = ContractClient(provider=provider)

    contract = asyncio.run(client.analyze_async("text"))

    assert contract.clauses[0].type == "Payment"
    assert contract.summary == ["A 30-day payment term."]


def test_async_retries_on_rate_limit():
    provider = FakeProvider(
        contents=[SUMMARY_JSON],
        errors=[ProviderRateLimitError("rate limited")],
    )
    client = ContractClient(provider=provider, max_retries=2)

    summary = asyncio.run(client.summarize_contract_async("text"))

    assert summary == ["A 30-day payment term."]
    assert len(provider.calls) == 2


def test_cache_prevents_duplicate_calls():
    provider = FakeProvider([CLAUSES_JSON])
    cache = MemoryCache()
    client = ContractClient(provider=provider, cache=cache)

    first = client.extract_clauses("text")
    second = client.extract_clauses("text")

    assert first == second
    assert len(provider.calls) == 1


def test_retry_suffix_added_on_malformed_json():
    provider = FakeProvider(["bad json", CLAUSES_JSON])
    client = ContractClient(provider=provider)

    clauses = client.extract_clauses("text")

    assert clauses[0].type == "Payment"
    assert "ONLY valid JSON" in provider.calls[1]["messages"][0].content


def test_chunked_summarization_combines_partials():
    # max_text_chars=13 -> chunk_size=3; paragraphs of 2 chars each pack 1-per-chunk
    # giving exactly 4 partial calls + 1 combine call.
    big = "AA\n\nBB\n\nCC\n\nDD"
    provider = FakeProvider(
        [
            json.dumps({"summary": ["c1"]}),
            json.dumps({"summary": ["c2"]}),
            json.dumps({"summary": ["c3"]}),
            json.dumps({"summary": ["c4"]}),
            json.dumps({"summary": ["final"]}),
        ]
    )
    client = ContractClient(provider=provider, max_text_chars=13)

    summary = client.summarize_contract(big, chunk=True)

    assert summary == ["final"]
    assert len(provider.calls) == 5


def test_create_provider_unknown_raises():
    with pytest.raises(ValueError, match="Unknown provider"):
        create_provider("unknown")


def test_create_provider_ollama_needs_no_key():
    provider = create_provider("ollama")
    assert provider.name == "ollama"
