"""LangGraph shared state for the RegisterGuard multi-agent workflow.

Holds progressive results across Course Intake, Evidence, and Student Advisor
agents. Eligibility and alternatives remain owned by src.core.
"""

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages

from src.contracts import (
    Alternative,
    AuditRequest,
    Course,
    CourseCheck,
    Prerequisite,
    SearchHit,
)


class AdvisorState(TypedDict, total=False):
    """Shared state for the RegisterGuard multi-agent workflow.

    Reducers:
        - messages: Uses add_messages to merge conversation messages.
        - warnings: Has no reducer, so nodes must return the complete
          accumulated list when updating it.
    """

    # Course Intake: original request and normalized request.
    request: AuditRequest
    resolved_request: AuditRequest | None
    intake_status: Literal[
        "running",
        "ready",
        "needs_clarification",
        "error",
    ]
    active_request_messages: list[str]
    intake_boundary: Literal[
        "new_request",
        "clarification",
        "uncertain",
    ] | None

    # Future request-understanding candidates and per-course operation tracking.
    # These values are untrusted until deterministic Intake validation resolves
    # their course references and request boundaries.
    requested_course_operations: list[dict[str, object]]
    course_operation_outcomes: list[dict[str, object]]
    resolved_course_operations: list[dict[str, object]]
    allowed_catalog_course_ids: list[str]
    request_understanding_status: Literal[
        "not_run",
        "ready",
        "needs_clarification",
        "out_of_scope",
        "error",
    ]
    request_understanding_error: str | None
    request_understanding_candidate: dict[str, object] | None

    # Catalog data used by the deterministic Core.
    courses: dict[str, Course]
    prerequisites: list[Prerequisite]

    # Core-generated eligibility decisions.
    core_status: Literal["not_run", "ready", "error"]
    request_fingerprint: str | None
    core_request_fingerprint: str | None
    catalog_fingerprint: str | None
    core_catalog_fingerprint: str | None
    checks: list[CourseCheck]
    alternatives: list[Alternative]

    # Evidence Agent outputs.
    retrieved_evidence: list[SearchHit]
    evidence_summary: str

    # Clarification handling.
    needs_clarification: bool
    clarification_question: str | None

    # Shared conversation history.
    messages: Annotated[list[AnyMessage], add_messages]

    # Student Advisor outputs.
    advisor_intent: Literal[
        "eligibility",
        "course_information",
        "mixed",
        "out_of_scope",
    ] | None

    advisor_status: Literal[
        "not_run",
        "running",
        "ready",
        "error",
    ]
    advisor_tool_call_count: int
    advisor_error: str | None
    advisor_draft: dict[str, object] | None
    answer: str
    warnings: list[str]
