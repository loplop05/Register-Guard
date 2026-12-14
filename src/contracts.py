"""Shared data contracts for RegisterGuard.

These names and status values are part of the integration boundary between the
core logic, agent, retrieval, UI, and tests. Keep course IDs as strings so
leading zeroes are never lost. Unknown values must stay explicit; do not use
made-up numbers or blank fields as approval.
"""

from typing import Literal, NotRequired, TypedDict

ReviewStatus = Literal["verified", "needs_review"]
EnglishNameClassification = Literal[
    "source_english_title_unverified",
    "project_translation",
    "project_descriptor",
    "project_reviewed_label",
]
TriState = Literal["yes", "no", "unknown"]
DecisionStatus = Literal[
    "eligible",
    "ineligible",
    "already_completed",
    "needs_review",
]
ConditionCode = Literal[
    "academic_context",
    "invalid_course_id",
    "unknown_course",
    "course_review",
    "prerequisite_coverage",
    "prerequisite_rule",
    "missing_prerequisite",
    "completed_passed_credit_hours",
    "department_approval",
    "final_semester",
    "placement_exam_score",
    "placement_exam_exemption",
    "major_elective_limit",
]
ConditionStatus = Literal["failed", "unknown"]


class Course(TypedDict):
    course_id: str
    name_ar: str
    # Display-only English metadata; the Core never uses it for rule decisions.
    name_en: NotRequired[str]
    name_en_classification: NotRequired[EnglishNameClassification]
    credits: int | None
    category: str
    review_status: ReviewStatus
    prerequisite_review_status: ReviewStatus
    # Optional for older callers. The Core treats a missing value as False,
    # so compatibility never weakens the fail-closed eligibility rule.
    prerequisite_coverage_complete: NotRequired[bool]
    source_ref: str


class Prerequisite(TypedDict):
    course_id: str
    required_course_id: str
    review_status: ReviewStatus
    source_ref: str


class AcademicContext(TypedDict, total=False):
    """Student-reported academic facts used only by the Core.

    Missing values remain unknown. A value of ``"no"`` is different from an
    omitted value or ``"unknown"`` and may produce a deterministic failure.
    """

    completed_passed_credit_hours: int | None
    department_approvals: dict[str, TriState]
    is_final_semester: TriState
    # Exam keys currently supported by reviewed rules: computer, arabic,
    # english. Scores and an explicit exemption list must agree when both are
    # provided. Exemptions satisfy prerequisites but never add passed hours.
    placement_exam_scores: dict[str, int | None]
    exempted_course_ids: list[str]
    target_credit_hours: int | None
    study_level: str | None


class AuditRequest(TypedDict):
    completed_course_ids: list[str]
    desired_course_ids: list[str]
    message: str
    academic_context: NotRequired[AcademicContext]


class ConditionIssue(TypedDict):
    code: ConditionCode
    status: ConditionStatus
    source_ref: str
    reason: str


class CourseCheck(TypedDict):
    course_id: str
    status: DecisionStatus
    missing_prerequisites: list[str]
    source_refs: list[str]
    reason: str
    unmet_conditions: NotRequired[list[ConditionIssue]]


class Alternative(TypedDict):
    course_id: str
    reason: str
    source_refs: list[str]


class SearchHit(TypedDict):
    course_id: str
    text: str
    source_ref: str
    score: float


class AuditReport(TypedDict):
    checks: list[CourseCheck]
    alternatives: list[Alternative]
    retrieved_evidence: list[SearchHit]
    answer: str
    warnings: list[str]
