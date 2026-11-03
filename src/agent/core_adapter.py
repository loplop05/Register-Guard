"""Adapter between Agent state/contracts and the deterministic Core."""

from src.agent.freshness import (
    build_catalog_fingerprint,
    build_request_fingerprint,
    is_core_result_fresh,
)
from src.agent.state import AdvisorState
from src.contracts import AuditReport, AuditRequest, Course, Prerequisite
from src.core.academic_rules import (
    AcademicRules,
    AcademicRulesValidationError,
    load_academic_rules,
)
from src.core.alternatives import find_alternatives
from src.core.catalog import CatalogValidationError, load_catalog
from src.core.checker import check_eligibility


def _error_report(message: str) -> AuditReport:
    """Return a fail-closed report when the Core cannot produce a result."""

    return {
        "checks": [],
        "alternatives": [],
        "retrieved_evidence": [],
        "answer": "تعذر حساب حالة المواد من بيانات Core الحالية.",
        "warnings": [message],
    }


def _build_core_report(
    request: AuditRequest,
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    academic_rules: AcademicRules | None = None,
) -> AuditReport:
    """Build a report with one consistent academic-rules snapshot."""

    rules_data = academic_rules or load_academic_rules()
    academic_context = request.get("academic_context")
    checks = check_eligibility(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=academic_context,
        academic_rules=rules_data,
    )
    alternatives = find_alternatives(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=academic_context,
        academic_rules=rules_data,
    )
    return {
        "checks": checks,
        "alternatives": alternatives,
        "retrieved_evidence": [],
        "answer": "تم حساب النتائج من Core الحتمي فقط.",
        "warnings": [
            "لم يتم ربط RAG بعد؛ قائمة الأدلة المسترجعة فارغة.",
        ],
    }


def run_advisor(request: AuditRequest) -> AuditReport:
    """Run deterministic Core checks for one Intake request."""

    try:
        courses, prerequisites = load_catalog()
        academic_rules = load_academic_rules()
        return _build_core_report(
            request,
            courses,
            prerequisites,
            academic_rules,
        )
    except CatalogValidationError:
        return _error_report("Core catalog validation failed.")
    except AcademicRulesValidationError:
        return _error_report("Core academic rules validation failed.")
    except Exception:
        return _error_report("Core execution failed safely.")


def _failed_core_state(state: AdvisorState, warning: str) -> dict:
    """Return a fail-closed state update without stale Core results."""

    warnings = [*(state.get("warnings") or []), warning]
    return {
        "core_status": "error",
        "request_fingerprint": None,
        "core_request_fingerprint": None,
        "catalog_fingerprint": None,
        "core_catalog_fingerprint": None,
        "checks": [],
        "alternatives": [],
        "retrieved_evidence": [],
        "answer": "تعذر حساب حالة المواد من بيانات Core الحالية.",
        "warnings": warnings,
    }


def run_core_for_ready_intake(state: AdvisorState) -> dict:
    """Run or safely reuse Core results for one complete Intake request."""

    if state.get("intake_status") != "ready":
        return {
            "core_status": "not_run",
            "request_fingerprint": None,
            "core_request_fingerprint": None,
            "catalog_fingerprint": None,
            "core_catalog_fingerprint": None,
            "checks": [],
            "alternatives": [],
            "retrieved_evidence": [],
            "answer": "",
        }

    request = state.get("resolved_request")
    if request is None:
        return _failed_core_state(
            state,
            "Core skipped because the ready Intake request was unavailable.",
        )

    try:
        request_fingerprint = build_request_fingerprint(request)
        courses, prerequisites = load_catalog()
        academic_rules = load_academic_rules()
        catalog_fingerprint = build_catalog_fingerprint(
            courses,
            prerequisites,
            academic_rules=academic_rules,
        )

        freshness_state: AdvisorState = {
            **state,
            "request_fingerprint": request_fingerprint,
            "catalog_fingerprint": catalog_fingerprint,
        }
        if is_core_result_fresh(freshness_state):
            operation_outcomes = list(
                state.get("course_operation_outcomes") or []
            )
            for outcome in operation_outcomes:
                if outcome.get("operation") == "eligibility":
                    outcome["status"] = "ready"
            return {
                "core_status": "ready",
                "request_fingerprint": request_fingerprint,
                "core_request_fingerprint": state.get(
                    "core_request_fingerprint"
                ),
                "catalog_fingerprint": catalog_fingerprint,
                "core_catalog_fingerprint": state.get(
                    "core_catalog_fingerprint"
                ),
                "checks": list(state.get("checks") or []),
                "alternatives": list(state.get("alternatives") or []),
                "retrieved_evidence": list(
                    state.get("retrieved_evidence") or []
                ),
                "answer": state.get("answer", ""),
                "warnings": list(state.get("warnings") or []),
                "course_operation_outcomes": operation_outcomes,
            }

        report = _build_core_report(
            request,
            courses,
            prerequisites,
            academic_rules,
        )
    except CatalogValidationError:
        return _failed_core_state(state, "Core catalog validation failed.")
    except AcademicRulesValidationError:
        return _failed_core_state(
            state,
            "Core academic rules validation failed.",
        )
    except Exception:
        return _failed_core_state(state, "Core execution failed safely.")

    warnings = [*(state.get("warnings") or []), *report["warnings"]]
    operation_outcomes = list(state.get("course_operation_outcomes") or [])
    desired_ids = set(request["desired_course_ids"])
    for outcome in operation_outcomes:
        if (
            outcome.get("operation") == "eligibility"
            and outcome.get("canonical_course_id") in desired_ids
        ):
            outcome["status"] = "ready"
    return {
        "core_status": "ready",
        "request_fingerprint": request_fingerprint,
        "core_request_fingerprint": request_fingerprint,
        "catalog_fingerprint": catalog_fingerprint,
        "core_catalog_fingerprint": catalog_fingerprint,
        "checks": report["checks"],
        "alternatives": report["alternatives"],
        "retrieved_evidence": report["retrieved_evidence"],
        "answer": report["answer"],
        "warnings": warnings,
        "course_operation_outcomes": operation_outcomes,
    }
