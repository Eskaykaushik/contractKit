from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Clause:
    """A single extracted contract clause."""

    type: str = ""
    text: str = ""
    summary: str = ""


@dataclass
class Contract:
    """The result of running a full analysis pipeline on a contract."""

    text: str = ""
    clauses: list[Clause] = field(default_factory=list)
    summary: list[str] = field(default_factory=list)
