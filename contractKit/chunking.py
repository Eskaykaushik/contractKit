from __future__ import annotations

import re
from typing import List


def chunk_text(text: str, max_chars: int = 6000, overlap: int = 200) -> List[str]:
    """Split long text into overlapping chunks.

    Chunks break at paragraph boundaries and carry a small tail overlap so the
    model keeps context continuity. Very long single paragraphs are hard-sliced.
    """
    if not text:
        return []

    text = text.strip()

    if len(text) <= max_chars:
        return [text]

    chunks: List[str] = []
    current = ""

    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        if len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_slice(paragraph, max_chars))
            continue

        if not current:
            current = paragraph
        elif len(current) + len(paragraph) + 2 <= max_chars:
            current += "\n\n" + paragraph
        else:
            chunks.append(current)
            current = (current[-overlap:] + "\n\n" + paragraph) if overlap else paragraph

    if current:
        chunks.append(current)

    return chunks


def _slice(text: str, max_chars: int) -> List[str]:
    return [text[i : i + max_chars] for i in range(0, len(text), max_chars)]
