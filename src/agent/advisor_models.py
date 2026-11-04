"""Pydantic schemas used by the Student Advisor tool-calling workflow."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from src.contracts import DecisionStatus, ReviewStatus


CourseID = Annotated[str, Field(pattern=r"^[0-9]{7}$")]


class _StrictAdvisorModel(BaseModel):
    """Reject fields that are not part of an advisor schema."""

    model_config = ConfigDict(extra="forbid")


class EligibilityClaim(_StrictAdvisorModel):
    """One eligibility claim proposed by the LLM for validation."""

    course_id: CourseID
    status: DecisionStatus
    missing_prerequisites: list[CourseID] = Field(default_factory=list)
    source_refs: list[str] = Field(default_factory=list)
    explanation: str = ""


class CourseInformationClaim(_StrictAdvisorModel):
    """One Catalog-backed course-information claim."""

    course_id: CourseID
    name_ar: str
    credits: int | None
    category: str
    review_status: ReviewStatus
    prerequisite_review_status: ReviewStatus
    source_ref: str
    explanation: str = ""


class AdvisorDraft(_StrictAdvisorModel):
    """Structured final draft submitted by the Student Advisor LLM."""

    intent: Literal["eligibility", "course_information", "mixed"]
    eligibility_claims: list[EligibilityClaim] = Field(default_factory=list)
    course_information: list[CourseInformationClaim] = Field(default_factory=list)
    alternative_course_ids: list[CourseID] = Field(default_factory=list)
    proposed_answer: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
        ),
    ]
