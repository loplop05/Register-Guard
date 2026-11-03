"""Full offline-testable LangGraph assembly for RegisterGuard."""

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
from src.agent.request_understanding import (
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


def build_advisor_graph(*, checkpointer=None):
    """Compile the full Intake → Core → Advisor workflow."""

    builder = StateGraph(AdvisorState)

    builder.add_node("classify_intent", classify_advisor_intent)
    builder.add_node("understand_request", understand_student_request)
    builder.add_node("resolve_request", resolve_understood_request)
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
    builder.add_edge("advisor_fallback", END)

    memory = checkpointer if checkpointer is not None else InMemorySaver()
    graph = builder.compile(checkpointer=memory)
    return graph.with_config({"recursion_limit": MAX_ADVISOR_GRAPH_STEPS})
