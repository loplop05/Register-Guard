"""Student intent routing and public Advisor compatibility imports."""

import re
from typing import Literal

from langchain_core.messages import HumanMessage

from src.agent.advisor_context import ADVISOR_SYSTEM_PROMPT, build_advisor_context
from src.agent.advisor_models import (
    AdvisorDraft,
    CourseID,
    CourseInformationClaim,
    EligibilityClaim,
    _StrictAdvisorModel,
)
from src.agent.advisor_nodes import (
    MAX_ADVISOR_READ_TOOL_CALLS,
    call_student_advisor_model,
    capture_advisor_draft,
    route_after_capture,
    route_after_student_advisor,
    route_after_validation,
)
from src.agent.advisor_tools import (
    lookup_course_details_tool,
    submit_advisor_answer_tool,
)
from src.agent.freshness import has_fresh_core_context
from src.agent.state import AdvisorState
from src.agent.advisor_rendering import (
    format_audit_report,
    format_course_check,
    format_course_information,
    render_advisor_fallback,
    render_validated_advisor_answer,
)
from src.agent.advisor_validation import (
    build_audit_report_from_state,
    get_catalog_tool_messages,
    parse_catalog_tool_results,
    validate_captured_advisor_draft,
    validate_course_information_draft,
    validate_eligibility_draft,
    validate_mixed_draft,
)


_ELIGIBILITY_TERMS = (
    "أسجل", "اسجل", "تسجيل", "مؤهل", "أهلية", "اهلية", "متطلب",
    "متطلبات", "متطلباتها", "بقدر", "أقدر", "اقدر", "هل يمكن",
    "بدائل", "ناجح", "register", "eligible", "prerequisite",
)
_COURSE_INFORMATION_TERMS = (
    "اسم", "ساعات", "ساعة", "تصنيف", "معلومات", "تفاصيل", "name",
    "credit", "category", "information",
    "احكيلي عن المادة", "احكي لي عن المادة", "حدثني عن المادة",
    "اشرحلي عن المساق", "اشرح لي عن الكورس",
)
_INTENT_VALUES = {"eligibility", "course_information", "mixed", "out_of_scope"}
_COURSE_ID_PATTERN = re.compile(r"(?<!\d)[0-9٠-٩]{7}(?!\d)")


def handle_advisor_tool_error(exc: Exception) -> str:
    """Return a safe message when the read-only Catalog tool fails."""

    return "تعذر قراءة معلومات المادة من الـCatalog الحالي."


def _contains_term(text: str, term: str) -> bool:
    """Match whole words/phrases so Arabic substrings do not misroute intent."""

    return re.search(
        rf"(?<!\w){re.escape(term)}(?!\w)",
        text,
        flags=re.IGNORECASE,
    ) is not None


def _has_any_term(text: str, terms: tuple[str, ...]) -> bool:
    return any(_contains_term(text, term) for term in terms)


def classify_advisor_intent(state: AdvisorState) -> dict[str, object]:
    """Classify the latest turn without making an academic decision."""

    messages = state.get("messages") or []
    latest_human = next(
        (
            message
            for message in reversed(messages)
            if isinstance(message, HumanMessage)
        ),
        None,
    )

    previous_intent = state.get("advisor_intent")
    clarification_pending = (
        state.get("intake_status") == "needs_clarification"
        or state.get("needs_clarification") is True
    )

    if clarification_pending and previous_intent in {"eligibility", "mixed"}:
        intent = previous_intent
    elif latest_human is None or not isinstance(latest_human.content, str):
        intent = "out_of_scope"
    else:
        text = latest_human.content.casefold()
        has_eligibility_signal = _has_any_term(text, _ELIGIBILITY_TERMS)
        has_course_information_signal = _has_any_term(
            text,
            _COURSE_INFORMATION_TERMS,
        )
        has_course_reference = _COURSE_ID_PATTERN.search(text) is not None
        active_request_exists = bool(state.get("active_request_messages"))

        if (
            active_request_exists
            and previous_intent in {"eligibility", "mixed"}
            and not has_eligibility_signal
            and not has_course_information_signal
        ):
            # Let Intake decide whether this is a clarification, a new request,
            # or an uncertain turn. Do not discard the active request early.
            intent = previous_intent
        elif has_eligibility_signal and has_course_information_signal:
            intent = "mixed"
        elif has_course_information_signal:
            intent = "course_information"
        elif has_eligibility_signal or has_course_reference:
            intent = "eligibility"
        else:
            intent = "out_of_scope"

    result: dict[str, object] = {
        "advisor_intent": intent,
        "advisor_status": "not_run",
        "advisor_tool_call_count": 0,
        "advisor_error": None,
        "advisor_draft": None,
        "resolved_request": None,
        "core_status": "not_run",
        "request_fingerprint": None,
        "core_request_fingerprint": None,
        "catalog_fingerprint": None,
        "core_catalog_fingerprint": None,
        "checks": [],
        "alternatives": [],
        "retrieved_evidence": [],
        "answer": "",
        "warnings": [],
    }

    if not clarification_pending:
        result.update({
            "needs_clarification": False,
            "clarification_question": None,
        })

    return result


def route_after_intent(
    state: AdvisorState,
) -> Literal[
    "eligibility",
    "course_information",
    "mixed",
    "out_of_scope",
]:
    """Route only known intent values; unknown values fail closed."""

    intent = state.get("advisor_intent")
    if intent in _INTENT_VALUES - {"out_of_scope"}:
        return intent
    return "out_of_scope"
