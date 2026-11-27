"""RG-08 data contracts: source evidence only, never eligibility decisions."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Evidence:
    chunk_id: str
    course_id: str
    section_id: str
    text: str
    source_file: str
    source_pages: list[int]
    source_line_ranges: list[list[int]]
    original_source_sha256: str
    active_pdf_sha256: str
    active_pdf_page: int | None
    score: float = 0.0

    def json(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Answer:
    status: str
    course_id: str
    answer: str
    evidence: list[Evidence]
    source_versions: list[str]
    method: str
    reason: str | None = None

    def json(self) -> dict[str, Any]:
        return asdict(self)
