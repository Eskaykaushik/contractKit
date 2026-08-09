EXTRACT_PROMPT = """\
You are a legal assistant. Extract all key clauses from the following contract text.

For each clause, return an object with:
- type: a label such as Termination, Confidentiality, Payment
- text: the actual clause text
- summary: a short explanation

Respond with a single JSON object in this exact shape:
{"clauses": [{"type": "...", "text": "...", "summary": "..."}]}

Contract Text:
\"\"\"__CONTRACT_TEXT__\"\"\"
"""

SUMMARY_PROMPT = """\
You are a legal assistant. Summarize the following contract text in 5-7 concise
bullet points for a business user.

Respond with a single JSON object in this exact shape:
{"summary": ["bullet one", "bullet two", ...]}

Contract Text:
\"\"\"__CONTRACT_TEXT__\"\"\"
"""

RETRY_SUFFIX = "\n\nReturn ONLY valid JSON, no prose."
