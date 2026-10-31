"""Streamlit entry point for RegisterGuard.

The app keeps eligibility decisions in ``src/core``. The agent and UI
components are optional during incremental development and are called only
through their agreed exported functions when they become available.
"""

from __future__ import annotations

from typing import Any

from src.contracts import AuditReport, AuditRequest, Course, Prerequisite
from src.core.alternatives import find_alternatives
from src.core.catalog import CatalogValidationError, load_catalog
from src.core.checker import check_eligibility

DISCLAIMER = (
    "بحسب القواعد التي تمّت مراجعتها في النسخة الحالية فقط؛ لا يؤكد توفر "
    "الشعب ولا يُعد قرار تسجيل رسميًا."
)


def _core_report(
    request: AuditRequest,
    courses: dict[str, Course],
    prerequisites: list[Prerequisite],
    warnings: list[str] | None = None,
) -> AuditReport:
    """Build a report using deterministic core logic only."""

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
    return {
        "checks": checks,
        "alternatives": alternatives,
        "retrieved_evidence": [],
        "answer": "Eligibility was computed from the reviewed deterministic catalog.",
        "warnings": [*(warnings or []), DISCLAIMER],
    }


def _run_optional_advisor(
    request: AuditRequest,
    fallback: AuditReport,
) -> AuditReport:
    """Use Abdullah's advisor when present, otherwise retain the core result."""

    try:
        from src.agent.workflow import run_advisor
    except (ImportError, AttributeError):
        return fallback

    try:
        agent_report = run_advisor(request)
    except Exception as exc:  # pragma: no cover - depends on optional runtime
        fallback["warnings"].append(
            f"Advisor unavailable; deterministic core result shown ({exc})."
        )
        return fallback

    # The optional agent may explain the result, but it cannot replace the
    # deterministic checks or alternatives produced by the core.
    if not isinstance(agent_report, dict):
        fallback["warnings"].append(
            "Advisor returned an invalid report; deterministic core result shown."
        )
        return fallback

    answer = agent_report.get("answer")
    if isinstance(answer, str) and answer.strip():
        fallback["answer"] = answer
    fallback["warnings"].append(
        "Advisor text is informational only; eligibility and alternatives come from the deterministic core."
    )
    return fallback


def _render_fallback(report: AuditReport, st: Any) -> None:
    """Render a small fallback report until Mohammad's renderer is available."""

    st.subheader("Course checks")
    for check in report["checks"]:
        st.write(f"**{check['course_id']} — {check['status']}**")
        st.write(check["reason"])
        if check["missing_prerequisites"]:
            st.write(
                "Missing prerequisites: "
                + ", ".join(check["missing_prerequisites"])
            )
        if check["source_refs"]:
            st.caption("Sources: " + ", ".join(check["source_refs"]))

    if report["alternatives"]:
        st.subheader("Deterministic alternatives")
        for alternative in report["alternatives"]:
            st.write(f"- {alternative['course_id']}: {alternative['reason']}")

    for warning in report["warnings"]:
        st.info(warning)


def _render_report(report: AuditReport, st: Any) -> None:
    """Use Mohammad's renderer if available, with a local fallback."""

    try:
        from src.ui.components import render_report
    except (ImportError, AttributeError):
        _render_fallback(report, st)
        return

    try:
        render_report(report)
    except Exception as exc:  # pragma: no cover - depends on optional UI code
        st.warning(f"UI renderer unavailable; showing fallback report ({exc}).")
        _render_fallback(report, st)


def main() -> None:
    import streamlit as st

    st.set_page_config(page_title="RegisterGuard", page_icon="🎓")
    st.title("RegisterGuard")
    st.write("Course eligibility advisor for the reviewed pilot catalog.")

    try:
        courses, prerequisites = load_catalog()
    except CatalogValidationError as exc:
        st.error(str(exc))
        st.info("Ask the data owner to provide the reviewed pilot CSV files.")
        return

    course_ids = sorted(courses)
    with st.form("audit_form"):
        completed = st.multiselect("Completed courses", course_ids)
        desired = st.multiselect("Courses you want to take", course_ids)
        message = st.text_area("Optional question")
        submitted = st.form_submit_button("Check eligibility")

    if not submitted:
        return

    request: AuditRequest = {
        "completed_course_ids": completed,
        "desired_course_ids": desired,
        "message": message,
    }
    fallback = _core_report(request, courses, prerequisites)
    report = _run_optional_advisor(request, fallback)
    _render_report(report, st)


if __name__ == "__main__":
    main()
