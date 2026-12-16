"""Load and validate the reviewed pilot course catalog.

The loader is intentionally strict about malformed structure and references.
Rows marked ``needs_review`` are retained so the checker can fail closed with
the corresponding decision status; they are never treated as verified rules.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Iterable, cast, get_args

from src.contracts import Course, EnglishNameClassification, Prerequisite

_ROOT = Path(__file__).resolve().parents[2]
_COURSES_PATH = _ROOT / "data" / "plan" / "courses.csv"
_ENGLISH_NAMES_PATH = _ROOT / "data" / "plan" / "course_names_en.csv"
_PREREQUISITES_PATH = _ROOT / "data" / "plan" / "prerequisites.csv"

_COURSE_COLUMNS = (
    "course_id",
    "name_ar",
    "credits",
    "category",
    "review_status",
    "source_ref",
)
_OPTIONAL_COURSE_COLUMNS = (
    "prerequisite_review_status",
    "prerequisite_coverage_complete",
)
_PREREQUISITE_COLUMNS = (
    "course_id",
    "required_course_id",
    "review_status",
    "source_ref",
)
_ENGLISH_NAME_COLUMNS = ("course_id", "name_en", "name_en_classification")
_VALID_REVIEW_STATUSES = ("verified", "needs_review")
_VALID_ENGLISH_NAME_CLASSIFICATIONS = frozenset(get_args(EnglishNameClassification))
_COURSE_ID_PATTERN = re.compile(r"^\d{7}$")


def _is_course_id(value: object) -> bool:
    """Return whether a course ID preserves the required seven digits."""

    return isinstance(value, str) and bool(_COURSE_ID_PATTERN.fullmatch(value))


def _has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _load_english_names(
    path: Path, course_ids: set[str]
) -> dict[str, tuple[str, EnglishNameClassification]]:
    """Load paired English labels and provenance only when the sidecar is complete."""

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if tuple(reader.fieldnames or ()) != _ENGLISH_NAME_COLUMNS:
                return {}

            names: dict[str, tuple[str, EnglishNameClassification]] = {}
            for row in reader:
                if None in row or any(
                    row.get(column) is None for column in _ENGLISH_NAME_COLUMNS
                ):
                    return {}

                course_id = (row.get("course_id") or "").strip()
                name_en = (row.get("name_en") or "").strip()
                classification = (row.get("name_en_classification") or "").strip()
                if (
                    not _is_course_id(course_id)
                    or not course_id.isascii()
                    or course_id in names
                    or not name_en
                    or classification not in _VALID_ENGLISH_NAME_CLASSIFICATIONS
                ):
                    return {}
                names[course_id] = (
                    name_en,
                    cast(EnglishNameClassification, classification),
                )
    except (OSError, UnicodeError, csv.Error):
        return {}

    if set(names) != course_ids:
        return {}
    return names


class CatalogValidationError(ValueError):
    """Raised when the catalog contains errors that make loading unsafe."""

    def __init__(self, errors: Iterable[str]) -> None:
        self.errors = tuple(errors)
        message = "Catalog validation failed:\n" + "\n".join(
            f"- {error}" for error in self.errors
        )
        super().__init__(message)


def _read_rows(
    path: Path,
    required_columns: tuple[str, ...],
    optional_columns: tuple[str, ...] = (),
) -> tuple[list[dict[str, str]], list[str]]:
    errors: list[str] = []
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        return [], [f"{path}: cannot read file ({exc})"]

    with handle:
        reader = csv.DictReader(handle)
        fieldnames = tuple(reader.fieldnames or ())
        duplicate_columns = sorted(
            {
                column
                for column in fieldnames
                if fieldnames.count(column) > 1
            }
        )
        if duplicate_columns:
            return [], [
                f"{path}: duplicate columns: {', '.join(duplicate_columns)}"
            ]
        missing = [column for column in required_columns if column not in fieldnames]
        if missing:
            return [], [f"{path}: missing required columns: {', '.join(missing)}"]

        selected_columns = required_columns + tuple(
            column for column in optional_columns if column in fieldnames
        )
        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                errors.append(f"{path}:{line_number}: malformed row has too many columns")
                continue
            rows.append(
                {
                    column: (row.get(column) or "").strip()
                    for column in selected_columns
                }
            )
    return rows, errors


def _parse_courses(path: Path) -> tuple[dict[str, Course], list[str]]:
    rows, errors = _read_rows(path, _COURSE_COLUMNS, _OPTIONAL_COURSE_COLUMNS)
    courses: dict[str, Course] = {}

    for line_number, row in enumerate(rows, start=2):
        course_id = row["course_id"]
        if not course_id:
            errors.append(f"{path}:{line_number}: course_id is required")
            continue
        if not _is_course_id(course_id):
            errors.append(
                f"{path}:{line_number}: course_id must be a seven-digit string: {course_id!r}"
            )
            continue
        if course_id in courses:
            errors.append(f"{path}:{line_number}: duplicate course_id {course_id}")
            continue
        if not row["name_ar"]:
            errors.append(f"{path}:{line_number}: name_ar is required for {course_id}")
            continue
        if row["credits"]:
            try:
                credits: int | None = int(row["credits"])
            except ValueError:
                errors.append(f"{path}:{line_number}: credits must be an integer for {course_id}")
                continue
            if credits < 0:
                errors.append(f"{path}:{line_number}: credits cannot be negative for {course_id}")
                continue
        else:
            credits = None
        if row["review_status"] not in _VALID_REVIEW_STATUSES:
            errors.append(
                f"{path}:{line_number}: invalid review_status for {course_id}: "
                f"{row['review_status']!r}"
            )
            continue
        if not row["source_ref"]:
            errors.append(f"{path}:{line_number}: source_ref is required for {course_id}")
            continue

        prerequisite_review_status = (
            row.get("prerequisite_review_status") or "needs_review"
        )
        if prerequisite_review_status not in _VALID_REVIEW_STATUSES:
            errors.append(
                f"{path}:{line_number}: invalid prerequisite_review_status for "
                f"{course_id}: {prerequisite_review_status!r}"
            )
            continue

        coverage_text = row.get("prerequisite_coverage_complete", "").casefold()
        if coverage_text in {"true", "yes", "1"}:
            prerequisite_coverage_complete = True
        elif coverage_text in {"false", "no", "0", ""}:
            # Missing coverage confirmation stays false. A reviewed relation
            # is not proof that every prerequisite condition is represented.
            prerequisite_coverage_complete = False
        else:
            errors.append(
                f"{path}:{line_number}: prerequisite_coverage_complete must be "
                f"true or false for {course_id}: {coverage_text!r}"
            )
            continue

        course: Course = {
            "course_id": course_id,
            "name_ar": row["name_ar"],
            "credits": credits,
            "category": row["category"],
            "review_status": row["review_status"],  # type: ignore[typeddict-item]
            # Missing coverage stays unknown. A future reviewed catalog may
            # provide this optional column explicitly.
            "prerequisite_review_status": prerequisite_review_status,  # type: ignore[typeddict-item]
            "prerequisite_coverage_complete": prerequisite_coverage_complete,
            "source_ref": row["source_ref"],
        }
        courses[course_id] = course

    return courses, errors


def _parse_prerequisites(path: Path) -> tuple[list[Prerequisite], list[str]]:
    rows, errors = _read_rows(path, _PREREQUISITE_COLUMNS)
    rules: list[Prerequisite] = []
    seen: set[tuple[str, str]] = set()

    for line_number, row in enumerate(rows, start=2):
        course_id = row["course_id"]
        required_course_id = row["required_course_id"]
        if not course_id or not required_course_id:
            errors.append(
                f"{path}:{line_number}: course_id and required_course_id are required"
            )
            continue
        if not _is_course_id(course_id) or not _is_course_id(required_course_id):
            errors.append(
                f"{path}:{line_number}: prerequisite IDs must be seven-digit strings: "
                f"{course_id!r} <- {required_course_id!r}"
            )
            continue
        pair = (course_id, required_course_id)
        if pair in seen:
            errors.append(
                f"{path}:{line_number}: duplicate prerequisite {course_id} <- "
                f"{required_course_id}"
            )
            continue
        seen.add(pair)
        if row["review_status"] not in _VALID_REVIEW_STATUSES:
            errors.append(
                f"{path}:{line_number}: invalid review_status for prerequisite "
                f"{course_id} <- {required_course_id}: {row['review_status']!r}"
            )
            continue
        if not row["source_ref"]:
            errors.append(
                f"{path}:{line_number}: source_ref is required for prerequisite "
                f"{course_id} <- {required_course_id}"
            )
            continue

        rule: Prerequisite = {
            "course_id": course_id,
            "required_course_id": required_course_id,
            "review_status": row["review_status"],  # type: ignore[typeddict-item]
            "source_ref": row["source_ref"],
        }
        rules.append(rule)

    return rules, errors


def _find_cycles(courses: dict[str, Course], rules: list[Prerequisite]) -> list[str]:
    graph: dict[str, list[str]] = {course_id: [] for course_id in courses}
    for rule in rules:
        if rule["course_id"] in courses and rule["required_course_id"] in courses:
            graph[rule["course_id"]].append(rule["required_course_id"])

    visiting: set[str] = set()
    visited: set[str] = set()
    cycles: list[str] = []

    def visit(course_id: str, path: list[str]) -> None:
        if course_id in visiting:
            cycle_start = path.index(course_id)
            cycles.append(" -> ".join(path[cycle_start:] + [course_id]))
            return
        if course_id in visited:
            return
        visiting.add(course_id)
        for required_id in graph[course_id]:
            visit(required_id, path + [course_id])
        visiting.remove(course_id)
        visited.add(course_id)

    for course_id in graph:
        visit(course_id, [])
    return cycles


def validate_catalog(
    courses: dict[str, Course], rules: list[Prerequisite]
) -> list[str]:
    """Return structural and review-status issues found in an in-memory catalog."""

    errors: list[str] = []
    if not isinstance(courses, dict):
        return ["courses must be a course-ID mapping"]
    if not isinstance(rules, list):
        return ["prerequisites must be a list of records"]
    for course_id, course in courses.items():
        if not _is_course_id(course_id):
            errors.append(f"course key {course_id!r} must be a seven-digit string")
        if not isinstance(course, dict):
            errors.append(f"course {course_id!r} must be a record")
            continue
        if course.get("course_id") != course_id:
            errors.append(f"course key {course_id!r} does not match its course_id")
        for field in ("name_ar", "category", "source_ref"):
            if not _has_text(course.get(field)):
                errors.append(f"course {course_id}: {field} must be non-empty text")
        credits = course.get("credits")
        if "credits" not in course or (
            credits is not None
            and (isinstance(credits, bool) or not isinstance(credits, int) or credits < 0)
        ):
            errors.append(f"course {course_id}: credits must be a non-negative integer or None")
        if course.get("review_status") not in _VALID_REVIEW_STATUSES:
            errors.append(f"course {course_id}: invalid review_status")
        elif course["review_status"] == "needs_review":
            errors.append(f"warning: course {course_id} is marked needs_review")
        if course.get("prerequisite_review_status") not in _VALID_REVIEW_STATUSES:
            errors.append(f"course {course_id}: invalid prerequisite_review_status")
        elif course["prerequisite_review_status"] == "needs_review":
            errors.append(
                f"warning: course {course_id} prerequisite coverage is marked needs_review"
            )
        # Older callers may omit coverage; omission stays unknown. A supplied
        # value must be a real bool, never a truthy string or integer.
        coverage = course.get("prerequisite_coverage_complete", False)
        if not isinstance(coverage, bool):
            errors.append(
                f"course {course_id}: prerequisite_coverage_complete must be boolean"
            )
        elif not coverage:
            errors.append(
                f"warning: course {course_id} full prerequisite coverage is not confirmed"
            )

    seen_rules: set[tuple[str, str]] = set()
    valid_edges: list[Prerequisite] = []
    for index, rule in enumerate(rules):
        if not isinstance(rule, dict):
            errors.append(f"prerequisite {index} must be a record")
            continue
        course_id = rule.get("course_id", "")
        required_id = rule.get("required_course_id", "")
        if not _is_course_id(course_id) or not _is_course_id(required_id):
            errors.append(
                f"prerequisite IDs must be seven-digit strings: {course_id} <- {required_id}"
            )
            continue
        valid_edges.append(rule)
        pair = (course_id, required_id)
        if pair in seen_rules:
            errors.append(f"duplicate prerequisite {course_id} <- {required_id}")
        seen_rules.add(pair)
        if course_id not in courses:
            errors.append(f"prerequisite refers to unknown course {course_id}")
        if required_id not in courses:
            if _is_course_id(required_id):
                errors.append(
                    f"warning: prerequisite {course_id} refers to unresolved external course "
                    f"{required_id}"
                )
            else:
                errors.append(
                    f"prerequisite {course_id} refers to malformed external course {required_id}"
                )
        if rule.get("review_status") not in _VALID_REVIEW_STATUSES:
            errors.append(f"prerequisite {course_id} <- {required_id}: invalid review_status")
        elif rule["review_status"] == "needs_review":
            errors.append(
                f"warning: prerequisite {course_id} <- {required_id} is marked needs_review"
            )
        if not _has_text(rule.get("source_ref")):
            errors.append(f"prerequisite {course_id} <- {required_id}: source_ref must be non-empty text")

    for cycle in _find_cycles(courses, valid_edges):
        errors.append(f"dependency cycle detected: {cycle}")
    return errors


def load_catalog() -> tuple[dict[str, Course], list[Prerequisite]]:
    """Load the pilot CSV files and reject unsafe structural data."""

    courses, course_errors = _parse_courses(_COURSES_PATH)
    rules, rule_errors = _parse_prerequisites(_PREREQUISITES_PATH)
    validation_errors = validate_catalog(courses, rules)
    all_errors = course_errors + rule_errors + validation_errors
    fatal_errors = [error for error in all_errors if not error.startswith("warning:")]
    if fatal_errors:
        raise CatalogValidationError(fatal_errors)

    english_names = _load_english_names(_ENGLISH_NAMES_PATH, set(courses))
    for course_id, (name_en, classification) in english_names.items():
        courses[course_id]["name_en"] = name_en
        courses[course_id]["name_en_classification"] = classification

    return courses, rules
