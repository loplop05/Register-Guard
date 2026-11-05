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
class PlacementExamRule:
    """Courses affected by one reviewed placement exam."""

    exam: str
    remedial_course_id: str
    following_course_id: str


@dataclass(frozen=True)
class AcademicRules:
    """Small executable view of the reviewed rules needed by the checker."""

    credit_approval_course_ids: frozenset[str]
    minimum_completed_passed_credit_hours: int
    department_approval_required: bool
    credit_approval_source_ref: str
    final_semester_course_ids: frozenset[str]
    final_semester_source_refs: dict[str, str]
    major_elective_category: str
    maximum_major_elective_courses: int
    elective_source_ref: str
    placement_score_min: int
    placement_score_max: int
    remedial_waiver_min_score: int
    following_course_waiver_min_score: int
    placement_exams: dict[str, PlacementExamRule]
    placement_source_ref: str


def _required_mapping(value: object, field: str) -> dict:
    if not isinstance(value, dict):
        raise AcademicRulesValidationError(f"{field} must be an object")
    return value


def _required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AcademicRulesValidationError(f"{field} must be a non-empty string")
    return value.strip()


def _required_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise AcademicRulesValidationError(f"{field} must be an integer")
    return value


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
    rules_source_ref = _required_text(root.get("source_ref"), "source_ref")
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
            raise AcademicRulesValidationError(
                f"Unsupported course-specific rule condition for {course_id}"
            )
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

    elective_limits = _required_mapping(
        root.get("elective_limits"),
        "elective_limits",
    )
    major_elective = _required_mapping(
        elective_limits.get("major_elective"),
        "elective_limits.major_elective",
    )
    major_elective_category = _required_text(
        major_elective.get("category"),
        "elective_limits.major_elective.category",
    )
    maximum_major_electives = _required_int(
        major_elective.get("maximum_completed_courses"),
        "elective_limits.major_elective.maximum_completed_courses",
    )
    if maximum_major_electives < 0:
        raise AcademicRulesValidationError(
            "maximum_completed_courses cannot be negative"
        )
    if major_elective.get("count_completed_and_newly_requested_courses_together") is not True:
        raise AcademicRulesValidationError(
            "major electives must count completed and requested courses together"
        )
    if major_elective.get("do_not_recommend_fourth_major_elective") is not True:
        raise AcademicRulesValidationError(
            "major elective limit must reject an additional course"
        )

    placement = _required_mapping(
        root.get("placement_exams"),
        "placement_exams",
    )
    placement_score_min = _required_int(
        placement.get("score_min"),
        "placement_exams.score_min",
    )
    placement_score_max = _required_int(
        placement.get("score_max"),
        "placement_exams.score_max",
    )
    if placement_score_min < 0 or placement_score_max < placement_score_min:
        raise AcademicRulesValidationError("placement score range is invalid")

    raw_results = placement.get("results")
    if not isinstance(raw_results, list) or not raw_results:
        raise AcademicRulesValidationError("placement_exams.results must be a list")
    ranges_by_action: dict[str, tuple[int, int]] = {}
    ordered_ranges: list[tuple[int, int]] = []
    for index, raw_result in enumerate(raw_results):
        result = _required_mapping(raw_result, f"placement result {index}")
        action = _required_text(result.get("action"), f"placement result {index}.action")
        if action in ranges_by_action:
            raise AcademicRulesValidationError(
                f"duplicate placement action: {action}"
            )
        result_min = _required_int(
            result.get("score_min"),
            f"placement result {index}.score_min",
        )
        result_max = _required_int(
            result.get("score_max"),
            f"placement result {index}.score_max",
        )
        if result_min > result_max:
            raise AcademicRulesValidationError(
                f"placement result {index} has an invalid range"
            )
        ranges_by_action[action] = (result_min, result_max)
        ordered_ranges.append((result_min, result_max))

    required_actions = (
        "must_take_and_pass_remedial_course",
        "remedial_waived_following_course_can_be_taken",
        "remedial_and_following_course_waived",
    )
    if set(ranges_by_action) != set(required_actions):
        raise AcademicRulesValidationError(
            "placement results must define the three reviewed actions"
        )
    ordered_ranges.sort()
    if ordered_ranges[0][0] != placement_score_min:
        raise AcademicRulesValidationError(
            "placement result ranges do not start at score_min"
        )
    if ordered_ranges[-1][1] != placement_score_max:
        raise AcademicRulesValidationError(
            "placement result ranges do not end at score_max"
        )
    for previous, current in zip(ordered_ranges, ordered_ranges[1:]):
        if previous[1] + 1 != current[0]:
            raise AcademicRulesValidationError(
                "placement result ranges must be contiguous"
            )

    # Threshold-based evaluation is safe only when higher scores grant more
    # exemptions. JSON row order is irrelevant; action-to-range order is not.
    if [ranges_by_action[action] for action in required_actions] != ordered_ranges:
        raise AcademicRulesValidationError(
            "placement actions must follow increasing score order"
        )

    remedial_waiver_min = ranges_by_action[
        "remedial_waived_following_course_can_be_taken"
    ][0]
    following_waiver_min = ranges_by_action[
        "remedial_and_following_course_waived"
    ][0]
    if placement.get("exempted_following_course_satisfies_later_prerequisites") is not True:
        raise AcademicRulesValidationError(
            "following-course exemptions must satisfy later prerequisites"
        )

    raw_exams = placement.get("exams")
    if not isinstance(raw_exams, list) or not raw_exams:
        raise AcademicRulesValidationError("placement_exams.exams must be a list")
    placement_exams: dict[str, PlacementExamRule] = {}
    placement_course_ids: set[str] = set()
    for index, raw_exam in enumerate(raw_exams):
        exam_data = _required_mapping(raw_exam, f"placement exam {index}")
        exam = _required_text(exam_data.get("exam"), f"placement exam {index}.exam")
        if exam in placement_exams:
            raise AcademicRulesValidationError(f"duplicate placement exam: {exam}")
        remedial_ids = _course_ids(
            [exam_data.get("remedial_course_id")],
            f"placement exam {exam}.remedial_course_id",
        )
        following_ids = _course_ids(
            [exam_data.get("following_course_id")],
            f"placement exam {exam}.following_course_id",
        )
        remedial_id = next(iter(remedial_ids))
        following_id = next(iter(following_ids))
        if remedial_id == following_id:
            raise AcademicRulesValidationError(
                f"placement exam {exam} uses the same course twice"
            )
        if remedial_id in placement_course_ids or following_id in placement_course_ids:
            raise AcademicRulesValidationError(
                f"placement exam {exam} reuses a placement course"
            )
        placement_course_ids.update({remedial_id, following_id})
        placement_exams[exam] = PlacementExamRule(
            exam=exam,
            remedial_course_id=remedial_id,
            following_course_id=following_id,
        )

    return AcademicRules(
        credit_approval_course_ids=credit_course_ids,
        minimum_completed_passed_credit_hours=minimum_hours,
        department_approval_required=True,
        credit_approval_source_ref=credit_source_ref,
        final_semester_course_ids=frozenset(final_semester_ids),
        final_semester_source_refs=final_semester_refs,
        major_elective_category=major_elective_category,
        maximum_major_elective_courses=maximum_major_electives,
        elective_source_ref=rules_source_ref,
        placement_score_min=placement_score_min,
        placement_score_max=placement_score_max,
        remedial_waiver_min_score=remedial_waiver_min,
        following_course_waiver_min_score=following_waiver_min,
        placement_exams=placement_exams,
        placement_source_ref=rules_source_ref,
    )
