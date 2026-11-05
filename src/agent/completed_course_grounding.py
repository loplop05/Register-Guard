"""Conservative completed-course grounding with reviewed course aliases."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from src.knowledge.course_matcher import match_course

_ROOT = Path(__file__).resolve().parents[2]
_DIGITS = str.maketrans(
    "".join(chr(cp) for cp in range(0x0660, 0x066A))
    + "".join(chr(cp) for cp in range(0x06F0, 0x06FA)),
    "0123456789" * 2,
)

_STATUS = re.compile(
    r"\b(?:passed|pass|completed|finished|failed|failing|enrolled|taking|registered)\b|"
    r"\u0646\u062c\u062d\u062a|\u0627\u062c\u062a\u0632\u062a|"
    r"\u062e\u0644\u0635\u062a|\u0623\u0646\u0647\u064a\u062a|"
    r"\u0627\u0646\u0647\u064a\u062a|\u0645\u062e\u0644\u0635|"
    r"\u0631\u0633\u0628\u062a|\u0645\u0633\u062c\u0644|"
    r"\u0628\u062f\u0631\u0633|\u0628\u0627\u062e\u0630",
    re.IGNORECASE,
)
_POSITIVE = re.compile(
    r"\b(?:passed|pass|completed|finished)\b|"
    r"\u0646\u062c\u062d\u062a|\u0627\u062c\u062a\u0632\u062a|"
    r"\u062e\u0644\u0635\u062a|\u0623\u0646\u0647\u064a\u062a|"
    r"\u0627\u0646\u0647\u064a\u062a|\u0645\u062e\u0644\u0635",
    re.IGNORECASE,
)
_NEGATIVE = re.compile(
    r"\b(?:failed|failing|enrolled|registered|taking)\b|"
    r"\u0631\u0633\u0628\u062a|\u0645\u0633\u062c\u0644|"
    r"\u0628\u062f\u0631\u0633|\u0628\u0627\u062e\u0630",
    re.IGNORECASE,
)
_NEGATION = re.compile(
    r"\b(?:not|never|no|didn't|haven't|hasn't|wasn't|weren't)\b|"
    r"(?<!\w)(?:\u0645\u0627|\u0645\u0634|\u0644\u0645|\u0644\u0627|\u0645\u0648)(?!\w)",
    re.IGNORECASE,
)
_ADMINISTRATIVE = re.compile(
    r"\b(?:application|paperwork|enrollment|registration|applying|sign\s*up)\b|"
    r"\u062a\u0633\u062c\u064a\u0644",
    re.IGNORECASE,
)
_BREAK = re.compile(
    r"[.!?;:\n\u061f]|"
    r"\b(?:but|however|although|except|actually)\b|"
    r"\u0644\u0643\u0646|\u0628\u0633",
    re.IGNORECASE,
)
_CORRECTION = re.compile(
    r"^\s*[?!.;,\u061f\u060c\s]*"
    r"(?:(?:no|actually|sorry|correction|but)\b|"
    r"\u0644\u0627|\u0645\u0634|\u0628\u0633)"
    r".{0,36}?"
    r"(?:\b(?:failed|did\s+not\s+pass|haven't\s+passed)\b|"
    r"\u0631\u0633\u0628\u062a|\u0645\u0627\s+\u0646\u062c\u062d\u062a)",
    re.IGNORECASE | re.DOTALL,
)


def _surface_pattern(surface: str) -> re.Pattern[str]:
    parts = surface.casefold().split()
    return re.compile(
        r"(?<!\w)" + r"\s+".join(map(re.escape, parts)) + r"(?!\w)"
    )


def _reviewed_forms() -> dict[str, tuple[str, ...]]:
    forms: dict[str, set[str]] = {}

    with (_ROOT / "data/plan/courses.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        for row in csv.DictReader(stream):
            if row["review_status"] == "verified":
                forms[row["course_id"]] = {
                    row["course_id"], row["name_ar"]
                }

    with (_ROOT / "data/plan/course_aliases.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        for row in csv.DictReader(stream):
            if (
                row["review_status"] == "verified"
                and row["course_id"] in forms
            ):
                forms[row["course_id"]].add(row["alias"])

    owners: dict[str, set[str]] = {}
    for cid, values in forms.items():
        for value in values:
            key = " ".join(value.casefold().split())
            owners.setdefault(key, set()).add(cid)

    return {
        cid: tuple(sorted(
            (
                value for value in values
                if len(owners[" ".join(value.casefold().split())]) == 1
            ),
            key=len,
            reverse=True,
        ))
        for cid, values in forms.items()
    }


def _mentions(course_id: str, message: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []

    for surface in _reviewed_forms().get(course_id, ()):
        for match in _surface_pattern(surface).finditer(message):
            start, end = match.span()
            if not any(start < b and a < end for a, b in spans):
                spans.append((start, end))

    return sorted(spans)


def _mention_status(message: str, start: int, end: int) -> str:
    preceding = message[max(0, start - 180):start]

    cuts = list(_BREAK.finditer(preceding))
    clause = preceding[cuts[-1].end():] if cuts else preceding

    statuses = list(_STATUS.finditer(clause))
    if not statuses:
        return "unknown"

    status = statuses[-1]
    word = status.group(0)

    before = clause[max(0, status.start() - 24):status.start()]
    tail = clause[status.end():]

    if _NEGATIVE.fullmatch(word):
        return "negative"

    if _NEGATION.search(before) or _ADMINISTRATIVE.search(tail):
        return "negative"

    if not _POSITIVE.fullmatch(word):
        return "unknown"

    if len(tail) > 65:
        return "unknown"

    if _CORRECTION.search(message[end:end + 100]):
        return "negative"

    return "positive"


def completed_references_grounded(
    references: list[str],
    student_message: str,
) -> bool:
    """Require uncontradicted explicit completion evidence per course.

    This is a conservative lexical safeguard, not unrestricted
    natural-language understanding or university verification.
    """
    if not references:
        return True
    if not isinstance(student_message, str):
        return False

    message = student_message.translate(_DIGITS).casefold()

    for reference in references:
        if not isinstance(reference, str) or not reference.strip():
            return False

        match = match_course(reference)
        if match["status"] != "matched" or not match["course_id"]:
            return False

        mentions = _mentions(match["course_id"], message)
        if not mentions:
            return False

        outcomes = [
            _mention_status(message, start, end)
            for start, end in mentions
        ]
        if not outcomes or any(outcome != "positive" for outcome in outcomes):
            return False

    return True
