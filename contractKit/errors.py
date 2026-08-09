class ContractKitError(Exception):
    """Base class for all contractkit errors."""


class InvalidApiKeyError(ContractKitError):
    """The OpenAI API key was missing or rejected."""


class ContextLengthError(ContractKitError):
    """The contract text exceeds the model's context window."""


class MalformedModelOutputError(ContractKitError):
    """The model returned output that could not be parsed."""


class PdfReadError(ContractKitError):
    """A PDF could not be read or OCR'd."""


class ProviderError(ContractKitError):
    """An LLM provider failed."""


class ProviderRateLimitError(ProviderError):
    """The provider returned a rate-limit (429) response."""


class ProviderConnectionError(ProviderError):
    """The provider could not be reached."""
