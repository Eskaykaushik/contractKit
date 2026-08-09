from __future__ import annotations

from .cache import BaseCache, DiskCache, MemoryCache, cache_key
from .chunking import chunk_text
from .client import ContractClient
from .constants import DEFAULT_MODEL, DEFAULT_TEMPERATURE, MAX_TEXT_CHARS
from .errors import (
    ContractKitError,
    ContextLengthError,
    InvalidApiKeyError,
    MalformedModelOutputError,
    PdfReadError,
    ProviderConnectionError,
    ProviderError,
    ProviderRateLimitError,
)
from .extractor import (
    extract_clauses,
    extract_clauses_async,
    parse_clauses,
)
from .llm import (
    LLMMessage,
    LLMProvider,
    LLMResponse,
    PROVIDERS,
    create_provider,
)
from .models import Clause, Contract
from .parser import split_into_clauses
from .pdf_reader import extract_text_from_pdf
from .summarizer import parse_summary, summarize_contract, summarize_contract_async

__version__ = "0.3.0"

__all__ = [
    "BaseCache",
    "Clause",
    "Contract",
    "ContractClient",
    "ContractKitError",
    "ContextLengthError",
    "DiskCache",
    "InvalidApiKeyError",
    "LLMMessage",
    "LLMProvider",
    "LLMResponse",
    "MalformedModelOutputError",
    "MemoryCache",
    "MAX_TEXT_CHARS",
    "PdfReadError",
    "ProviderConnectionError",
    "ProviderError",
    "ProviderRateLimitError",
    "PROVIDERS",
    "cache_key",
    "chunk_text",
    "create_provider",
    "extract_clauses",
    "extract_clauses_async",
    "extract_text_from_pdf",
    "parse_clauses",
    "parse_summary",
    "read_pdf",
    "split_into_clauses",
    "summarize_contract",
    "summarize_contract_async",
]


def read_pdf(pdf_path: str, use_ocr: bool = True) -> str:
    """Alias for :func:`extract_text_from_pdf`."""
    return extract_text_from_pdf(pdf_path, use_ocr=use_ocr)
