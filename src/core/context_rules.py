"""Placement-exam and elective-limit evaluation for the deterministic Core."""

from __future__ import annotations

from src.contracts import (
    AcademicContext,
    ConditionCode,
    ConditionIssue,
    ConditionStatus,
    Course,
)
from src.core.academic_rules import AcademicRules, PlacementExamRule


def _issue(
    code: ConditionCode,
    status: ConditionStatus,
    source_ref: str,
    reason: str,
) -> ConditionIssue:
    return {
        "code": code,
        "status": status,
        "source_ref": source_ref,
        "reason": reason,
    }


def _placement_rule_for_course(
    course_id: str,
    academic_rules: AcademicRules,
) -> tuple[PlacementExamRule, int] | None:
    """Return the exam rule and waiver threshold for one placement course."""

    for rule in academic_rules.placement_exams.values():
        if course_id == rule.remedial_course_id:
            return rule, academic_rules.remedial_waiver_min_score
        if course_id == rule.following_course_id:
            return rule, academic_rules.following_course_waiver_min_score
    return None


def placement_status(
    course_id: str,
    academic_context: AcademicContext | None,
    academic_rules: AcademicRules,
) -> tuple[str, ConditionIssue | None]:
    """Return exempted, not_exempted, unknown, or not_applicable.

    A score and an explicit exemption list are two supported ways to describe
    the same student fact. Conflicting or malformed values fail closed.
    """

    context: dict = academic_context or {}
    placement_rule = _placement_rule_for_course(course_id, academic_rules)
    raw_exemptions = context.get("exempted_course_ids")

    if placement_rule is None:
        if isinstance(raw_exemptions, list) and course_id in raw_exemptions:
            reason = (
                f"Course {course_id} is not a reviewed placement-exam exemption."
            )
            return "unknown", _issue(
                "placement_exam_exemption",
                "unknown",
                academic_rules.placement_source_ref,
                reason,
            )
        return "not_applicable", None

    rule, waiver_threshold = placement_rule
    list_signal: bool | None = None
    if "exempted_course_ids" in context:
        if not isinstance(raw_exemptions, list) or any(
            not isinstance(value, str) for value in raw_exemptions
        ):
            reason = "Placement-exam exemptions must be a list of course IDs."
            return "unknown", _issue(
                "placement_exam_exemption",
                "unknown",
                academic_rules.placement_source_ref,
                reason,
            )
        list_signal = course_id in raw_exemptions

    score_signal: bool | None = None
    raw_scores = context.get("placement_exam_scores")
    if "placement_exam_scores" in context:
        if not isinstance(raw_scores, dict):
            reason = "Placement-exam scores must be an exam-to-score mapping."
            return "unknown", _issue(
                "placement_exam_score",
                "unknown",
                academic_rules.placement_source_ref,
                reason,
            )
        if rule.exam in raw_scores:
            score = raw_scores[rule.exam]
            if (
                isinstance(score, bool)
                or not isinstance(score, int)
                or score < academic_rules.placement_score_min
                or score > academic_rules.placement_score_max
            ):
                reason = (
                    f"Placement score for {rule.exam} must be an integer from "
                    f"{academic_rules.placement_score_min} to "
                    f"{academic_rules.placement_score_max}."
                )
                return "unknown", _issue(
                    "placement_exam_score",
                    "unknown",
                    academic_rules.placement_source_ref,
                    reason,
                )
            score_signal = score >= waiver_threshold

    if (
        list_signal is not None
        and score_signal is not None
        and list_signal != score_signal
    ):
        reason = (
            f"Placement score and exemption list conflict for course {course_id}."
        )
        return "unknown", _issue(
            "placement_exam_exemption",
            "unknown",
            academic_rules.placement_source_ref,
            reason,
        )

    effective_signal = score_signal if score_signal is not None else list_signal
    if effective_signal is True:
        return "exempted", None
    if effective_signal is False:
        return "not_exempted", None

    reason = (
        f"Placement score or explicit exemption status is required for "
        f"course {course_id}."
    )
    return "unknown", _issue(
        "placement_exam_score",
        "unknown",
        academic_rules.placement_source_ref,
        reason,
    )


def resolve_placement_exemptions(
    academic_context: AcademicContext | None,
    academic_rules: AcademicRules,
) -> set[str]:
    """Return reviewed placement exemptions without changing passed hours."""

    course_ids = {
        course_id
        for rule in academic_rules.placement_exams.values()
        for course_id in (rule.remedial_course_id, rule.following_course_id)
    }
    return {
        course_id
        for course_id in course_ids
        if placement_status(
            course_id,
            academic_context,
            academic_rules,
        )[0]
        == "exempted"
    }


def major_elective_issue(
    course_id: str,
    completed_course_ids: set[str],
    desired_course_ids: list[str],
    courses: dict[str, Course],
    academic_rules: AcademicRules,
) -> ConditionIssue | None:
    """Return a failed condition when the request exceeds the reviewed cap."""

    course = courses.get(course_id)
    if course is None or course.get("category") != academic_rules.major_elective_category:
        return None

    completed_electives = {
        completed_id
        for completed_id in completed_course_ids
        if courses.get(completed_id, {}).get("category")
        == academic_rules.major_elective_category
    }
    requested_electives = {
        desired_id
        for desired_id in desired_course_ids
        if isinstance(desired_id, str)
        and courses.get(desired_id, {}).get("category")
        == academic_rules.major_elective_category
        and desired_id not in completed_electives
    }
    total = len(completed_electives | requested_electives)
    maximum = academic_rules.maximum_major_elective_courses
    if total <= maximum:
        return None

    reason = (
        f"The plan contains {total} major electives; the reviewed maximum is "
        f"{maximum}. Remove at least one requested major elective."
    )
    return _issue(
        "major_elective_limit",
        "failed",
        academic_rules.elective_source_ref,
        reason,
    )
