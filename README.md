# contractkit

A Python library for contract intelligence using LLMs — provider-agnostic, async-ready, and scalable.

[![PyPI](https://img.shields.io/pypi/v/contractkit.svg)](https://pypi.org/project/contractkit/)
[![Python Versions](https://img.shields.io/pypi/pyversions/contractkit.svg)](https://pypi.org/project/contractkit/)
[![License: MIT](https://img.shields.io/pypi/l/contractkit.svg)](https://opensource.org/licenses/MIT)

## Features

- **Multi-provider**: OpenAI, Anthropic Claude, Groq, Google Gemini, or local Ollama — plus any OpenAI-compatible endpoint via `base_url`
- **Async API**: `extract_clauses_async`, `summarize_contract_async`, `analyze_async`
- **Resilient**: automatic retries with exponential backoff on rate limits and connection errors
- **Fast**: optional response caching (`MemoryCache` / `DiskCache`) so repeat calls hit no model
- **Long documents**: automatic chunked summarization for contracts that exceed the context window
- **PDF + OCR**: extract text from scanned documents with an OCR fallback
- **Structured output**: typed `Clause` and `Contract` objects from JSON mode

## Installation

Requires Python 3.8 or later.

```bash
pip install contractkit                    # core (OpenAI + PDF)
pip install contractkit[anthropic]         # + Anthropic Claude
pip install contractkit[groq]              # + Groq
pip install contractkit[gemini]            # + Google Gemini
pip install contractkit[ollama]            # + local Ollama
pip install contractkit[llms]              # + all LLM providers
pip install contractkit[ocr]               # + OCR fallback for scanned PDFs
pip install contractkit[dev]               # + testing tools
```

## Quick Start

```python
import asyncio
from contractkit import ContractClient, read_pdf

client = ContractClient()  # uses OPENAI_API_KEY (default provider)

text = read_pdf("contract.pdf")
clauses = client.extract_clauses(text)
summary = client.summarize_contract(text)

# Whole pipeline in one call:
result = client.analyze(text)
result.clauses  # list[Clause] with .type, .text, .summary
result.summary  # list[str] bullet points
```

### Async

```python
async def main():
    contract = await client.analyze_async(read_pdf("contract.pdf"))
    print(contract.clauses)

asyncio.run(main())
```

### Choosing a provider

```python
from contractkit import ContractClient, create_provider

client = ContractClient(provider=create_provider("anthropic"))
client = ContractClient(provider=create_provider("groq", api_key="gsk-..."))
client = ContractClient(provider=create_provider("ollama"))          # local, no key

# Any OpenAI-compatible server (vLLM, LM Studio, OpenAI proxies):
client = ContractClient(provider=create_provider("openai", base_url="http://localhost:8000/v1", api_key="EMPTY"))
```

Provider defaults and env keys:

| Provider   | Default model              | Env key           |
| ---------- | -------------------------- | ----------------- |
| `openai`   | `gpt-4o-mini`              | `OPENAI_API_KEY`  |
| `anthropic`| `claude-3-5-haiku-latest`  | `ANTHROPIC_API_KEY` |
| `groq`     | `llama-3.3-70b-versatile`  | `GROQ_API_KEY`    |
| `gemini`   | `gemini-2.5-flash`         | `GEMINI_API_KEY`  |
| `ollama`   | `llama3.2`                 | —                 |

### Configuration

```python
client = ContractClient(
    provider=create_provider("openai"),
    model="gpt-4o-mini",        # override the provider default
    temperature=0.3,            # default
    max_text_chars=100_000,     # long texts are chunked past this budget
    max_retries=3,              # exponential backoff on rate limits
    cache=DiskCache("./cache"), # reuse cached responses across runs
    chunk=True,                 # chunk long texts automatically
)
```

The module-level functions still work directly:

```python
from contractkit import extract_clauses, summarize_contract

clauses = extract_clauses(text, provider=create_provider("openai", api_key="sk-..."))
```

## API

| Function | Description |
| --- | --- |
| `read_pdf(pdf_path, use_ocr=True)` | Extract raw text from a PDF file |
| `split_into_clauses(text)` | Split text into clauses by blank lines or bullets |
| `extract_clauses(text, provider=None, **kw)` | Extract structured clauses via any provider |
| `summarize_contract(text, provider=None, **kw)` | Summarize into business-friendly bullets |
| `create_provider(name, **kw)` | Build an `LLMProvider` (see table above) |
| `chunk_text(text, max_chars=6000, overlap=200)` | Split long text into overlapping chunks |
| `ContractClient` | Provider-agnostic client with retry/cache/chunk |

## Errors

All failures raise subclasses of `ContractKitError` (`InvalidApiKeyError`,
`ProviderError`, `ProviderRateLimitError`, `ProviderConnectionError`,
`ContextLengthError`, `MalformedModelOutputError`, `PdfReadError`), so you can
handle them predictably.

## Security

Set your key via the provider's environment variable or pass it explicitly.
Never commit API keys to source control.

## License

[MIT](LICENSE)
