# contractkit

A simple Python library for contract intelligence using LLMs.

[![PyPI](https://img.shields.io/pypi/v/contractkit.svg)](https://pypi.org/project/contractkit/)
[![Python Versions](https://img.shields.io/pypi/pyversions/contractkit.svg)](https://pypi.org/project/contractkit/)
[![License: MIT](https://img.shields.io/pypi/l/contractkit.svg)](https://opensource.org/licenses/MIT)

## Features

- Extract text from PDF contracts
- Parse and clean contract text into clauses
- Extract key clauses using OpenAI
- Summarize contracts for business understanding

## Installation

Requires Python 3.8 or later.

```bash
pip install contractkit
```

## Usage

```python
from contractKit import read_pdf, split_into_clauses, extract_clauses, summarize_contract

# 1. Read text from a PDF
text = read_pdf("contract.pdf")

# 2. Split into clauses locally, no API needed
clauses = split_into_clauses(text)

# 3. Extract structured clauses with an LLM
clauses = extract_clauses(text, api_key="sk-...")

# 4. Summarize for business understanding
summary = summarize_contract(text, api_key="sk-...")
```

## API

| Function | Description |
| --- | --- |
| `read_pdf(pdf_path)` | Extract raw text from a PDF file |
| `split_into_clauses(text)` | Split text into clauses by blank lines or bullets |
| `extract_clauses(text, api_key)` | Extract structured clauses (type, text, summary) via OpenAI |
| `summarize_contract(text, api_key)` | Summarize a contract into business-friendly bullets |

## Security

Pass your API key explicitly or set it as the `OPENAI_API_KEY` environment
variable. Never commit API keys to source control.

## License

[MIT](LICENSE)
