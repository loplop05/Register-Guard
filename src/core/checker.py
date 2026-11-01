"""Fail-closed deterministic course eligibility decisions."""

from __future__ import annotations

import re

from src.contracts import Course, CourseCheck, Prerequisite

_COURSE_ID_PATTERN = re.compile(r"^\d{7}$")


def _unique_refs(*refs: str) -> list[str]:
    return list(dict.fromkeys(ref for ref in refs if ref))


def _valid_course_id(value: object) -> bool:
    return isinstance(value, str) and bool(_COURSE_ID_PATTERN.fullmatch(value))


def check_eligibility(
    completed_course_ids: list[str],
    desired_course_ids: list[str],
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
) -> list[CourseCheck]:
    """Return one deterministic decision for each requested course.

    Desired courses are never added to the completed set. This prevents a
    student selecting two courses in the same semester from satisfying one
    course's prerequisite with the other selected course.
    """

    completed = {
        course_id
        for course_id in completed_course_ids
        if _valid_course_id(course_id)
    }
    rules_by_course: dict[str, list[Prerequisite]] = {}
    for rule in prerequisites:
        rules_by_course.setdefault(rule["course_id"], []).append(rule)

    checks: list[CourseCheck] = []
    for course_id in desired_course_ids:
        if not _valid_course_id(course_id):
            display_id = course_id if isinstance(course_id, str) else str(course_id)
            checks.append(
                {
                    "course_id": display_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": [],
                    "reason": "Course ID must be a seven-digit string.",
                }
            )
            continue

        course = courses.get(course_id)
        if course_id in completed:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "already_completed",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(course["source_ref"] if course else ""),
                    "reason": "Course is already in the completed-course list.",
                }
            )
            continue

        if course is None:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": [],
                    "reason": "Course is not present in the reviewed pilot catalog.",
                }
            )
            continue

        course_refs = [course["source_ref"]]
        if course["review_status"] != "verified":
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(*course_refs),
                    "reason": "Course record has not been fully reviewed.",
                }
            )
            continue

        if course["prerequisite_review_status"] != "verified":
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(course["source_ref"]),
                    "reason": "Prerequisite coverage for this course is not fully reviewed.",
                }
            )
            continue

        rules = rules_by_course.get(course_id, [])
        rule_refs = [rule["source_ref"] for rule in rules]
        if any(rule["review_status"] != "verified" for rule in rules):
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(*course_refs, *rule_refs),
                    "reason": "At least one prerequisite rule is not fully reviewed.",
                }
            )
            continue

        if len(rules) > 1:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(*course_refs, *rule_refs),
                    "reason": (
                        "Multiple prerequisite rows are present, but their AND/OR "
                        "relationship has not been explicitly verified."
                    ),
                }
            )
            continue

        if not rules:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "eligible",
                    "missing_prerequisites": [],
                    "source_refs": _unique_refs(*course_refs),
                    "reason": "Course is reviewed and has no applicable prerequisite rule in the pilot catalog.",
                }
            )
            continue

        rule = rules[0]
        required_id = rule["required_course_id"]
        if required_id not in courses:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "needs_review",
                    "missing_prerequisites": [required_id],
                    "source_refs": _unique_refs(*course_refs, rule["source_ref"]),
                    "reason": "Prerequisite points to a course missing from the catalog.",
                }
            )
            continue

        if required_id not in completed:
            checks.append(
                {
                    "course_id": course_id,
                    "status": "ineligible",
                    "missing_prerequisites": [required_id],
                    "source_refs": _unique_refs(rule["source_ref"]),
                    "reason": f"Missing verified prerequisite: {required_id}.",
                }
            )
            continue

        checks.append(
            {
                "course_id": course_id,
                "status": "eligible",
                "missing_prerequisites": [],
                "source_refs": _unique_refs(rule["source_ref"]),
                "reason": f"Verified prerequisite completed: {required_id}.",
            }
        )

    return checks
