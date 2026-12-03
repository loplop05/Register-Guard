"""Fail-closed deterministic course eligibility decisions."""

from __future__ import annotations

import re
from collections.abc import Mapping

from src.contracts import (
    AcademicContext,
    ConditionCode,
    ConditionIssue,
    ConditionStatus,
    Course,
    CourseCheck,
    DecisionStatus,
    Prerequisite,
)
from src.core.academic_rules import AcademicRules, load_academic_rules
from src.core.catalog import validate_catalog
from src.core.context_rules import (
    major_elective_issue,
    placement_status,
    resolve_placement_exemptions,
)


_COURSE_ID_PATTERN = re.compile(r"^\d{7}$")
_TRI_STATE_VALUES = {"yes", "no", "unknown"}
_PLACEMENT_EXAMS = {"computer", "arabic", "english"}


def _unique_refs(*refs: str) -> list[str]:
    return list(dict.fromkeys(ref for ref in refs if ref))


def _valid_course_id(value: object) -> bool:
    return isinstance(value, str) and bool(_COURSE_ID_PATTERN.fullmatch(value))


def _valid_course_id_list(value: object) -> bool:
    return isinstance(value, list) and all(_valid_course_id(item) for item in value)


def _needs_review_checks(
    course_ids: object,
    reason: str,
    code: ConditionCode = "invalid_course_id",
) -> list[CourseCheck]:
    ids = course_ids if isinstance(course_ids, list) else [course_ids]
    return [
        _check(
            str(course_id),
            "needs_review",
            reason,
            unmet_conditions=[_issue(code, "unknown", "", reason)],
        )
        for course_id in ids
    ]


def _academic_context_error(
    value: object,
    academic_rules: AcademicRules,
) -> str | None:
    """Return a fail-closed error for malformed direct Core context."""

    if value is None:
        return None
    if not isinstance(value, Mapping):
        return "Academic context must be an object."

    completed_hours = value.get("completed_passed_credit_hours")
    if completed_hours is not None and (
        isinstance(completed_hours, bool)
        or not isinstance(completed_hours, int)
        or completed_hours < 0
    ):
        return "Completed and passed credit hours must be a non-negative integer."

    approvals = value.get("department_approvals")
    if approvals is not None:
        if not isinstance(approvals, Mapping):
            return "Department approvals must be a course-to-status mapping."
        for course_id, status in approvals.items():
            if (
                not _valid_course_id(course_id)
                or not isinstance(status, str)
                or status not in _TRI_STATE_VALUES
            ):
                return "Department approvals must use seven-digit course IDs and yes/no/unknown values."

    final_semester = value.get("is_final_semester")
    if (
        final_semester is not None
        and (
            not isinstance(final_semester, str)
            or final_semester not in _TRI_STATE_VALUES
        )
    ):
        return "Final-semester status must be yes, no, or unknown."

    scores = value.get("placement_exam_scores")
    if scores is not None:
        if not isinstance(scores, Mapping):
            return "Placement-exam scores must be an exam-to-score mapping."
        for exam, score in scores.items():
            if exam not in _PLACEMENT_EXAMS:
                return "Placement-exam scores contain an unsupported exam."
            if score is not None and (
                isinstance(score, bool)
                or not isinstance(score, int)
            ):
                return "Placement-exam scores must be integers."

    exemptions = value.get("exempted_course_ids")
    if exemptions is not None:
        if (
            not isinstance(exemptions, list)
            or any(not _valid_course_id(course_id) for course_id in exemptions)
            or len(exemptions) != len(set(exemptions))
        ):
            return "Exempted course IDs must be a unique list of seven-digit strings."

    target_hours = value.get("target_credit_hours")
    if target_hours is not None and (
        isinstance(target_hours, bool)
        or not isinstance(target_hours, int)
        or target_hours < 0
    ):
        return "Target credit hours must be a non-negative integer."

    study_level = value.get("study_level")
    if study_level is not None and (
        not isinstance(study_level, str) or not study_level.strip()
    ):
        return "Study level must be a non-empty string."

    return None


def _irrelevant_placement_score_issue(
    course_id: str,
    prerequisites: list[Prerequisite],
    academic_context: AcademicContext | None,
    academic_rules: AcademicRules,
) -> ConditionIssue | None:
    """Reject an out-of-range score when placement logic cannot catch it."""

    if not isinstance(academic_context, Mapping):
        return None
    scores = academic_context.get("placement_exam_scores")
    if not isinstance(scores, Mapping):
        return None

    for exam, score in scores.items():
        if not isinstance(score, int) or isinstance(score, bool):
            continue
        if (
            academic_rules.placement_score_min
            <= score
            <= academic_rules.placement_score_max
        ):
            continue
        placement_rule = academic_rules.placement_exams.get(exam)
        if placement_rule is None:
            continue
        placement_course_ids = {
            placement_rule.remedial_course_id,
            placement_rule.following_course_id,
        }
        if course_id in placement_course_ids:
            continue
        if any(
            rule["course_id"] == course_id
            and rule["required_course_id"] in placement_course_ids
            for rule in prerequisites
        ):
            continue
        reason = (
            f"Placement score for {exam} must be an integer from "
            f"{academic_rules.placement_score_min} to "
            f"{academic_rules.placement_score_max}."
        )
        return _issue("academic_context", "unknown", "", reason)
    return None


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


def _special_condition_issues(
    course_id: str,
    academic_context: AcademicContext | None,
    academic_rules: AcademicRules,
) -> list[ConditionIssue]:
    """Return failed or unknown special conditions for one course."""

    context: dict = academic_context or {}
    issues: list[ConditionIssue] = []

    if course_id in academic_rules.credit_approval_course_ids:
        source_ref = academic_rules.credit_approval_source_ref
        completed_hours = context.get("completed_passed_credit_hours")
        minimum_hours = academic_rules.minimum_completed_passed_credit_hours
        if completed_hours is None:
            issues.append(
                _issue(
                    "completed_passed_credit_hours",
                    "unknown",
                    source_ref,
                    "Completed and passed credit hours are required for this course.",
                )
            )
        elif (
            isinstance(completed_hours, bool)
            or not isinstance(completed_hours, int)
            or completed_hours < 0
        ):
            issues.append(
                _issue(
                    "completed_passed_credit_hours",
                    "unknown",
                    source_ref,
                    "Completed and passed credit hours must be a non-negative integer.",
                )
            )
        elif completed_hours < minimum_hours:
            issues.append(
                _issue(
                    "completed_passed_credit_hours",
                    "failed",
                    source_ref,
                    f"At least {minimum_hours} completed and passed credit hours are required.",
                )
            )

        approvals = context.get("department_approvals")
        approval = approvals.get(course_id) if isinstance(approvals, dict) else None
        if approval == "no":
            issues.append(
                _issue(
                    "department_approval",
                    "failed",
                    source_ref,
                    "Department approval is required for this course.",
                )
            )
        elif approval != "yes":
            issues.append(
                _issue(
                    "department_approval",
                    "unknown",
                    source_ref,
                    "Department approval status is required for this course.",
                )
            )

    if course_id in academic_rules.final_semester_course_ids:
        source_ref = academic_rules.final_semester_source_refs[course_id]
        final_semester = context.get("is_final_semester")
        if final_semester == "no":
            issues.append(
                _issue(
                    "final_semester",
                    "failed",
                    source_ref,
                    "This course may only be requested in the final semester.",
                )
            )
        elif final_semester != "yes":
            issues.append(
                _issue(
                    "final_semester",
                    "unknown",
                    source_ref,
                    "Final-semester status is required for this course.",
                )
            )

    return issues


def _check(
    course_id: str,
    status: DecisionStatus,
    reason: str,
    *,
    missing_prerequisites: list[str] | None = None,
    source_refs: list[str] | None = None,
    unmet_conditions: list[ConditionIssue] | None = None,
) -> CourseCheck:
    return {
        "course_id": course_id,
        "status": status,
        "missing_prerequisites": missing_prerequisites or [],
        "source_refs": source_refs or [],
        "reason": reason,
        "unmet_conditions": unmet_conditions or [],
    }


def _eligible_check(
    course: Course,
    academic_rules: AcademicRules,
    prerequisite_reason: str,
    source_refs: list[str],
    *,
    placement_not_exempted: bool,
) -> CourseCheck:
    """Explain passed conditions using the existing result contract.

    Call only after all applicable checks pass. Successful conditions belong
    in the explanation and citations, never in unmet_conditions.
    """

    course_id = course["course_id"]
    reasons = [prerequisite_reason]
    refs = [course["source_ref"], *source_refs]
    if course_id in academic_rules.credit_approval_course_ids:
        reasons.append(
            f"At least {academic_rules.minimum_completed_passed_credit_hours} "
            "completed and passed credit hours confirmed; department approval confirmed."
        )
        refs.append(academic_rules.credit_approval_source_ref)
    if course_id in academic_rules.final_semester_course_ids:
        reasons.append("Final semester requirement satisfied.")
        refs.append(academic_rules.final_semester_source_refs[course_id])
    if course["category"] == academic_rules.major_elective_category:
        reasons.append(
            "Completed and requested major electives are within the limit of "
            f"{academic_rules.maximum_major_elective_courses}."
        )
        refs.append(academic_rules.elective_source_ref)
    if placement_not_exempted:
        reasons.append("Placement status confirmed: this course is not waived.")
        refs.append(academic_rules.placement_source_ref)
    return _check(
        course_id, "eligible", " ".join(reasons), source_refs=_unique_refs(*refs)
    )


def check_eligibility(
    completed_course_ids: list[str],
    desired_course_ids: list[str],
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    *,
    academic_context: AcademicContext | None = None,
    academic_rules: AcademicRules | None = None,
) -> list[CourseCheck]:
    """Return one deterministic decision for each requested course.

    Existing four-argument callers remain valid. Restricted courses fail
    closed when the optional academic context is missing. Desired courses are
    never added to the completed set, so same-term requests cannot satisfy a
    prerequisite. Malformed catalog records return needs_review for the whole
    request; an omitted coverage flag remains an unknown course-level fact.
    """

    rules_data = academic_rules or load_academic_rules()
    if not isinstance(desired_course_ids, list):
        reason = "Desired course IDs must be a list of seven-digit strings."
        return _needs_review_checks(desired_course_ids, reason)
    if not _valid_course_id_list(desired_course_ids):
        reason = "Desired course IDs must be a list of seven-digit strings."
        return _needs_review_checks(desired_course_ids, reason)
    if not _valid_course_id_list(completed_course_ids):
        reason = "Completed course IDs must be a list of seven-digit strings."
        return _needs_review_checks(desired_course_ids, reason)

    context_error = _academic_context_error(academic_context, rules_data)
    if context_error:
        return _needs_review_checks(
            desired_course_ids,
            context_error,
            "academic_context",
        )

    # Direct callers can bypass the CSV loader. Validate the complete catalog
    # because even an unrequested course can affect the elective count.
    catalog_errors = [
        error for error in validate_catalog(courses, prerequisites)
        if not error.startswith("warning:")
    ]
    if catalog_errors:
        reason = "Catalog data failed validation. " + " ".join(catalog_errors)
        return [
            _check(
                str(course_id), "needs_review", reason,
                unmet_conditions=[_issue("course_review", "unknown", "", reason)],
            )
            for course_id in desired_course_ids
        ]
    reported_completed = set(completed_course_ids)
    completed = {
        course_id
        for course_id in reported_completed
        if courses.get(course_id, {}).get("review_status") == "verified"
    }
    unknown_completed = reported_completed - set(courses)
    unreviewed_completed = reported_completed - completed - unknown_completed
    placement_exemptions = resolve_placement_exemptions(
        academic_context,
        rules_data,
    )
    prerequisite_satisfied = completed | placement_exemptions
    rules_by_course: dict[str, list[Prerequisite]] = {}
    for rule in prerequisites:
        rules_by_course.setdefault(rule["course_id"], []).append(rule)

    checks: list[CourseCheck] = []
    for raw_course_id in desired_course_ids:
        if not _valid_course_id(raw_course_id):
            display_id = raw_course_id if isinstance(raw_course_id, str) else str(raw_course_id)
            reason = "Course ID must be a seven-digit string."
            checks.append(
                _check(
                    display_id,
                    "needs_review",
                    reason,
                    unmet_conditions=[
                        _issue("invalid_course_id", "unknown", "", reason)
                    ],
                )
            )
            continue

        course_id = raw_course_id
        course = courses.get(course_id)
        if course is None:
            reason = "Course is not present in the reviewed pilot catalog."
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    unmet_conditions=[
                        _issue("unknown_course", "unknown", "", reason)
                    ],
                )
            )
            continue

        if course_id in completed:
            checks.append(
                _check(
                    course_id,
                    "already_completed",
                    "Course is already in the completed-course list.",
                    source_refs=_unique_refs(course["source_ref"]),
                )
            )
            continue

        if course["review_status"] != "verified":
            reason = "Course record has not been fully reviewed."
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    source_refs=_unique_refs(course["source_ref"]),
                    unmet_conditions=[
                        _issue(
                            "course_review",
                            "unknown",
                            course["source_ref"],
                            reason,
                        )
                    ],
                )
            )
            continue

        irrelevant_score_issue = _irrelevant_placement_score_issue(
            course_id,
            prerequisites,
            academic_context,
            rules_data,
        )
        if irrelevant_score_issue is not None:
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    irrelevant_score_issue["reason"],
                    source_refs=_unique_refs(
                        course["source_ref"],
                        irrelevant_score_issue["source_ref"],
                    ),
                    unmet_conditions=[irrelevant_score_issue],
                )
            )
            continue

        course_placement_status, placement_issue = placement_status(
            course_id,
            academic_context,
            rules_data,
        )
        if placement_issue is not None:
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    placement_issue["reason"],
                    source_refs=_unique_refs(
                        course["source_ref"],
                        placement_issue["source_ref"],
                    ),
                    unmet_conditions=[placement_issue],
                )
            )
            continue
        if course_placement_status == "exempted":
            checks.append(
                _check(
                    course_id,
                    "already_completed",
                    (
                        "Course requirement is already satisfied by a reviewed "
                        "placement-exam exemption; this does not add passed hours."
                    ),
                    source_refs=_unique_refs(
                        course["source_ref"],
                        rules_data.placement_source_ref,
                    ),
                )
            )
            continue

        special_issues = _special_condition_issues(
            course_id,
            academic_context,
            rules_data,
        )
        elective_issue = major_elective_issue(
            course_id,
            completed,
            desired_course_ids,
            courses,
            rules_data,
        )
        if elective_issue is not None:
            special_issues.append(elective_issue)
        if special_issues:
            has_failed_condition = any(
                issue["status"] == "failed" for issue in special_issues
            )
            status: DecisionStatus = (
                "ineligible" if has_failed_condition else "needs_review"
            )
            reason = " ".join(issue["reason"] for issue in special_issues)
            checks.append(
                _check(
                    course_id,
                    status,
                    reason,
                    source_refs=_unique_refs(
                        course["source_ref"],
                        *(issue["source_ref"] for issue in special_issues),
                    ),
                    unmet_conditions=special_issues,
                )
            )
            continue

        coverage_is_complete = course.get(
            "prerequisite_coverage_complete", False
        )
        if (
            course["prerequisite_review_status"] != "verified"
            or coverage_is_complete is not True
        ):
            reason = "Full prerequisite coverage for this course is not confirmed."
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    source_refs=_unique_refs(course["source_ref"]),
                    unmet_conditions=[
                        _issue(
                            "prerequisite_coverage",
                            "unknown",
                            course["source_ref"],
                            reason,
                        )
                    ],
                )
            )
            continue

        rules = rules_by_course.get(course_id, [])
        rule_refs = [rule["source_ref"] for rule in rules]
        if any(rule["review_status"] != "verified" for rule in rules):
            reason = "At least one prerequisite rule is not fully reviewed."
            source_ref = next(
                (
                    rule["source_ref"]
                    for rule in rules
                    if rule["review_status"] != "verified"
                ),
                course["source_ref"],
            )
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    source_refs=_unique_refs(course["source_ref"], *rule_refs),
                    unmet_conditions=[
                        _issue(
                            "prerequisite_rule",
                            "unknown",
                            source_ref,
                            reason,
                        )
                    ],
                )
            )
            continue

        if len(rules) > 1:
            reason = (
                "Multiple prerequisite rows are present, but their AND/OR "
                "relationship has not been explicitly verified."
            )
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    source_refs=_unique_refs(course["source_ref"], *rule_refs),
                    unmet_conditions=[
                        _issue(
                            "prerequisite_rule",
                            "unknown",
                            rule_refs[0] if rule_refs else course["source_ref"],
                            reason,
                        )
                    ],
                )
            )
            continue

        if unknown_completed and not any(
            rule["required_course_id"] in unknown_completed for rule in rules
        ):
            reason = (
                "Completed course IDs must exist in the reviewed pilot catalog: "
                + ", ".join(sorted(unknown_completed))
                + "."
            )
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    source_refs=_unique_refs(course["source_ref"]),
                    unmet_conditions=[
                        _issue("unknown_course", "unknown", "", reason)
                    ],
                )
            )
            continue

        if not rules:
            checks.append(
                _eligible_check(
                    course,
                    rules_data,
                    "Course has confirmed complete coverage and no applicable prerequisite rule.",
                    source_refs=_unique_refs(course["source_ref"]),
                    placement_not_exempted=course_placement_status == "not_exempted",
                )
            )
            continue

        rule = rules[0]
        required_id = rule["required_course_id"]
        if required_id not in courses:
            reason = "Prerequisite points to a course missing from the catalog."
            checks.append(
                _check(
                    course_id,
                    "needs_review",
                    reason,
                    missing_prerequisites=[required_id],
                    source_refs=_unique_refs(course["source_ref"], rule["source_ref"]),
                    unmet_conditions=[
                        _issue(
                            "prerequisite_rule",
                            "unknown",
                            rule["source_ref"],
                            reason,
                        )
                    ],
                )
            )
            continue

        if required_id not in prerequisite_satisfied:
            if required_id in unreviewed_completed:
                reason = "Completed prerequisite record has not been fully reviewed."
                checks.append(
                    _check(
                        course_id,
                        "needs_review",
                        reason,
                        missing_prerequisites=[required_id],
                        source_refs=_unique_refs(
                            rule["source_ref"],
                            courses[required_id]["source_ref"],
                        ),
                        unmet_conditions=[
                            _issue(
                                "course_review",
                                "unknown",
                                courses[required_id]["source_ref"],
                                reason,
                            )
                        ],
                    )
                )
                continue
            _, required_placement_issue = placement_status(
                required_id,
                academic_context,
                rules_data,
            )
            if required_placement_issue is not None:
                checks.append(
                    _check(
                        course_id,
                        "needs_review",
                        required_placement_issue["reason"],
                        missing_prerequisites=[required_id],
                        source_refs=_unique_refs(
                            rule["source_ref"],
                            required_placement_issue["source_ref"],
                        ),
                        unmet_conditions=[required_placement_issue],
                    )
                )
                continue
            reason = f"Missing verified prerequisite: {required_id}."
            checks.append(
                _check(
                    course_id,
                    "ineligible",
                    reason,
                    missing_prerequisites=[required_id],
                    source_refs=_unique_refs(rule["source_ref"]),
                    unmet_conditions=[
                        _issue(
                            "missing_prerequisite",
                            "failed",
                            rule["source_ref"],
                            reason,
                        )
                    ],
                )
            )
            continue

        satisfaction_reason = "Complete prerequisite coverage confirmed. " + (
            f"Verified prerequisite satisfied by placement exemption: {required_id}."
            if required_id in placement_exemptions
            else f"Verified prerequisite completed: {required_id}."
        )
        checks.append(
            _eligible_check(
                course,
                rules_data,
                satisfaction_reason,
                source_refs=_unique_refs(
                    rule["source_ref"],
                    rules_data.placement_source_ref
                    if required_id in placement_exemptions
                    else "",
                ),
                placement_not_exempted=course_placement_status == "not_exempted",
            )
        )

    return checks
