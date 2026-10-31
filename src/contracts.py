"""Shared data contracts for RegisterGuard.

These names and status values are part of the integration boundary between the
core logic, agent, retrieval, UI, and tests. Keep course IDs as strings so
leading zeroes are never lost. Unknown values must stay explicit; do not use
made-up numbers or blank fields as approval.
"""

from typing import Literal, TypedDict

ReviewStatus = Literal["verified", "needs_review"]
DecisionStatus = Literal[
    "eligible",
    "ineligible",
    "already_completed",
    "needs_review",
]


class Course(TypedDict):
    course_id: str
    name_ar: str
    credits: int | None
    category: str
    review_status: ReviewStatus
    prerequisite_review_status: ReviewStatus
    source_ref: str


class Prerequisite(TypedDict):
    course_id: str
    required_course_id: str
    review_status: ReviewStatus
    source_ref: str


class AuditRequest(TypedDict):
    completed_course_ids: list[str]
    desired_course_ids: list[str]
    message: str


class CourseCheck(TypedDict):
    course_id: str
    status: DecisionStatus
    missing_prerequisites: list[str]
    source_refs: list[str]
    reason: str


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
