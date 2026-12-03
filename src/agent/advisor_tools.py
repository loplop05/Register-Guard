"""Read-only tools used by the Student Advisor LLM."""

from typing import Annotated, Literal

from langchain_core.tools import tool
from pydantic import Field

from src.agent.advisor_models import (
    AdvisorDraft,
    CourseID,
    CourseInformationClaim,
    EligibilityClaim,
)
from src.contracts import Course
from src.core.catalog import load_catalog


def find_course_in_catalog(
    course_id: str,
    courses: dict[str, Course],
) -> Course:
    """Return one catalog course or fail safely for an unknown ID."""

    course = courses.get(course_id)
    if course is None:
        raise ValueError(
            f"Course {course_id!r} is not present in the catalog."
        )
    return course


@tool
def lookup_course_details_tool(
    course_id: Annotated[str, Field(pattern=r"^[0-9]{7}$")],
) -> Course:
    """Return verified catalog details for one exact canonical course ID."""

    courses, _ = load_catalog()
    return find_course_in_catalog(course_id, courses)


@tool(args_schema=AdvisorDraft)
def submit_advisor_answer_tool(
    intent: Literal["eligibility", "course_information", "mixed"],
    proposed_answer: str,
    eligibility_claims: list[EligibilityClaim] | None = None,
    course_information: list[CourseInformationClaim] | None = None,
    alternative_course_ids: list[CourseID] | None = None,
) -> dict[str, object]:
    """Capture a structured proposal for later deterministic validation."""

    draft = AdvisorDraft(
        intent=intent,
        eligibility_claims=eligibility_claims or [],
        course_information=course_information or [],
        alternative_course_ids=alternative_course_ids or [],
        proposed_answer=proposed_answer,
    )
    return draft.model_dump(mode="json")
