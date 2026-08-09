from __future__ import annotations

import re
from typing import List


def split_into_clauses(text: str) -> List[str]:
    """Split text into clauses by blank lines, bullets, or numbered items.

    Runs on plain text only (no LLM calls).
    """
    if not text:
        return []

    normalized = text.replace("\r\n", "\n")

    parts = re.split(r"(?m)\n\s*\n|^\s*(?:[-*•]|\d+[.)])\s*", normalized)

    return [part.strip() for part in parts if part.strip()]
