"""Full offline-testable LangGraph assembly for RegisterGuard."""

from typing import Annotated

from langchain_core.messages import HumanMessage, convert_to_messages
from langgraph.channels import EphemeralValue
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from src.agent.advisor_nodes import (
    call_student_advisor_model,
    capture_advisor_draft,
    route_after_capture,
    route_after_student_advisor,
    route_after_validation,
)
from src.agent.advisor_rendering import (
    render_advisor_fallback,
    render_validated_advisor_answer,
)
from src.agent.advisor_tools import lookup_course_details_tool
from src.agent.advisor_validation import validate_captured_advisor_draft
from src.agent.intake import (
    call_intake_model,
    extract_intake_data,
    handle_intake_tool_error,
    handle_tool_call_limit,
    normalize_course_ids_tool,
    route_after_agent,
)
from src.agent.knowledge_adapter import query_course_content
from src.agent.request_understanding import (
    _reset_request_results,
    execute_catalog_operations,
    resolve_understood_request,
    route_after_request_resolution,
    route_after_request_understanding,
    understand_student_request,
)
from src.agent.state import AdvisorState
from src.agent.student_advisor import (
    classify_advisor_intent,
    handle_advisor_tool_error,
    route_after_intent,
)


MAX_ADVISOR_GRAPH_STEPS = 30


class _AdvisorGraphInput(AdvisorState, total=False):
    submitted_student_message_id: Annotated[str | None, EphemeralValue]
    selected_course_id: Annotated[str | None, EphemeralValue]


class _AdvisorGraphState(_AdvisorGraphInput, total=False):
    last_student_message_id: str


def _with_submitted_student_message(payload: _AdvisorGraphInput) -> _AdvisorGraphInput:
    """Mark the current input before messages are merged with checkpoint history."""
    submitted_id = None
    if messages := payload.get("messages"):
        latest = messages[-1] if isinstance(messages, list) else messages
        (message,) = convert_to_messages([latest])
        if isinstance(message, HumanMessage):
            # The reducer assigns an ID to a submitted message that lacks one.
            submitted_id = message.id if message.id is not None else ""
    return {**payload, "submitted_student_message_id": submitted_id}


def _understand_current_turn(state: _AdvisorGraphState) -> dict[str, object]:
    """Only start a new turn for an unprocessed student message."""
    messages = state.get("messages") or []
    latest = messages[-1] if messages else None
    submitted_id = state.get("submitted_student_message_id")
    if (
        submitted_id is not None
        and isinstance(latest, HumanMessage)
        and latest.id
        and submitted_id in ("", latest.id)
        and latest.id != state.get("last_student_message_id")
        and isinstance(latest.content, str)
        and latest.content.strip()
    ):
        return {
            **understand_student_request(state),
            "last_student_message_id": latest.id,
        }

    pending = (
        state.get("clarification_question")
        if state.get("intake_status") == "needs_clarification"
        else None
    )
    update = {
        **_reset_request_results(state),
        "request_understanding_status": "needs_clarification",
        "request_understanding_error": None,
        "intake_status": "needs_clarification",
        "needs_clarification": True,
        "clarification_question": pending or "ابعث رسالة جديدة عشان أقدر أساعدك.",
    }
    if pending is None:
        update.update({
            "active_request_messages": [],
            "requested_course_operations": [],
            "request_understanding_candidate": None,
        })
    return update


def route_after_intake_extraction(state: AdvisorState) -> str:
    """Run Core only for a complete, successfully resolved Intake request."""

    if (
        state.get("intake_status") == "ready"
        and state.get("resolved_request") is not None
    ):
        return "core"
    return "advisor_fallback"


def route_after_core(state: AdvisorState) -> str:
    """Run the Advisor only after Core produced a usable result."""

    if state.get("core_status") == "ready":
        if state.get("allowed_catalog_course_ids"):
            return "catalog_operations"
        return "advisor_agent"
    return "advisor_fallback"


def _answer_knowledge_content(state: AdvisorState, knowledge, review_candidate=None) -> dict[str, object]:
    """Finish a resolved syllabus request using only the safe adapter projection."""
    operation = state["resolved_course_operations"][0]
    query = operation["syllabus_query"]
    result = query_course_content(
        knowledge, operation["canonical_course_id"], query["question"], query["language"],
        review_candidate=review_candidate,
    )
    action = result["action"]
    answer = result["message"]
    if action == "delegate_core":
        # Only the established Intake route may prepare student facts for Core.
        answer = (
            "Please send a separate registration question with your completed courses."
            if query["language"] == "en"
            else "ابعث سؤال التسجيل برسالة منفصلة واذكر المواد اللي أنهيتها."
        )
    if action in {"clarify_input", "delegate_core"}:
        status = "needs_clarification"
    elif action in {"review_required", "limited_profile"}:
        status = "blocked"
    else:
        status = "error"
    update = {
        "answer": answer,
        "course_operation_outcomes": [
            {
                **state["course_operation_outcomes"][0],
                "status": status,
                "reason_code": action,
            }
        ],
    }
    if status == "needs_clarification":
        update.update({
            "request_understanding_status": "needs_clarification",
            "intake_status": "needs_clarification",
            "needs_clarification": True,
            "clarification_question": answer,
        })
    return update


def build_advisor_graph(*, checkpointer=None, knowledge=None, review_candidate=None):
    """Compile the full Intake → Core → Advisor workflow."""

    builder = StateGraph(
        _AdvisorGraphState, input_schema=_AdvisorGraphInput, output_schema=AdvisorState
    )

    builder.add_node("classify_intent", classify_advisor_intent)
    builder.add_node("understand_request", _understand_current_turn)
    builder.add_node("resolve_request", resolve_understood_request)
    builder.add_node(
        "knowledge_content",
        lambda state: _answer_knowledge_content(state, knowledge, review_candidate),
    )
    builder.add_node("catalog_operations", execute_catalog_operations)
    builder.add_node("intake_agent", call_intake_model)
    builder.add_node(
        "intake_tools",
        ToolNode(
            [normalize_course_ids_tool],
            handle_tool_errors=handle_intake_tool_error,
        ),
    )
    builder.add_node("extract_intake", extract_intake_data)
    builder.add_node("intake_tool_limit", handle_tool_call_limit)
    from src.agent import workflow

    # Resolve this facade at build time so existing tests and callers that
    # monkeypatch workflow.run_core_for_ready_intake remain compatible.
    builder.add_node("core", workflow.run_core_for_ready_intake)
    builder.add_node("advisor_agent", call_student_advisor_model)
    builder.add_node(
        "advisor_tools",
        ToolNode(
            [lookup_course_details_tool],
            handle_tool_errors=handle_advisor_tool_error,
        ),
    )
    builder.add_node("capture_advisor_draft", capture_advisor_draft)
    builder.add_node("validate_advisor", validate_captured_advisor_draft)
    builder.add_node("render_advisor", render_validated_advisor_answer)
    builder.add_node("advisor_fallback", render_advisor_fallback)

    builder.add_edge(START, "understand_request")
    builder.add_conditional_edges(
        "understand_request",
        route_after_request_understanding,
        {
            "resolve_request": "resolve_request",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_conditional_edges(
        "resolve_request",
        route_after_request_resolution,
        {
            "core": "core",
            "knowledge_content": "knowledge_content",
            "catalog_operations": "catalog_operations",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_edge("catalog_operations", "advisor_agent")
    # Kept for legacy callers/tests while production now starts at
    # understand_request above.
    builder.add_conditional_edges(
        "classify_intent",
        route_after_intent,
        {
            "eligibility": "intake_agent",
            "mixed": "intake_agent",
            "course_information": "advisor_agent",
            "out_of_scope": "advisor_fallback",
        },
    )
    builder.add_conditional_edges(
        "intake_agent",
        route_after_agent,
        {
            "tools": "intake_tools",
            "extract": "extract_intake",
            "tool_limit_error": "intake_tool_limit",
            "intake_error": "advisor_fallback",
            "intake_stop": "advisor_fallback",
        },
    )
    builder.add_edge("intake_tools", "intake_agent")
    builder.add_conditional_edges(
        "extract_intake",
        route_after_intake_extraction,
        {
            "core": "core",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_edge("intake_tool_limit", "advisor_fallback")
    builder.add_conditional_edges(
        "core",
        route_after_core,
        {
            "advisor_agent": "advisor_agent",
            "catalog_operations": "catalog_operations",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_conditional_edges(
        "advisor_agent",
        route_after_student_advisor,
        {
            "advisor_tools": "advisor_tools",
            "capture_advisor_draft": "capture_advisor_draft",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_edge("advisor_tools", "advisor_agent")
    builder.add_conditional_edges(
        "capture_advisor_draft",
        route_after_capture,
        {
            "validate_advisor": "validate_advisor",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_conditional_edges(
        "validate_advisor",
        route_after_validation,
        {
            "render_advisor": "render_advisor",
            "advisor_fallback": "advisor_fallback",
        },
    )
    builder.add_edge("render_advisor", END)
    builder.add_edge("knowledge_content", END)
    builder.add_edge("advisor_fallback", END)

    memory = checkpointer if checkpointer is not None else InMemorySaver()
    graph = builder.compile(checkpointer=memory)
    # START's input mapper sees this invocation before add_messages restores
    # history. Leave the compiled node's writers and routing intact.
    start = graph.nodes[START].copy({"mapper": _with_submitted_student_message})
    graph = graph.copy({"nodes": {**graph.nodes, START: start}})
    return graph.with_config({"recursion_limit": MAX_ADVISOR_GRAPH_STEPS})
