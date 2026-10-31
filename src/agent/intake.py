from pathlib import Path

from langchain_core.tools import tool
from langgraph.graph import START, StateGraph
from src.agent.state import AdvisorState
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage
from src.agent.llm import get_llm

from pydantic import BaseModel, Field

ARABIC_DIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩",
    "0123456789",
)
MAX_TOOL_CALLS = 3

class InvalidCourseIDError(ValueError):
    """Raised when a student-provided course ID is invalid."""


def handle_intake_tool_error(exc: Exception) -> str:
    """Return a safe Arabic message for an Intake tool failure."""

    if isinstance(exc, InvalidCourseIDError):
        return (
            f"رقم المادة غير صالح: {exc} "
            "ابعث رقم المادة المكوّن من 7 أرقام."
        )

    return "صار خطأ أثناء معالجة رقم المادة. حاول مرة ثانية."


def handle_tool_call_limit(state: AdvisorState) -> dict:
    """Stop an Intake loop that requests too many tool calls."""

    warnings = list(state.get("warnings") or [])
    warnings.append(
        f"Intake stopped after reaching the maximum of {MAX_TOOL_CALLS} tool calls."
    )
    return {
        "intake_status": "error",
        "resolved_request": None,
        "needs_clarification": False,
        "clarification_question": None,
        "warnings": warnings,
    }


def normalize_course_id(raw_id: str) -> str:
    """Normalize and validate one student-provided course ID."""

    if not isinstance(raw_id, str):
        raise TypeError("Course ID must be a string")

    course_id = raw_id.strip().translate(ARABIC_DIGITS)

    if not course_id:
        raise InvalidCourseIDError("Course ID cannot be empty")

    if len(course_id) != 7 or not course_id.isascii() or not course_id.isdigit():
        raise InvalidCourseIDError(
            f"Invalid course ID: {raw_id!r}. Expected seven ASCII digits."
        )

    return course_id


def normalize_course_ids(course_ids: list[str]) -> list[str]:
    normalized_ids: list[str] = []
    seen: set[str] = set()

    for raw_id in course_ids:
        course_id = normalize_course_id(raw_id)

        if course_id not in seen:
            normalized_ids.append(course_id)
            seen.add(course_id)

    return normalized_ids

@tool
def normalize_course_ids_tool(course_ids: list[str]) -> list[str]:
    """Normalize course IDs extracted from a student's message.

    Convert Arabic digits, validate seven-digit IDs, and remove duplicates
    while preserving order.
    """
    return normalize_course_ids(course_ids)


INTAKE_SYSTEM_PROMPT = """
You are the Course Intake Agent for RegisterGuard.

Your responsibility is to understand student requests and prepare
their course information for the next stage.

Rules:
1. Communicate with students in Arabic.
2. Identify completed courses and desired courses separately.
3. Extract only course IDs explicitly provided by the student.
4. Use normalize_course_ids_tool to normalize extracted course IDs.
5. Never invent or guess course IDs.
6. If a student mentions a course name without its ID, ask for clarification.
7. If information is missing or ambiguous, ask the student.
8. Never determine course eligibility or prerequisites.
   These decisions belong exclusively to the deterministic Core.

Remember:
Your job is to understand and organize the student's request,
not to make registration decisions.
"""

class IntakeExtraction(BaseModel):
    """Structured information extracted from a student request."""

    completed_course_ids: list[str] = Field(
        description="Course IDs explicitly completed by the student."
    )

    completed_courses_explicitly_empty: bool = Field(
        description=(
            "True only when the student explicitly says they completed no courses."
        )
    )

    desired_course_ids: list[str] = Field(
        description="Course IDs the student wants to register for."
    )

    needs_clarification: bool = Field(
        description="Whether the student must provide more information."
    )

    clarification_question: str | None = Field(
        description="Arabic clarification question, or null if not needed."
    )


def call_intake_model(state: AdvisorState):
    llm = get_llm()

    llm_with_tools = llm.bind_tools([
        normalize_course_ids_tool
    ])

    messages = [
        SystemMessage(content=INTAKE_SYSTEM_PROMPT),
        *state["messages"],
    ]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


def get_student_messages(state: AdvisorState) -> list[str]:
    messages = state.get("messages", [])
    student_messages: list[str] = []

    for message in messages:
        if isinstance(message, HumanMessage):
            content = message.content

            if not isinstance(content, str):
                raise TypeError("Student message must be plain text.")

            student_messages.append(content)

    if not student_messages:
        raise ValueError("No student messages found in state.")

    return student_messages


def extract_intake_data(state: AdvisorState) -> dict:
    try:
        # 1. Get all student messages
        student_messages = get_student_messages(state)
        student_message = "\n".join(student_messages)
        # 2. Create a structured LLM
        structured_llm = get_llm().with_structured_output(
            IntakeExtraction
        )

        # 3. Extract structured information
        extraction = structured_llm.invoke([
            SystemMessage(content="""
            Extract course information from the student's message.

            Rules:
            - Extract only explicitly mentioned course IDs.
            - Separate completed courses from desired courses.
            - Never invent course IDs.
            - If completed or desired courses are missing or ambiguous,
              request clarification in Arabic.
            - An empty completed list is valid only when the student
              explicitly says they completed no courses.
            - Set completed_courses_explicitly_empty to true only when the
              student explicitly says they completed no courses; otherwise set it to false.
            - Never make eligibility decisions.
            - Ask clarification questions only about missing or ambiguous information.
            - Do not ask the student to confirm information they already stated clearly.
            - If desired course IDs are explicitly provided, accept them without asking for confirmation.
            - Ask one clear and concise question covering the missing information.
            """),
            HumanMessage(content=student_message),
        ])

        # 4. Normalize extracted IDs
        completed_ids = normalize_course_ids(
            extraction.completed_course_ids
        )

        desired_ids = normalize_course_ids(
            extraction.desired_course_ids
        )

        clarification_question = None
        if extraction.needs_clarification:
            clarification_question = (
                extraction.clarification_question
                or "ممكن توضح المواد اللي خلصتها والمواد اللي بدك تسجلها؟"
            )
        elif not desired_ids:
            clarification_question = "شو المادة أو المواد اللي بدك تسجلها؟"
        elif not completed_ids and not extraction.completed_courses_explicitly_empty:
            clarification_question = (
                "شو المواد اللي خلصتها؟ وإذا ما خلصت أي مادة احكيلي ذلك."
            )
        elif extraction.completed_courses_explicitly_empty and completed_ids:
            clarification_question = (
                "وضحلي: هل خلصت مواد، ولا ما خلصت أي مادة؟"
            )

        if clarification_question:
            return {
                "intake_status": "needs_clarification",
                "resolved_request": None,
                "needs_clarification": True,
                "clarification_question": clarification_question,
            }

        # 5. Build the project request only after extraction is complete.
        resolved_request = {
            "completed_course_ids": completed_ids,
            "desired_course_ids": desired_ids,
            "message": student_message,
        }

        return {
            "intake_status": "ready",
            "resolved_request": resolved_request,
            "needs_clarification": False,
            "clarification_question": None,
        }
    except InvalidCourseIDError as exc:
        return {
            "intake_status": "needs_clarification",
            "resolved_request": None,
            "needs_clarification": True,
            "clarification_question": (
                f"رقم المادة غير صالح: {exc} "
                "ابعث رقم المادة المكوّن من 7 أرقام."
            ),
        }
    except Exception as exc:
        existing_warnings = list(state.get("warnings") or [])
        existing_warnings.append(
            f"Intake extraction failed: {type(exc).__name__}: {exc}"
        )
        return {
            "intake_status": "error",
            "resolved_request": None,
            "needs_clarification": False,
            "clarification_question": None,
            "warnings": existing_warnings,
        }


def route_after_agent(state: AdvisorState) -> str:
    messages = state.get("messages", [])

    if not messages:
        raise ValueError("Cannot route Intake graph without messages.")

    last_message = messages[-1]
    tool_calls = getattr(last_message, "tool_calls", [])

    if tool_calls:
        tool_call_count = sum(
            len(getattr(message, "tool_calls", []))
            for message in messages
        )
        if tool_call_count >= MAX_TOOL_CALLS:
            return "tool_limit_error"
        return "tools"

    return "extract"


def build_intake_graph():
    # 1. Create the Graph
    builder = StateGraph(AdvisorState)

    # 2. Register the Agent Node
    builder.add_node("agent", call_intake_model)

    # 3. Register the Tools Node
    builder.add_node(
        "tools",
        ToolNode(
            [normalize_course_ids_tool],
            handle_tool_errors=handle_intake_tool_error,
        )
    )
    builder.add_node("extract", extract_intake_data)
    builder.add_node("tool_limit_error", handle_tool_call_limit)
    # 4. Connect START to Agent
    builder.add_edge(START, "agent")

    # 5. Add Conditional Routing
    builder.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "extract": "extract",
            "tool_limit_error": "tool_limit_error",
        },
    )

    # 6. Return from Tools to Agent
    builder.add_edge("tools", "agent")
    # 7. Compile the Graph
    graph = builder.compile()

    # 8. Generate Diagram if it doesn't exist
    project_root = Path(__file__).resolve().parents[2]
    diagram_path = project_root / "intake_agent_graph.png"

    if diagram_path.is_file():
        print("Graph diagram already exists. Skipping generation.")
    else:
        try:
            graph.get_graph().draw_mermaid_png(
                output_file_path=str(diagram_path)
            )
            print(f"Graph diagram saved: {diagram_path}")
        except Exception as exc:
            print(f"Warning: Could not generate graph diagram: {exc}")

    # 9. Return the compiled Graph
    return graph
