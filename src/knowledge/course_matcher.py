"""RG-07: deterministic course ID/name/alias matching for RegisterGuard.

This module identifies courses; it NEVER evaluates registration eligibility.

Public API:
    match_course(reference, *, catalog_path=None, aliases_path=None)

An optional alias CSV has columns:
    alias,course_id,language,review_status,source_ref
Only reviewed ("verified") aliases may produce matches. English names should be
added as reviewed aliases; they are not invented or translated automatically.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path
from typing import Literal, TypedDict


_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_CATALOG = _ROOT / "data" / "plan" / "courses.csv"
_DEFAULT_ALIASES = _ROOT / "data" / "plan" / "course_aliases.csv"
_DIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789",
)
_ARABIC_MARKS = re.compile(r"[\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_ID_PATTERN = re.compile(r"[0-9]{7}")
_CATALOG_COLUMNS = {"course_id", "name_ar", "review_status", "source_ref"}
_ALIAS_COLUMNS = {"alias", "course_id", "language", "review_status", "source_ref"}
_REVIEW_STATUSES = {"verified", "needs_review"}


class MatchCandidate(TypedDict):
    course_id: str
    course_name: str
    match_type: Literal["course_id", "exact_name", "alias"]
    source_ref: str


class MatchResult(TypedDict):
    status: Literal["matched", "ambiguous", "not_found"]
    course_id: str | None
    course_name: str | None
    match_type: str | None
    source_ref: str | None
    candidates: list[MatchCandidate]


def _normalize_id(value: str) -> str:
    return unicodedata.normalize("NFKC", value).strip().translate(_DIGITS)


def _normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).translate(_DIGITS).casefold()
    value = _ARABIC_MARKS.sub("", value)
    value = re.sub(r"[أإآٱ]", "ا", value).replace("ى", "ي")
    value = re.sub(r"[^\w]+|_", " ", value, flags=re.UNICODE)
    return " ".join(value.split())


def find_course_mentions(text: str, courses: dict) -> tuple[list[str], list[str], list[str]]:
    """Resolve whole reviewed names/aliases and explicit IDs in a question.

    Longer reviewed names take precedence over overlapping short aliases.
    Return separate known IDs, unknown IDs and ambiguous names.
    """
    def mention_key(value: str) -> str:
        # Fold the definite article only for whole Arabic tokens. Keep all
        # owners of a folded name so collisions remain ambiguous.
        normalized = _normalize_name(value)
        normalized = re.sub(r"(?<=[\u0621-\u064a])(?=[a-z])", " ", normalized)
        return re.sub(r"(?<!\w)ال(?=[\u0621-\u064a]{3,}(?!\w))", "", normalized)

    # A joined Arabic conjunction can introduce an English alias or course ID.
    text = re.sub(r"(?<!\w)و(?=[A-Za-z0-9٠-٩۰-۹])", "و ", text)
    normalized = mention_key(text)
    explicit = re.findall(r"(?<!\w)[0-9]{7}(?!\w)", normalized)
    forms: dict[str, set[str]] = {}
    for course_id, course in courses.items():
        for field in ("name_ar", "name_en"):
            if course.get(field):
                forms.setdefault(mention_key(course[field]), set()).add(course_id)
    for alias in _load_aliases(_DEFAULT_ALIASES, courses, explicitly_provided=False):
        forms.setdefault(mention_key(alias["alias"]), set()).add(alias["course_id"])

    matches = []
    for form, ids in forms.items():
        if not form or _ID_PATTERN.fullmatch(form):
            continue
        matches.extend((m.start(), m.end(), form, ids) for m in re.finditer(
            rf"(?<!\w){re.escape(form)}(?!\w)", normalized
        ))
        if re.match(r"[\u0621-\u064a]", form) and not form.startswith("ل"):
            # Attached conjunctions and prepositions can precede a reviewed
            # Arabic name, including the article in "بالتعلم العميق".
            matches.extend((m.end() - len(form), m.end(), form, ids) for m in re.finditer(
                rf"(?<!\w)(?:و(?:ال)?|و?[بك](?:ال)?|و?لل?){re.escape(form)}(?!\w)", normalized
            ))
    chosen = []
    for match in sorted(matches, key=lambda m: (m[0] - m[1], m[0])):
        if not any(match[0] < end and start < match[1] for start, end, *_ in chosen):
            chosen.append(match)

    known = [course_id for course_id in explicit if course_id in courses]
    ambiguous = []
    for _, _, form, ids in sorted(chosen):
        if len(ids) == 1:
            known.extend(ids)
        elif not set(explicit).intersection(ids):
            ambiguous.append(form)
    return list(dict.fromkeys(known)), list(dict.fromkeys(
        course_id for course_id in explicit if course_id not in courses
    )), list(dict.fromkeys(ambiguous))


def _read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        if not columns or len(columns) != len(set(columns)) or not required.issubset(columns):
            raise ValueError(f"Missing or duplicate CSV columns in {path}; required: {sorted(required)}")
        rows = list(reader)
        for number, row in enumerate(rows, start=2):
            if None in row or any(row.get(column) is None for column in required):
                raise ValueError(f"Malformed CSV row in {path} at line {number}")
    return rows


def _required_text(row: dict[str, str], field: str, context: str) -> str:
    value = (row.get(field) or "").strip()
    if not value:
        raise ValueError(f"Missing {field} for {context}")
    return value


def _load_catalog(path: Path) -> dict[str, dict[str, str]]:
    courses: dict[str, dict[str, str]] = {}
    for row in _read_csv(path, _CATALOG_COLUMNS):
        course_id = _required_text(row, "course_id", "catalog record")
        if not _ID_PATTERN.fullmatch(course_id):
            raise ValueError(f"Invalid catalog course ID: {course_id!r}")
        if course_id in courses:
            raise ValueError(f"Duplicate catalog course ID: {course_id}")
        name_ar = _required_text(row, "name_ar", f"catalog course ID: {course_id}")
        if not _normalize_name(name_ar):
            raise ValueError(f"Invalid name_ar for catalog course ID: {course_id}")
        review = _required_text(row, "review_status", f"catalog course ID: {course_id}")
        if review not in _REVIEW_STATUSES:
            raise ValueError(f"Invalid review_status for catalog course ID: {course_id}")
        source = _required_text(row, "source_ref", f"catalog course ID: {course_id}")
        courses[course_id] = {
            "name_ar": name_ar,
            "review_status": review,
            "source_ref": source,
        }
    return courses


def _load_aliases(
    path: Path, courses: dict[str, dict[str, str]], *, explicitly_provided: bool
) -> list[dict[str, str]]:
    if not path.is_file():
        if explicitly_provided:
            raise FileNotFoundError(f"Alias file not found: {path}")
        return []  # Default aliases file is optional until reviewed aliases exist.

    verified: list[dict[str, str]] = []
    for row in _read_csv(path, _ALIAS_COLUMNS):
        review = _required_text(row, "review_status", "alias record")
        if review not in _REVIEW_STATUSES:
            raise ValueError(f"Invalid alias review_status: {review!r}")
        if review != "verified":
            continue  # Unreviewed aliases are never matched.

        alias = _required_text(row, "alias", "verified alias")
        course_id = _required_text(row, "course_id", f"verified alias: {alias!r}")
        _required_text(row, "language", f"verified alias: {alias!r}")
        source = _required_text(row, "source_ref", f"verified alias: {alias!r}")
        if course_id not in courses:
            raise ValueError(f"Alias references unknown course ID: {course_id}")
        if not _normalize_name(alias):
            raise ValueError(f"Invalid verified alias: {alias!r}")
        # A reviewed alias cannot redefine a canonical 7-digit course ID.
        normalized_id = _normalize_id(alias)
        if _ID_PATTERN.fullmatch(normalized_id) and normalized_id != course_id:
            raise ValueError(f"Alias conflicts with canonical course ID: {alias!r}")
        if courses[course_id]["review_status"] != "verified":
            continue
        verified.append({"alias": alias, "course_id": course_id, "source_ref": source})
    return verified


def _result(
    status: Literal["matched", "ambiguous", "not_found"],
    candidate: MatchCandidate | None = None,
    candidates: list[MatchCandidate] | None = None,
) -> MatchResult:
    return {
        "status": status,
        "course_id": candidate["course_id"] if candidate else None,
        "course_name": candidate["course_name"] if candidate else None,
        "match_type": candidate["match_type"] if candidate else None,
        "source_ref": candidate["source_ref"] if candidate else None,
        "candidates": candidates if candidates is not None else [],
    }


def match_course(
    reference: str,
    *,
    catalog_path: str | Path | None = None,
    aliases_path: str | Path | None = None,
) -> MatchResult:
    """Match a complete course reference to its reviewed canonical course ID.

    Returns ``matched``, ``ambiguous``, or ``not_found``. Raises TypeError
    for a non-string reference and raises ValueError (or FileNotFoundError)
    for invalid/missing data files. Never guesses, and never checks eligibility.
    """
    if not isinstance(reference, str):
        raise TypeError("Course reference must be a string")
    if not reference.strip():
        return _result("not_found")

    catalog_file = Path(catalog_path) if catalog_path is not None else _DEFAULT_CATALOG
    courses = _load_catalog(catalog_file)
    # A custom catalog (e.g. a unit-test fixture) must not automatically ingest
    # aliases belonging to the project's default catalog. Explicit alias paths
    # still work with custom catalogs, and must reference that catalog's IDs.
    if aliases_path is None and catalog_path is not None:
        aliases = []
    else:
        alias_file = Path(aliases_path) if aliases_path is not None else _DEFAULT_ALIASES
        aliases = _load_aliases(
            alias_file, courses, explicitly_provided=aliases_path is not None
        )

    requested_id = _normalize_id(reference)
    if _ID_PATTERN.fullmatch(requested_id):
        course = courses.get(requested_id)
        if course is None or course["review_status"] != "verified":
            return _result("not_found")
        return _result("matched", {
            "course_id": requested_id,
            "course_name": course["name_ar"],
            "match_type": "course_id",
            "source_ref": course["source_ref"],
        })

    name_key = _normalize_name(reference)
    if not name_key:
        return _result("not_found")

    matches: dict[str, MatchCandidate] = {}
    for course_id, course in courses.items():
        if course["review_status"] == "verified" and _normalize_name(course["name_ar"]) == name_key:
            matches[course_id] = {
                "course_id": course_id,
                "course_name": course["name_ar"],
                "match_type": "exact_name",
                "source_ref": course["source_ref"],
            }

    for alias in aliases:
        if _normalize_name(alias["alias"]) != name_key:
            continue
        course_id = alias["course_id"]
        if course_id not in matches:  # Official exact name wins for the same ID.
            matches[course_id] = {
                "course_id": course_id,
                "course_name": courses[course_id]["name_ar"],
                "match_type": "alias",
                "source_ref": alias["source_ref"],
            }

    if not matches:
        return _result("not_found")
    if len(matches) > 1:
        return _result("ambiguous", candidates=[matches[key] for key in sorted(matches)])
    return _result("matched", next(iter(matches.values())))
