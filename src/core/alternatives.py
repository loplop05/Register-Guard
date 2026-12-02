"""Deterministic alternatives from the verified pilot catalog."""

from __future__ import annotations

from src.contracts import AcademicContext, Alternative, Course, Prerequisite
from src.core.academic_rules import AcademicRules, load_academic_rules
from src.core.checker import _valid_course_id_list, check_eligibility


def find_alternatives(
    completed_course_ids: list[str],
    desired_course_ids: list[str],
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    limit: int = 3,
    *,
    academic_context: AcademicContext | None = None,
    academic_rules: AcademicRules | None = None,
) -> list[Alternative]:
    """Return stable, currently eligible alternatives from the partial catalog."""

    if (
        limit <= 0
        or not _valid_course_id_list(completed_course_ids)
        or not _valid_course_id_list(desired_course_ids)
        or any(course_id not in courses for course_id in completed_course_ids)
        or any(course_id not in courses for course_id in desired_course_ids)
    ):
        return []

    completed = set(completed_course_ids)
    desired = set(desired_course_ids)
    rules_data = academic_rules or load_academic_rules()
    alternatives: list[Alternative] = []

    for course_id in sorted(courses):
        if course_id in completed or course_id in desired:
            continue
        # Include existing requests so a candidate cannot silently become a
        # fourth major elective when the current plan already fills the cap.
        checks = check_eligibility(
            completed_course_ids,
            [*desired_course_ids, course_id],
            courses,
            prerequisites,
            academic_context=academic_context,
            academic_rules=rules_data,
        )
        check = checks[-1]
        if check["status"] != "eligible":
            continue

        source_refs = list(dict.fromkeys([courses[course_id]["source_ref"], *check["source_refs"]]))
        alternatives.append(
            {
                "course_id": course_id,
                "reason": "Verified course currently eligible under the pilot catalog rules.",
                "source_refs": source_refs,
            }
        )
        if len(alternatives) >= limit:
            break

    return alternatives
