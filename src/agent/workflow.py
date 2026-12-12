"""Agent-facing orchestration around the deterministic RegisterGuard Core."""

from __future__ import annotations

from src.agent.core_adapter import (
    _build_core_report,
    _error_report,
    run_advisor,
    run_core_for_ready_intake,
)


def route_after_intake_extraction(state) -> str:
    """Run Core only for a complete, successfully resolved Intake request."""

    if (
        state.get("intake_status") == "ready"
        and state.get("resolved_request") is not None
    ):
        return "core"
    return "stop"


def build_advisor_graph(*, checkpointer=None, knowledge=None, review_candidate=None):
    """Compatibility facade for the full Graph assembly."""

    from src.agent.graph import build_advisor_graph as _build_advisor_graph

    return _build_advisor_graph(
        checkpointer=checkpointer, knowledge=knowledge, review_candidate=review_candidate
    )
