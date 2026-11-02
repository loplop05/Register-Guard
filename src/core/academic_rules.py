"""Load the reviewed academic conditions used by the deterministic Core."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


_ROOT = Path(__file__).resolve().parents[2]
_ACADEMIC_RULES_PATH = _ROOT / "data" / "plan" / "academic_rules.json"
_COURSE_ID_PATTERN = re.compile(r"^\d{7}$")


class AcademicRulesValidationError(ValueError):
    """Raised when academic rule data cannot be applied safely."""


@dataclass(frozen=True)
class AcademicRules:
    """Small executable view of the reviewed rules needed by the checker."""

    credit_approval_course_ids: frozenset[str]
    minimum_completed_passed_credit_hours: int
    department_approval_required: bool
    credit_approval_source_ref: str
    final_semester_course_ids: frozenset[str]
    final_semester_source_refs: dict[str, str]


def _required_mapping(value: object, field: str) -> dict:
    if not isinstance(value, dict):
        raise AcademicRulesValidationError(f"{field} must be an object")
    return value


def _required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AcademicRulesValidationError(f"{field} must be a non-empty string")
    return value.strip()


def _course_ids(value: object, field: str) -> frozenset[str]:
    if not isinstance(value, list) or not value:
        raise AcademicRulesValidationError(f"{field} must be a non-empty list")

    course_ids: list[str] = []
    for course_id in value:
        if not isinstance(course_id, str) or not _COURSE_ID_PATTERN.fullmatch(course_id):
            raise AcademicRulesValidationError(
                f"{field} contains an invalid course ID: {course_id!r}"
            )
        course_ids.append(course_id)

    if len(course_ids) != len(set(course_ids)):
        raise AcademicRulesValidationError(f"{field} contains duplicate course IDs")
    return frozenset(course_ids)


def load_academic_rules(path: str | Path | None = None) -> AcademicRules:
    """Load and validate the special conditions required by the checker."""

    rules_path = Path(path) if path is not None else _ACADEMIC_RULES_PATH
    try:
        data = json.loads(rules_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AcademicRulesValidationError(
            f"Cannot load academic rules from {rules_path}: {exc}"
        ) from exc

    root = _required_mapping(data, "academic rules")
    if root.get("rules_review_status") != "verified":
        raise AcademicRulesValidationError("academic rules are not verified")
    credit_rules = _required_mapping(
        root.get("credit_and_approval_conditions"),
        "credit_and_approval_conditions",
    )
    credit_course_ids = _course_ids(
        credit_rules.get("course_ids"),
        "credit_and_approval_conditions.course_ids",
    )

    minimum_hours = credit_rules.get("minimum_completed_passed_credit_hours")
    if isinstance(minimum_hours, bool) or not isinstance(minimum_hours, int):
        raise AcademicRulesValidationError(
            "minimum_completed_passed_credit_hours must be an integer"
        )
    if minimum_hours < 0:
        raise AcademicRulesValidationError(
            "minimum_completed_passed_credit_hours cannot be negative"
        )
    if credit_rules.get("all_conditions_required") is not True:
        raise AcademicRulesValidationError(
            "credit and approval conditions must use an explicit AND rule"
        )
    if credit_rules.get("department_approval_required") is not True:
        raise AcademicRulesValidationError(
            "department_approval_required must be true for restricted courses"
        )
    if credit_rules.get("currently_enrolled_credit_hours_count") is not False:
        raise AcademicRulesValidationError(
            "currently enrolled credit hours must not count toward the minimum"
        )

    credit_source_ref = _required_text(
        credit_rules.get("source_ref"),
        "credit_and_approval_conditions.source_ref",
    )

    specific_rules = _required_mapping(
        root.get("course_specific_registration_conditions"),
        "course_specific_registration_conditions",
    )
    final_semester_ids: set[str] = set()
    final_semester_refs: dict[str, str] = {}
    for course_id, raw_rule in specific_rules.items():
        if not isinstance(course_id, str) or not _COURSE_ID_PATTERN.fullmatch(course_id):
            raise AcademicRulesValidationError(
                f"Invalid course-specific rule ID: {course_id!r}"
            )
        rule = _required_mapping(raw_rule, f"course rule {course_id}")
        if rule.get("condition") != "last_semester_only":
            continue
        if rule.get("student_must_be_in_final_semester") is not True:
            raise AcademicRulesValidationError(
                f"Final-semester rule is incomplete for {course_id}"
            )
        if rule.get("review_status") != "verified":
            raise AcademicRulesValidationError(
                f"Final-semester rule is not verified for {course_id}"
            )
        final_semester_ids.add(course_id)
        final_semester_refs[course_id] = _required_text(
            rule.get("source_ref"),
            f"course rule {course_id}.source_ref",
        )

    if not final_semester_ids:
        raise AcademicRulesValidationError(
            "At least one verified final-semester rule is required"
        )

    return AcademicRules(
        credit_approval_course_ids=credit_course_ids,
        minimum_completed_passed_credit_hours=minimum_hours,
        department_approval_required=True,
        credit_approval_source_ref=credit_source_ref,
        final_semester_course_ids=frozenset(final_semester_ids),
        final_semester_source_refs=final_semester_refs,
    )
