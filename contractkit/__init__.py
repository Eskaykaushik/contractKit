"""Lowercase alias so both ``import contractkit`` and ``import contractKit`` work."""

from contractKit import *  # noqa: F401,F403
from contractKit import (  # noqa: F401
    Clause,
    Contract,
    ContractClient,
    ContractKitError,
    ContextLengthError,
    InvalidApiKeyError,
    MalformedModelOutputError,
    PdfReadError,
    __version__,
    extract_clauses,
    extract_text_from_pdf,
    read_pdf,
    split_into_clauses,
    summarize_contract,
)
