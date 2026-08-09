# Changelog

All notable changes to this project are documented in this file.

## [0.3.0] - 2026-08-09

### Added

- **Multi-provider support** via a common `LLMProvider` protocol:
  OpenAI, Anthropic Claude, Groq, Google Gemini, and local Ollama.
  OpenAI-compatible endpoints supported through `base_url`.
- `create_provider()` registry and per-provider extras
  (`contractkit[anthropic]`, `[groq]`, `[gemini]`, `[ollama]`, `[llms]`).
- **Async API**: `extract_clauses_async`, `summarize_contract_async`,
  `analyze_async`, and async provider methods (`agenerate`).
- **Retry with exponential backoff** on rate limits and connection errors
  (configurable via `max_retries`).
- **Response caching**: `MemoryCache` and `DiskCache` behind a `BaseCache`
  interface, wired into `ContractClient`.
- **Long-document support**: `chunk_text()` and automatic chunked
  summarization for contracts that exceed the token budget.
- Error hierarchy extensions: `ProviderError`, `ProviderRateLimitError`,
  `ProviderConnectionError`.

### Changed

- `ContractClient` now takes a `provider=` instead of `api_key=`/`model=`
  (OpenAI is the default provider, so existing code keeps working).
- Module-level functions accept `provider=` instead of `api_key=`
  (**breaking** if you passed `api_key` directly; pass `create_provider("openai", api_key=...)` instead).
- `openai` remains a core dependency; other SDKs are optional extras.

## [0.2.0] - 2026-08-09

### Added

- Structured `Clause` and `Contract` models.
- `ContractClient` for reusable configuration (model, temperature, token budget).
- JSON-mode LLM responses with validation and a single retry on malformed output.
- OCR fallback for scanned PDFs via the `contractkit[ocr]` extra.
- Lowercase `contractkit` import alias (the README examples now work).
- Error hierarchy: `ContractKitError`, `InvalidApiKeyError`,
  `ContextLengthError`, `MalformedModelOutputError`, `PdfReadError`.
- Unit test suite and a GitHub Actions CI workflow.
- `CHANGELOG.md`.

### Changed

- `PyPDF2` → `pypdf` (the maintained fork).
- Default model `gpt-3.5-turbo` → `gpt-4o-mini` (cheaper, faster, JSON mode).
- `extract_clauses` now returns `list[Clause]` instead of a raw JSON string
  (**breaking**).
- `summarize_contract` now returns `list[str]` bullets instead of a raw string
  (**breaking**).
- The API key is now optional on every function and falls back to the
  `OPENAI_API_KEY` environment variable.
