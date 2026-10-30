"""LangGraph shared state for the RegisterGuard multi-agent workflow.

Holds progressive results across Course Intake, Evidence, and Student Advisor
agents. Eligibility and alternatives remain owned by ``src.core``; this module
only types the graph state.
"""

from typing import TypedDict

from src.contracts import (
    Alternative,
    AuditRequest,
    Course,
    CourseCheck,
    Prerequisite,
    SearchHit,
)


class AdvisorState(TypedDict, total=False):
    """Shared LangGraph state. All keys optional so nodes fill them in order.

    Note on reducers:
        No reducers are configured on this state. When a node updates ``warnings``,
        it must return the complete list including existing warnings and the new ones;
        otherwise, previous warnings will be overwritten.
    """

    # Course Intake: original UI/API payload, then normalized IDs/message.
    request: AuditRequest
    resolved_request: AuditRequest

    # Catalog snapshot used by deterministic core tools in later nodes.
    courses: dict[str, Course]
    prerequisites: list[Prerequisite]

    # Core-authored decisions (never invented by an LLM).
    checks: list[CourseCheck]
    alternatives: list[Alternative]

    # Evidence Agent outputs.
    retrieved_evidence: list[SearchHit]
    evidence_summary: str

    # Intake/advisor clarification loop.
    needs_clarification: bool
    clarification_question: str

    # Student Advisor final Arabic explanation and accumulated notices.
    answer: str
    warnings: list[str]
