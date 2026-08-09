from __future__ import annotations

from typing import Any, List, Optional

from .errors import (
    ContractKitError,
    ContextLengthError,
    InvalidApiKeyError,
    MalformedModelOutputError,
    PdfReadError,
)
from .extractor import (
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    MAX_TEXT_CHARS,
    _openai_client,
    extract_clauses,
)
from .models import Clause, Contract
from .parser import split_into_clauses
from .pdf_reader import extract_text_from_pdf
from .summarizer import summarize_contract

__version__ = "0.2.0"

__all__ = [
    "Clause",
    "Contract",
    "ContractClient",
    "ContractKitError",
    "ContextLengthError",
    "InvalidApiKeyError",
    "MalformedModelOutputError",
    "PdfReadError",
    "extract_clauses",
    "extract_text_from_pdf",
    "read_pdf",
    "split_into_clauses",
    "summarize_contract",
]


class ContractClient:
    """Reusable client with sensible defaults for the whole pipeline.

    Example:
        client = ContractClient()  # uses OPENAI_API_KEY
        contract = client.analyze("contract.pdf")
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_text_chars: int = MAX_TEXT_CHARS,
        _client: Optional[Any] = None,
    ):
        self.model = model
        self.temperature = temperature
        self.max_text_chars = max_text_chars
        self._client = _client or _openai_client(api_key)

    def extract_clauses(self, text: str) -> List[Clause]:
        return extract_clauses(
            text,
            model=self.model,
            temperature=self.temperature,
            max_text_chars=self.max_text_chars,
            _client=self._client,
        )

    def summarize_contract(self, text: str) -> List[str]:
        return summarize_contract(
            text,
            model=self.model,
            temperature=self.temperature,
            max_text_chars=self.max_text_chars,
            _client=self._client,
        )

    def analyze(self, text: str) -> Contract:
        """Run extraction and summarization, returning a single :class:`Contract`."""
        return Contract(
            text=text,
            clauses=self.extract_clauses(text),
            summary=self.summarize_contract(text),
        )


def read_pdf(pdf_path: str, use_ocr: bool = True) -> str:
    """Alias for :func:`extract_text_from_pdf`."""
    return extract_text_from_pdf(pdf_path, use_ocr=use_ocr)
