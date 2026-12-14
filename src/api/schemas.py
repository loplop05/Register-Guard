"""Public request and response models for the web API."""

from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from src.contracts import DecisionStatus, EnglishNameClassification


class AcademicContextInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    completed_passed_credit_hours: int | None = Field(default=None, ge=0, le=300)
    department_approvals: dict[str, Literal["yes", "no", "unknown"]] = Field(
        default_factory=dict
    )
    is_final_semester: Literal["yes", "no", "unknown"] | None = None
    placement_exam_scores: dict[str, int | None] = Field(default_factory=dict)
    exempted_course_ids: list[str] = Field(default_factory=list, max_length=61)
    target_credit_hours: int | None = Field(default=None, ge=0, le=300)
    study_level: str | None = Field(default=None, min_length=1, max_length=80)


class EligibilityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    completed_course_ids: list[str] = Field(
        default_factory=list,
        max_length=61,
        validation_alias=AliasChoices("completed_course_ids", "completed"),
    )
    desired_course_ids: list[str] = Field(
        min_length=1,
        max_length=61,
        validation_alias=AliasChoices("desired_course_ids", "desired"),
    )
    message: str = Field(default="", max_length=500)
    academic_context: AcademicContextInput | None = None


class CourseRecord(BaseModel):
    course_id: str
    name_ar: str
    name_en: str | None = None
    name_en_classification: EnglishNameClassification | None = None
    credits: int | None
    category: str
    review_status: Literal["verified", "needs_review"]
    prerequisite_review_status: Literal["verified", "needs_review"]
    prerequisite_coverage_complete: bool
    prerequisite_ids: list[str]


class CourseCheckRecord(BaseModel):
    course_id: str
    status: DecisionStatus
    reason: str
    missing_prerequisites: list[str]
    unmet_conditions: list[dict[str, str]]


class AlternativeRecord(BaseModel):
    course_id: str
    reason: str


class CatalogResponse(BaseModel):
    courses: list[CourseRecord]
    catalog_count: int
    data_source: Literal["project_reviewed_pilot"] = "project_reviewed_pilot"
    advisory_notice: str


class EligibilityResponse(BaseModel):
    checks: list[CourseCheckRecord]
    alternatives: list[AlternativeRecord]
    data_source: Literal["project_reviewed_pilot"] = "project_reviewed_pilot"
    advisory_notice: str


class AdvisorMessageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = Field(default=None, pattern=r"^[0-9a-f]{32}$")


class AdvisorMessageResponse(BaseModel):
    conversation_id: str
    kind: Literal["answer", "clarification", "review"]
    text: str


class AdvisorResetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conversation_id: str = Field(pattern=r"^[0-9a-f]{32}$")
