"""Deterministic alternatives from the verified pilot catalog."""

from __future__ import annotations

from src.contracts import Alternative, Course, Prerequisite
from src.core.checker import check_eligibility


def find_alternatives(
    completed_course_ids: list[str],
    desired_course_ids: list[str],
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    limit: int = 3,
) -> list[Alternative]:
    """Return stable, currently eligible alternatives from the partial catalog."""

    if limit <= 0:
        return []

    completed = set(completed_course_ids)
    desired = set(desired_course_ids)
    alternatives: list[Alternative] = []

    for course_id in sorted(courses):
        if course_id in completed or course_id in desired:
            continue
        check = check_eligibility(
            completed_course_ids,
            [course_id],
            courses,
            prerequisites,
        )[0]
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
