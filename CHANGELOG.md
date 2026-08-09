# Changelog

All notable changes to this project are documented in this file.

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
