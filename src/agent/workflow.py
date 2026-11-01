"""Agent-facing orchestration around the deterministic RegisterGuard Core."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.contracts import AuditReport, AuditRequest
from src.core.alternatives import find_alternatives
from src.core.catalog import CatalogValidationError, load_catalog
from src.core.checker import check_eligibility

if TYPE_CHECKING:
    from src.agent.state import AdvisorState


def _error_report(message: str) -> AuditReport:
    """Return a fail-closed report when the Core cannot produce a result."""

    return {
        "checks": [],
        "alternatives": [],
        "retrieved_evidence": [],
        "answer": "تعذر حساب حالة المواد من بيانات Core الحالية.",
        "warnings": [message],
    }


def run_advisor(request: AuditRequest) -> AuditReport:
    """Run deterministic eligibility checks for one Intake request.

    This adapter coordinates existing Core functions only. It does not use an
    LLM, retrieve evidence, or change any Core decision.
    """

    try:
        courses, prerequisites = load_catalog()
        checks = check_eligibility(
            request["completed_course_ids"],
            request["desired_course_ids"],
            courses,
            prerequisites,
        )
        alternatives = find_alternatives(
            request["completed_course_ids"],
            request["desired_course_ids"],
            courses,
            prerequisites,
        )
    except CatalogValidationError as exc:
        return _error_report(f"Core catalog validation failed: {exc}")
    except Exception as exc:
        return _error_report(
            f"Core execution failed: {type(exc).__name__}: {exc}"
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


def run_core_for_ready_intake(state: AdvisorState) -> dict:
    """Run the Core only when Intake produced a complete request."""

    if state.get("intake_status") != "ready":
        return {}

    request = state.get("resolved_request")
    if request is None:
        return {}

    report = run_advisor(request)
    warnings = [*(state.get("warnings") or []), *report["warnings"]]
    return {
        "checks": report["checks"],
        "alternatives": report["alternatives"],
        "retrieved_evidence": report["retrieved_evidence"],
        "answer": report["answer"],
        "warnings": warnings,
    }


def build_advisor_graph():
    """Build one LangGraph workflow from Intake through deterministic Core."""

    # Keep LangGraph and the LLM runtime optional for deterministic callers.
    # ``run_advisor`` must work in the basic Core environment and in the UI
    # fallback even when the optional Agent dependencies are not installed.
    from langgraph.graph import END, START, StateGraph
    from langgraph.prebuilt import ToolNode

    from src.agent.intake import (
        call_intake_model,
        extract_intake_data,
        handle_intake_tool_error,
        handle_tool_call_limit,
        normalize_course_ids_tool,
        route_after_agent,
    )
    from src.agent.state import AdvisorState

    builder = StateGraph(AdvisorState)
    builder.add_node("agent", call_intake_model)
    builder.add_node(
        "tools",
        ToolNode(
            [normalize_course_ids_tool],
            handle_tool_errors=handle_intake_tool_error,
        ),
    )
    builder.add_node("extract", extract_intake_data)
    builder.add_node("tool_limit_error", handle_tool_call_limit)
    builder.add_node("core", run_core_for_ready_intake)

    builder.add_edge(START, "agent")
    builder.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "extract": "extract",
            "tool_limit_error": "tool_limit_error",
        },
    )
    builder.add_edge("tools", "agent")
    builder.add_edge("extract", "core")
    builder.add_edge("core", END)
    builder.add_edge("tool_limit_error", END)
    return builder.compile()
