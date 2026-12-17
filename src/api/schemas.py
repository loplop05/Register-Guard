"""Public request and response models for the web API."""

import re
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StrictStr,
    field_validator,
    model_validator,
)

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


AdvisorCourseID = Annotated[StrictStr, Field(pattern=r"^[0-9]{7}$")]


class AdvisorAcademicFacts(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    completed_passed_credit_hours: int | None = Field(default=None, ge=0, le=300)
    department_approvals: dict[AdvisorCourseID, Literal["yes", "no", "unknown"]] = Field(default_factory=dict, max_length=61)
    is_final_semester: Literal["yes", "no", "unknown"] | None = None
    placement_exam_scores: dict[Literal["computer", "arabic", "english"], Annotated[int, Field(ge=0, le=100)] | None] = Field(default_factory=dict)
    exempted_course_ids: list[AdvisorCourseID] = Field(default_factory=list, max_length=61)


class AdvisorStudentPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    completed_course_ids: list[AdvisorCourseID] = Field(max_length=61)
    desired_course_ids: list[AdvisorCourseID] = Field(max_length=61)
    academic_context: AdvisorAcademicFacts | None = None

    @model_validator(mode="after")
    def require_distinct_selections(self):
        ids = self.completed_course_ids + self.desired_course_ids
        if len(ids) != len(set(ids)):
            raise ValueError("Course selections must be distinct.")
        return self


class AdvisorMessageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = Field(default=None, pattern=r"^[0-9a-f]{32}$")
    course_context: "CourseContextInput | None" = None
    student_plan: AdvisorStudentPlan | None = None


class CourseContextInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    # Format and Catalog membership are checked at runtime so invalid references
    # can receive a safe clarification instead of being treated as a selection.
    course_id: StrictStr = Field(max_length=32)


class ApprovedSourceCitation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    course_id: StrictStr = Field(min_length=7, max_length=7, pattern=r"^[0-9]{7}$")
    source_id: StrictStr = Field(min_length=1, max_length=160)
    source_title: StrictStr = Field(min_length=1, max_length=240)
    source_classification: StrictStr = Field(min_length=1, max_length=80)
    document_version: StrictStr = Field(min_length=1, max_length=80)
    section: StrictStr = Field(min_length=1, max_length=160)
    page: StrictInt = Field(gt=0, le=10000)
    excerpt: StrictStr = Field(min_length=1, max_length=1200)
    url: StrictStr | None = Field(default=None, max_length=2048)

    @field_validator("url")
    @classmethod
    def validate_approved_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            parsed = urlsplit(value)
            hostname = parsed.hostname
            _ = parsed.port  # Accessing the port rejects malformed port syntax.
        except ValueError as exc:
            raise ValueError("Citation URL must be a valid HTTPS URL.") from exc
        if (
            any(ord(char) <= 0x20 or ord(char) == 0x7f for char in value)
            or parsed.scheme != "https"
            or not hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError("Citation URL must be credential-free HTTPS.")
        return value


class ApprovedSourcesBundle(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal["approved"]
    course_id: StrictStr = Field(min_length=7, max_length=7, pattern=r"^[0-9]{7}$")
    release_approved: Literal[True]
    source_use_authorized: Literal[True]
    independent_academic_review_approved: Literal[True]
    citations: list[ApprovedSourceCitation] = Field(min_length=1, max_length=10)

    @model_validator(mode="after")
    def citations_match_course(self) -> "ApprovedSourcesBundle":
        if any(citation.course_id != self.course_id for citation in self.citations):
            raise ValueError("Citation course IDs must match the approved bundle.")
        return self


_ACADEMIC_PRIVATE = re.compile(r"[a-f0-9]{64}|file://|(?:^|\s)(?:[a-z]:[\\/]|/[^\s/]+/|\\\\)", re.I)


class AcademicSection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    text: StrictStr = Field(min_length=1, max_length=1600)
    language: Literal["ar", "en"]
    references: list[StrictInt] = Field(min_length=1, max_length=10)

    @field_validator("text")
    @classmethod
    def safe_text(cls, text: str) -> str:
        if not text.strip() or _ACADEMIC_PRIVATE.search(text):
            raise ValueError("Invalid academic section")
        return text


class LocalPilotReference(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    section: Literal["Course description", "Learning outcomes", "وصف المقرر", "مخرجات التعلم"]
    active_page: StrictInt = Field(ge=1, le=999)
    recorded_original_page: StrictInt | None = Field(default=None, ge=1, le=999)
    recorded_original_pages: list[StrictInt] | None = Field(default=None, min_length=2, max_length=10)

    @model_validator(mode="after")
    def validate_page_mapping(self) -> "LocalPilotReference":
        if (self.recorded_original_page is None) == (self.recorded_original_pages is None):
            raise ValueError("Supply one recorded original page mapping")
        pages = self.recorded_original_pages
        if pages is not None and (pages != sorted(set(pages)) or not all(1 <= page <= 999 for page in pages)):
            raise ValueError("Invalid original pages")
        return self


class AcademicPresentation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scope: Literal["local_pilot", "released"]
    course_id: StrictStr = Field(pattern=r"^[0-9]{7}$")
    course_title: StrictStr = Field(min_length=1, max_length=192)
    operation: Literal["overview", "topics", "outcomes", "focused"]
    language: Literal["ar", "en"]
    coverage: Literal["full", "partial"]
    sections: list[AcademicSection] = Field(min_length=1, max_length=16)
    pilot_references: list[LocalPilotReference] = Field(max_length=16)


class AdvisorMessageResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conversation_id: str
    kind: Literal["answer", "clarification", "review", "unsupported"]
    text: str
    approved_sources: ApprovedSourcesBundle | None = None
    academic: AcademicPresentation | None = None

    @model_validator(mode="after")
    def validate_academic_scope(self) -> "AdvisorMessageResponse":
        if self.academic is None:
            return self
        academic = self.academic
        if self.kind != "answer" or _ACADEMIC_PRIVATE.search(academic.course_title):
            raise ValueError("Academic presentation requires a valid answer")
        if academic.scope == "local_pilot":
            if self.approved_sources is not None:
                raise ValueError("Pilot content cannot be published")
            count = len(academic.pilot_references)
        else:
            if (academic.pilot_references or self.approved_sources is None
                    or self.approved_sources.course_id != academic.course_id):
                raise ValueError("Released content requires matching approved sources")
            count = len(self.approved_sources.citations)
        if any(
            len(set(section.references)) != len(section.references)
            or any(number < 1 or number > count for number in section.references)
            for section in academic.sections
        ):
            raise ValueError("Invalid academic evidence reference")
        if academic.coverage == "full" and any(section.language != academic.language for section in academic.sections):
            raise ValueError("Mixed language coverage must be partial")
        return self


class AdvisorResetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conversation_id: str = Field(pattern=r"^[0-9a-f]{32}$")
