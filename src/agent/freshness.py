"""Stable fingerprints and freshness checks for cached Core results."""

import hashlib
import json
from collections.abc import Mapping

from src.agent.state import AdvisorState
from src.contracts import AuditRequest, Course, Prerequisite
from src.core.academic_rules import AcademicRules, load_academic_rules


def _canonicalize_mapping(value: Mapping[str, object]) -> dict[str, object]:
    """Return a recursively ordered copy suitable for stable JSON output."""

    return {
        key: _canonicalize_value(value[key])
        for key in sorted(value)
    }


def _canonicalize_value(value: object) -> object:
    """Copy nested JSON-compatible values without mutating their source."""

    if isinstance(value, Mapping):
        return _canonicalize_mapping(value)
    if isinstance(value, list):
        return [_canonicalize_value(item) for item in value]
    return value


def build_request_fingerprint(request: AuditRequest) -> str:
    """Return a stable fingerprint for inputs that can affect Core results."""

    canonical_request: dict[str, object] = {
        "completed_course_ids": sorted(set(request["completed_course_ids"])),
        "desired_course_ids": sorted(set(request["desired_course_ids"])),
    }

    academic_context = request.get("academic_context")
    if academic_context:
        canonical_context = _canonicalize_mapping(academic_context)
        exempted_course_ids = canonical_context.get("exempted_course_ids")
        if isinstance(exempted_course_ids, list):
            canonical_context["exempted_course_ids"] = sorted(
                set(exempted_course_ids)
            )
        canonical_request["academic_context"] = canonical_context

    serialized_request = json.dumps(
        canonical_request,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized_request.encode("utf-8")).hexdigest()


def _canonicalize_academic_rules(
    academic_rules: AcademicRules,
) -> dict[str, object]:
    """Return the executable academic-rule fields used by the current Core."""

    return {
        "credit_approval_course_ids": sorted(
            academic_rules.credit_approval_course_ids
        ),
        "minimum_completed_passed_credit_hours": (
            academic_rules.minimum_completed_passed_credit_hours
        ),
        "department_approval_required": (
            academic_rules.department_approval_required
        ),
        "credit_approval_source_ref": (
            academic_rules.credit_approval_source_ref
        ),
        "final_semester_course_ids": sorted(
            academic_rules.final_semester_course_ids
        ),
        "final_semester_source_refs": dict(
            sorted(academic_rules.final_semester_source_refs.items())
        ),
    }


def build_catalog_fingerprint(
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    *,
    academic_rules: AcademicRules | None = None,
) -> str:
    """Return a stable fingerprint for current Core catalog and rule inputs."""

    rules_data = academic_rules or load_academic_rules()
    canonical_catalog = {
        "courses": [
            _canonicalize_mapping(courses[course_id])
            for course_id in sorted(courses)
        ],
        "prerequisites": [
            _canonicalize_mapping(rule)
            for rule in sorted(
                prerequisites,
                key=lambda rule: (
                    rule["course_id"],
                    rule["required_course_id"],
                    rule["review_status"],
                    rule["source_ref"],
                ),
            )
        ],
        "academic_rules": _canonicalize_academic_rules(rules_data),
    }
    serialized_catalog = json.dumps(
        canonical_catalog,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized_catalog.encode("utf-8")).hexdigest()


def is_core_result_fresh(state: AdvisorState) -> bool:
    """Return whether the cached Core result matches current trusted inputs."""

    request_fingerprint = state.get("request_fingerprint")
    catalog_fingerprint = state.get("catalog_fingerprint")

    return (
        state.get("core_status") == "ready"
        and request_fingerprint is not None
        and catalog_fingerprint is not None
        and state.get("checks") is not None
        and state.get("alternatives") is not None
        and request_fingerprint == state.get("core_request_fingerprint")
        and catalog_fingerprint == state.get("core_catalog_fingerprint")
    )


def has_fresh_core_context(state: AdvisorState) -> bool:
    """Return whether Advisor explanations may reuse current Core results."""

    return is_core_result_fresh(state)
