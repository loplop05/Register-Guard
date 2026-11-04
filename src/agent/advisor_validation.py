"""Validation of Student Advisor drafts against trusted Core and Catalog data."""

from __future__ import annotations

import json
import re
from typing import cast

from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import ValidationError

from src.agent.advisor_models import AdvisorDraft
from src.agent.freshness import has_fresh_core_context
from src.agent.state import AdvisorState
from src.contracts import AuditReport, Course
from src.core.catalog import CatalogValidationError, load_catalog


_COURSE_ID_IN_TEXT_PATTERN = re.compile(r"(?<!\d)[0-9]{7}(?!\d)")


def _validate_course_payload(raw_course: object) -> Course:
    """Validate a Course payload without changing the shared TypedDict contract."""

    if not isinstance(raw_course, dict):
        raise ValueError("Catalog tool result does not match the Course contract.")

    required_text_fields = (
        "course_id",
        "name_ar",
        "category",
        "source_ref",
    )
    if any(
        not isinstance(raw_course.get(field), str)
        or not raw_course[field].strip()
        for field in required_text_fields
    ):
        raise ValueError("Catalog tool result does not match the Course contract.")

    course_id = raw_course["course_id"]
    if not re.fullmatch(r"[0-9]{7}", course_id):
        raise ValueError("Catalog tool result contains an invalid course ID.")

    credits = raw_course.get("credits")
    if credits is not None and (
        isinstance(credits, bool) or not isinstance(credits, int)
    ):
        raise ValueError("Catalog tool result contains invalid credits.")

    if raw_course.get("review_status") not in {"verified", "needs_review"}:
        raise ValueError("Catalog tool result contains invalid review status.")
    if raw_course.get("prerequisite_review_status") not in {
        "verified",
        "needs_review",
    }:
        raise ValueError(
            "Catalog tool result contains invalid prerequisite review status."
        )
    if "prerequisite_coverage_complete" in raw_course and not isinstance(
        raw_course["prerequisite_coverage_complete"],
        bool,
    ):
        raise ValueError("Catalog tool result contains invalid coverage status.")

    return cast(Course, raw_course)


def build_audit_report_from_state(state: AdvisorState) -> AuditReport:
    """Build an AuditReport view from trusted workflow state fields."""

    return {
        "checks": list(state.get("checks") or []),
        "alternatives": list(state.get("alternatives") or []),
        "retrieved_evidence": list(state.get("retrieved_evidence") or []),
        "answer": state.get("answer", ""),
        "warnings": list(state.get("warnings") or []),
    }


def get_catalog_tool_messages(state: AdvisorState) -> list[ToolMessage]:
    """Return Catalog lookup messages from the current student turn only."""

    messages = state.get("messages") or []
    latest_human_index = max(
        (
            index
            for index, message in enumerate(messages)
            if isinstance(message, HumanMessage)
        ),
        default=-1,
    )
    return [
        message
        for message in messages[latest_human_index + 1:]
        if (
            isinstance(message, ToolMessage)
            and message.name == "lookup_course_details_tool"
        )
    ]


def parse_catalog_tool_results(state: AdvisorState) -> list[Course]:
    """Parse Catalog results and compare every result with current Catalog data."""

    try:
        current_courses, _ = load_catalog()
    except (CatalogValidationError, OSError, ValueError) as exc:
        raise ValueError("Current Catalog data failed validation.") from exc

    results: list[Course] = []
    for message in get_catalog_tool_messages(state):
        raw_course: object = message.content
        if isinstance(raw_course, str):
            try:
                raw_course = json.loads(raw_course)
            except json.JSONDecodeError as exc:
                raise ValueError("Catalog tool result contains invalid JSON.") from exc

        course = _validate_course_payload(raw_course)

        if current_courses.get(course["course_id"]) != course:
            raise ValueError(
                "Catalog tool result is stale or does not match current data."
            )
        results.append(course)
    return results


def validate_eligibility_draft(
    draft: AdvisorDraft,
    report: AuditReport,
    trusted_request_course_ids: set[str] | None = None,
) -> list[str]:
    """Return validation errors for Core-backed eligibility claims."""

    errors: list[str] = []
    if draft.intent not in {"eligibility", "mixed"}:
        errors.append("Eligibility validation requires eligibility or mixed intent.")
    if draft.intent == "eligibility" and draft.course_information:
        errors.append("Eligibility-only draft cannot include course information.")

    checks_by_id = {check["course_id"]: check for check in report["checks"]}
    if not checks_by_id:
        errors.append("Core report has no eligibility checks.")

    claim_ids = [claim.course_id for claim in draft.eligibility_claims]
    if len(claim_ids) != len(set(claim_ids)):
        errors.append("Eligibility draft contains duplicate course claims.")

    expected_ids = set(checks_by_id)
    actual_ids = set(claim_ids)
    missing_claims = expected_ids - actual_ids
    unexpected_claims = actual_ids - expected_ids
    if missing_claims:
        errors.append(
            "Eligibility draft omitted Core checks: "
            + ", ".join(sorted(missing_claims))
            + "."
        )
    if unexpected_claims:
        errors.append(
            "Eligibility draft invented course claims: "
            + ", ".join(sorted(unexpected_claims))
            + "."
        )

    for claim in draft.eligibility_claims:
        check = checks_by_id.get(claim.course_id)
        if check is None:
            continue
        if claim.status != check["status"]:
            errors.append(
                f"Status mismatch for {claim.course_id}: Core status is authoritative."
            )
        if set(claim.missing_prerequisites) != set(check["missing_prerequisites"]):
            errors.append(f"Missing-prerequisite mismatch for {claim.course_id}.")
        unexpected_sources = set(claim.source_refs) - set(check["source_refs"])
        if unexpected_sources:
            errors.append(
                f"Unverified source references for {claim.course_id}."
            )

    expected_alternatives = {
        alternative["course_id"] for alternative in report["alternatives"]
    }
    if len(draft.alternative_course_ids) != len(set(draft.alternative_course_ids)):
        errors.append("Eligibility draft contains duplicate alternatives.")
    unexpected_alternatives = (
        set(draft.alternative_course_ids) - expected_alternatives
    )
    if unexpected_alternatives:
        errors.append("Eligibility draft invented alternatives.")

    allowed_text_ids = expected_ids | expected_alternatives
    allowed_text_ids.update(trusted_request_course_ids or set())
    allowed_text_ids.update(
        prerequisite_id
        for check in report["checks"]
        for prerequisite_id in check["missing_prerequisites"]
    )
    if draft.intent == "mixed":
        allowed_text_ids.update(
            course.course_id for course in draft.course_information
        )

    mentioned_text_ids = set(_COURSE_ID_IN_TEXT_PATTERN.findall(draft.proposed_answer))
    if mentioned_text_ids - allowed_text_ids:
        errors.append("Proposed answer mentioned unverified course IDs.")
    return errors


def validate_course_information_draft(
    draft: AdvisorDraft,
    catalog_results: list[Course],
    expected_course_ids: set[str] | None = None,
) -> list[str]:
    """Return validation errors for Catalog-backed claims."""

    errors: list[str] = []
    if draft.intent not in {"course_information", "mixed"}:
        errors.append(
            "Course information validation requires course_information or mixed intent."
        )
    if draft.intent == "course_information" and (
        draft.eligibility_claims or draft.alternative_course_ids
    ):
        errors.append(
            "Course-information draft cannot include eligibility claims or alternatives."
        )

    catalog_by_id = {course["course_id"]: course for course in catalog_results}
    if not catalog_by_id:
        errors.append("No successful Catalog results are available.")

    claim_ids = [claim.course_id for claim in draft.course_information]
    if len(claim_ids) != len(set(claim_ids)):
        errors.append("Course information draft contains duplicate course claims.")

    expected_ids = expected_course_ids or set(catalog_by_id)
    actual_ids = set(claim_ids)
    if expected_ids - actual_ids:
        errors.append("Course information draft omitted Catalog results.")
    if actual_ids - expected_ids:
        errors.append("Course information draft invented course claims.")

    verified_fields = (
        "name_ar",
        "credits",
        "category",
        "review_status",
        "prerequisite_review_status",
        "source_ref",
    )
    for claim in draft.course_information:
        catalog_course = catalog_by_id.get(claim.course_id)
        if catalog_course is None:
            continue
        claim_data = claim.model_dump()
        for field_name in verified_fields:
            if claim_data[field_name] != catalog_course[field_name]:
                errors.append(
                    f"Catalog field mismatch for {claim.course_id}: {field_name}."
                )

    if draft.intent == "course_information":
        mentioned_text_ids = set(
            _COURSE_ID_IN_TEXT_PATTERN.findall(draft.proposed_answer)
        )
        if mentioned_text_ids - expected_ids:
            errors.append("Proposed answer mentioned unverified course IDs.")
    return errors


def validate_mixed_draft(
    draft: AdvisorDraft,
    report: AuditReport,
    catalog_results: list[Course],
    trusted_request_course_ids: set[str] | None = None,
    expected_course_ids: set[str] | None = None,
) -> list[str]:
    """Validate both Core and Catalog sections of a mixed draft."""

    if draft.intent != "mixed":
        return ["Mixed validation requires mixed intent."]
    return validate_eligibility_draft(
        draft,
        report,
        trusted_request_course_ids,
    ) + validate_course_information_draft(
        draft,
        catalog_results,
        expected_course_ids,
    )


def validate_captured_advisor_draft(state: AdvisorState) -> dict[str, object]:
    """Validate a captured draft against fresh Core and current Catalog data."""

    raw_draft = state.get("advisor_draft")
    if raw_draft is None:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "No captured advisor draft is available.",
        }

    try:
        draft = AdvisorDraft.model_validate(raw_draft)
    except ValidationError:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Stored Advisor draft failed schema validation.",
        }

    if state.get("advisor_intent") != draft.intent:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Advisor draft intent does not match routed intent.",
        }

    requires_core = draft.intent in {"eligibility", "mixed"}
    if requires_core and not has_fresh_core_context(state):
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Eligibility explanation requires a fresh Core result.",
        }

    report = build_audit_report_from_state(state)
    resolved_request = state.get("resolved_request") or {}
    trusted_request_course_ids = {
        *resolved_request.get("completed_course_ids", []),
        *resolved_request.get("desired_course_ids", []),
    }
    catalog_results: list[Course] = []
    expected_catalog_ids = set(state.get("allowed_catalog_course_ids") or [])
    if draft.intent in {"course_information", "mixed"}:
        try:
            catalog_results = parse_catalog_tool_results(state)
        except ValueError as exc:
            return {
                "advisor_status": "error",
                "advisor_draft": None,
                "advisor_error": str(exc),
            }

    if draft.intent == "eligibility":
        validation_errors = validate_eligibility_draft(
            draft,
            report,
            trusted_request_course_ids,
        )
    elif draft.intent == "course_information":
        validation_errors = validate_course_information_draft(
            draft,
            catalog_results,
            expected_catalog_ids,
        )
    else:
        validation_errors = validate_mixed_draft(
            draft,
            report,
            catalog_results,
            trusted_request_course_ids,
            expected_catalog_ids,
        )

    if validation_errors:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": " ".join(validation_errors),
        }

    operation_outcomes = list(state.get("course_operation_outcomes") or [])
    for outcome in operation_outcomes:
        if outcome.get("operation") == "course_information":
            outcome["status"] = "ready"
    return {
        "advisor_status": "ready",
        "advisor_draft": draft.model_dump(mode="json"),
        "advisor_error": None,
        "course_operation_outcomes": operation_outcomes,
    }
