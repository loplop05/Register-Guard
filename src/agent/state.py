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
    intake_status: Literal["ready", "needs_clarification", "error"]

    # Catalog data used by the deterministic Core.
    courses: dict[str, Course]
    prerequisites: list[Prerequisite]

    # Core-generated eligibility decisions.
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

    answer: str
    warnings: list[str]
