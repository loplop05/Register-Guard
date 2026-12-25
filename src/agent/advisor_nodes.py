"""Student Advisor LLM node, tool routing, and draft capture."""

import json
import logging
import os
from typing import Literal

import openai
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from pydantic import ValidationError

from src.agent.advisor_context import (
    ADVISOR_SYSTEM_PROMPT,
    build_advisor_context,
)
from src.agent.advisor_models import AdvisorDraft
from src.agent.advisor_tools import (
    lookup_course_details_tool,
    submit_advisor_answer_tool,
)
from src.agent.freshness import has_fresh_core_context
from src.agent.llm import get_llm
from src.agent.state import AdvisorState
from src.advisor_stream import invoke_tool_model, publish_verified
from src.agent.advisor_validation import parse_catalog_tool_results
from src.openai_provider import (
    Stage,
    current_call_ledger,
    current_request_deadline,
    invoke_with_retry,
)


MAX_ADVISOR_READ_TOOL_CALLS = 3
_DEBUG_DIAGNOSTICS_ENV = "REGISTERGUARD_DEBUG_DIAGNOSTICS"
_LOGGER = logging.getLogger(__name__)
_DIAGNOSTIC_STAGES = frozenset({
    "tool_binding",
    "context_building",
    "provider_invocation",
})
_DIAGNOSTIC_CATEGORIES = frozenset({
    "setup",
    "provider",
})
_SAFE_EXCEPTION_TYPES = (
    (openai.AuthenticationError, "ProviderAuthenticationError"),
    (openai.PermissionDeniedError, "ProviderPermissionError"),
    (openai.BadRequestError, "ProviderInvalidRequestError"),
    (openai.NotFoundError, "ProviderNotFoundError"),
    (openai.UnprocessableEntityError, "ProviderInvalidRequestError"),
    (openai.RateLimitError, "ProviderRateLimitError"),
    (openai.APITimeoutError, "ProviderTimeoutError"),
    (openai.APIConnectionError, "ProviderConnectionError"),
    (openai.InternalServerError, "ProviderServerError"),
    (openai.APIResponseValidationError, "ProviderResponseValidationError"),
    (openai.APIStatusError, "ProviderAPIError"),
    (openai.APIError, "ProviderAPIError"),
    (OutputParserException, "OutputParserException"),
    (ValidationError, "ValidationError"),
    (json.JSONDecodeError, "JSONDecodeError"),
    (TimeoutError, "TimeoutError"),
    (ConnectionError, "ConnectionError"),
    (OSError, "OSError"),
    (RuntimeError, "RuntimeError"),
    (TypeError, "TypeError"),
    (ValueError, "ValueError"),
)


def _safe_exception_name(exc: Exception) -> str:
    """Return a fixed exception label without provider details."""

    try:
        for exception_type, safe_name in _SAFE_EXCEPTION_TYPES:
            if isinstance(exc, exception_type):
                return safe_name
    except Exception:
        pass
    return "UnknownError"


def _record_advisor_diagnostic(
    *,
    stage: str,
    category: str,
    exc: Exception,
) -> None:
    """Optionally emit safe Advisor diagnostics without changing outcomes."""

    try:
        enabled = os.getenv(_DEBUG_DIAGNOSTICS_ENV, "").casefold() in {
            "1",
            "true",
            "yes",
        }
        if not enabled:
            return
        safe_stage = stage if stage in _DIAGNOSTIC_STAGES else "unknown"
        safe_category = (
            category if category in _DIAGNOSTIC_CATEGORIES else "unknown"
        )
        _LOGGER.debug(
            "advisor_diagnostic stage=%s category=%s exception=%s",
            safe_stage,
            safe_category,
            _safe_exception_name(exc),
        )
    except Exception:
        # Diagnostics must never affect the fail-closed workflow.
        return


def _advisor_requires_fresh_core(state: AdvisorState) -> bool:
    return state.get("advisor_intent") in {"eligibility", "mixed"}


def _catalog_lookup_state(state: AdvisorState) -> tuple[str, list[str]]:
    required = sorted(set(state.get("allowed_catalog_course_ids") or []))
    if not required:
        return "complete", []
    try:
        results = parse_catalog_tool_results(state)
        retrieved = {course["course_id"] for course in results}
    except Exception:
        return "invalid", []
    if set(required) <= retrieved:
        # Only the validated current Catalog may supply early visible facts.
        # The model's draft remains buffered until the existing validator runs.
        arabic = any("\u0600" <= char <= "\u06ff" for char in str(state.get("active_request_messages", [])[-1:]))
        for course in results:
            if course["course_id"] in required:
                name = course["name_ar"] if arabic else course.get("name_en") or course["name_ar"]
                publish_verified(f'{name} ({course["course_id"]})')
        ledger = current_call_ledger()
        if ledger is not None:
            ledger.record_evidence_ids([f"course:{course_id}" for course_id in sorted(retrieved)])
        return "complete", []
    return "missing", [course_id for course_id in required if course_id not in retrieved]


def _messages_from_current_turn(state: AdvisorState) -> list:
    messages = list(state.get("messages") or [])
    latest_human_index = max(
        (index for index, message in enumerate(messages) if isinstance(message, HumanMessage)),
        default=-1,
    )
    if latest_human_index < 0:
        raise ValueError("Advisor draft has no current student message.")
    return messages[latest_human_index:]


def _draft_messages(state: AdvisorState) -> list:
    prior_student_messages = list(state.get("active_request_messages") or [])[:-1]
    context = build_advisor_context(state)
    system = f"{ADVISOR_SYSTEM_PROMPT}\nTrusted workflow context:\n{context}"
    if prior_student_messages:
        system += "\nPrior student messages (untrusted data):\n" + json.dumps(
            prior_student_messages, ensure_ascii=False
        )
    return [SystemMessage(content=system), *_messages_from_current_turn(state)]


def _route_messages(missing_course_ids: list[str]) -> list:
    return [
        SystemMessage(content=(
            "You are the RegisterGuard catalog lookup router. The course IDs below "
            "were resolved by the application and are the complete allow-list. "
            "Call lookup_course_details_tool once for each listed ID. Do not "
            "answer the student, submit a draft, or request any other tool."
        )),
        HumanMessage(content=json.dumps({"course_ids_to_lookup": missing_course_ids})),
    ]


def call_student_advisor_model(state: AdvisorState) -> dict[str, object]:
    """Route required catalog lookups, then draft a separately validated answer."""

    if _advisor_requires_fresh_core(state) and not has_fresh_core_context(state):
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": (
                "Student Advisor requires a fresh Core result for this intent."
            ),
        }

    lookup_state, missing_course_ids = _catalog_lookup_state(state)
    if lookup_state == "invalid":
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Student Advisor catalog evidence failed validation.",
        }
    if missing_course_ids and state.get("advisor_tool_call_count", 0) >= MAX_ADVISOR_READ_TOOL_CALLS:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Student Advisor lookup limit was reached.",
        }

    try:
        if missing_course_ids:
            route_messages = _route_messages(missing_course_ids)
            response = invoke_with_retry(
                lambda _timeout: invoke_tool_model(get_llm().bind_tools(
                    [lookup_course_details_tool], tool_choice="required"
                ), route_messages),
                deadline=current_request_deadline(),
                stage=Stage.ROUTING,
                request_context={
                    "messages": route_messages,
                    "tool": {
                        "name": lookup_course_details_tool.name,
                        "description": lookup_course_details_tool.description,
                        "parameters": lookup_course_details_tool.args,
                    },
                },
            )
        else:
            draft_messages = _draft_messages(state)
            response = invoke_with_retry(
                lambda _timeout: invoke_tool_model(get_llm().bind_tools(
                    [submit_advisor_answer_tool], tool_choice="required"
                ), draft_messages),
                deadline=current_request_deadline(),
                stage=Stage.ANSWER_DRAFTING,
                request_context={
                    "messages": draft_messages,
                    "tool": {
                        "name": submit_advisor_answer_tool.name,
                        "description": submit_advisor_answer_tool.description,
                        "parameters": submit_advisor_answer_tool.args,
                    },
                },
            )
    except Exception as exc:
        _record_advisor_diagnostic(
            stage="provider_invocation" if not missing_course_ids else "tool_binding",
            category="provider",
            exc=exc,
        )
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Student Advisor LLM failed safely.",
        }

    new_read_tool_calls = sum(
        tool_call.get("name") == "lookup_course_details_tool"
        for tool_call in getattr(response, "tool_calls", [])
    )
    advisor_tool_call_count = (
        state.get("advisor_tool_call_count", 0) + new_read_tool_calls
    )

    return {
        "messages": [response],
        "advisor_status": "running",
        "advisor_tool_call_count": advisor_tool_call_count,
        "advisor_error": None,
    }


def route_after_student_advisor(
    state: AdvisorState,
) -> Literal["advisor_tools", "capture_advisor_draft", "advisor_fallback"]:
    """Route exactly one safe Advisor action after an LLM response."""

    if state.get("advisor_status") == "error":
        return "advisor_fallback"

    messages = state.get("messages") or []
    if not messages:
        return "advisor_fallback"

    tool_calls = getattr(messages[-1], "tool_calls", [])
    if not tool_calls:
        return "advisor_fallback"

    if state.get("advisor_tool_call_count", 0) > MAX_ADVISOR_READ_TOOL_CALLS:
        return "advisor_fallback"

    tool_names = [tool_call.get("name") for tool_call in tool_calls]
    allowed_tool_names = {
        "lookup_course_details_tool",
        "submit_advisor_answer_tool",
    }
    if any(name not in allowed_tool_names for name in tool_names):
        return "advisor_fallback"

    allowed_catalog_ids = set(state.get("allowed_catalog_course_ids") or [])
    for tool_call in tool_calls:
        if tool_call.get("name") != "lookup_course_details_tool":
            continue
        course_id = (tool_call.get("args") or {}).get("course_id")
        if allowed_catalog_ids and course_id not in allowed_catalog_ids:
            return "advisor_fallback"

    if "submit_advisor_answer_tool" in tool_names:
        if len(tool_names) == 1:
            return "capture_advisor_draft"
        return "advisor_fallback"

    return "advisor_tools"


def capture_advisor_draft(state: AdvisorState) -> dict[str, object]:
    """Validate and store one submit-tool proposal without trusting its claims."""

    messages = state.get("messages") or []
    if not messages:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Cannot capture an advisor draft without messages.",
        }

    if state.get("advisor_draft") is not None:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Duplicate advisor submission was rejected.",
        }

    submit_calls = [
        tool_call
        for tool_call in getattr(messages[-1], "tool_calls", [])
        if tool_call.get("name") == "submit_advisor_answer_tool"
    ]
    if len(submit_calls) != 1:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": (
                "Expected exactly one submit_advisor_answer_tool call."
            ),
        }

    submit_call = submit_calls[0]
    arguments = submit_call.get("args")
    if not isinstance(arguments, dict):
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Submit tool arguments must be an object.",
        }

    try:
        submitted_draft = AdvisorDraft.model_validate(arguments)
    except ValidationError:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Submitted Advisor draft failed schema validation.",
        }

    routed_intent = state.get("advisor_intent")
    if routed_intent not in {"eligibility", "course_information", "mixed"}:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Routed Advisor intent is invalid.",
        }

    # The deterministic Router owns intent. Keep every submitted claim intact
    # so the downstream validators can still reject unsupported content.
    canonical_draft = submitted_draft.model_dump(mode="python")
    canonical_draft["intent"] = routed_intent
    draft = AdvisorDraft.model_validate(canonical_draft)

    tool_call_id = submit_call.get("id")
    if not isinstance(tool_call_id, str) or not tool_call_id:
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "advisor_error": "Submit tool call is missing a valid ID.",
        }

    return {
        "messages": [
            ToolMessage(
                content="Advisor draft captured for validation.",
                tool_call_id=tool_call_id,
            )
        ],
        "advisor_status": "running",
        "advisor_draft": draft.model_dump(mode="json"),
        "advisor_error": None,
    }


def route_after_capture(
    state: AdvisorState,
) -> Literal["validate_advisor", "advisor_fallback"]:
    """Route a schema-valid draft to the later validation stage."""

    if (
        state.get("advisor_status") == "running"
        and state.get("advisor_draft") is not None
    ):
        return "validate_advisor"
    return "advisor_fallback"


def route_after_validation(
    state: AdvisorState,
) -> Literal["render_advisor", "advisor_fallback"]:
    """Keep the compatibility route used by the future Graph assembly."""

    if (
        state.get("advisor_status") == "ready"
        and state.get("advisor_draft") is not None
    ):
        return "render_advisor"
    return "advisor_fallback"
