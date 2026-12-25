import asyncio
import threading

import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from src.agent import workflow
from src.agent.intake import _ground_academic_context, _explicit_tri_state
from src.agent.request_understanding import RequestUnderstanding
from src.agent.state import AdvisorState
from src.core.catalog import load_catalog
from src.knowledge.course_matcher import match_course


COURSE_ID = "0114150"
COURSE_REFERENCE = "أخلاقيات المهنة"
QUESTION = f"شو مواضيع مادة {COURSE_REFERENCE}؟"
THREAD = {"configurable": {"thread_id": "synthetic-knowledge-graph"}}
PRIVATE_TEXT = "PRIVATE_RG08_SENTINEL"


class FakeKnowledgeAPI:
    def __init__(self, *statuses):
        self.statuses = iter(statuses)
        self.calls = []

    def query(self, course_id, question, language):
        self.calls.append((course_id, question, language))
        return {
            "api_version": "rg08_internal_v1",
            "course_id": course_id,
            "student_facing": False,
            "answer": "",
            "status": next(self.statuses),
            "evidence": [{"quote": PRIVATE_TEXT}],
            "profile_context": [{"text": PRIVATE_TEXT}],
            "reason": PRIVATE_TEXT,
        }


class FakeModel:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []

    def with_structured_output(self, *args, **kwargs):
        return self

    def bind_tools(self, tools, **kwargs):
        return self

    def bind(self, **kwargs):
        return self

    def invoke(self, messages):
        self.calls.append(messages)
        return next(self.responses)


def candidate(*operations, syllabus=None, **fields):
    return RequestUnderstanding(
        relation_suggestion="new_request",
        scope="in_scope",
        requested_operations=[
            {"operation": operation, "course_reference": reference}
            for operation, reference in operations
        ],
        syllabus_request=syllabus,
        **fields,
    )


def syllabus(question=QUESTION, reference=COURSE_REFERENCE, *, scope="standalone", language="ar"):
    return {
        "question": question,
        "course_reference": reference,
        "scope": scope,
        "language": language,
    }


def make_graph(monkeypatch, candidates, *, knowledge=None, advisor_responses=(), checkpointer=None):
    understanding = FakeModel(candidates)
    advisor = FakeModel(advisor_responses)
    core_calls = []
    run_core = workflow.run_core_for_ready_intake

    def record_core(state):
        core_calls.append(state["resolved_request"])
        return run_core(state)

    monkeypatch.setattr("src.agent.intake.get_llm", lambda: understanding)
    monkeypatch.setattr("src.agent.advisor_nodes.get_llm", lambda: advisor)
    monkeypatch.setattr(workflow, "run_core_for_ready_intake", record_core)
    graph = workflow.build_advisor_graph(knowledge=knowledge, checkpointer=checkpointer)
    return graph, understanding, advisor, core_calls


def turn(text):
    return {"messages": [HumanMessage(content=text)]}


def test_explicit_arabic_syllabus_code_reaches_knowledge_without_model_drift(monkeypatch):
    api = FakeKnowledgeAPI("evidence_review_pending")
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Model classification was unnecessary")),
    )
    graph = workflow.build_advisor_graph(knowledge=api)

    result = graph.invoke(turn("شو مواضيع مادة 0114150؟"), THREAD)

    assert api.calls == [("0114150", "شو مواضيع مادة 0114150؟", "ar")]
    assert result["course_operation_outcomes"][0]["status"] == "blocked"
    assert result["checks"] == result["retrieved_evidence"] == []


@pytest.mark.parametrize("question", [
    "Does course 0114150 cover intellectual property and professional ethics?",
    "What topics does course 0114150 cover?",
    "Which sourdough baking temperatures does course 0114150 teach?",
])
def test_explicit_english_content_routes_to_knowledge_without_model_drift(monkeypatch, question):
    from src.api.advisor_runtime import _reply

    api = FakeKnowledgeAPI("evidence_review_pending")
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Model classification was unnecessary")),
    )
    graph = workflow.build_advisor_graph(knowledge=api)

    result = graph.invoke(turn(question), THREAD)

    assert api.calls == [(COURSE_ID, question, "en")]
    assert result["course_operation_outcomes"][0]["reason_code"] == "review_required"
    assert _reply(result, question)[0] == "review"
    assert result["checks"] == result["retrieved_evidence"] == []


@pytest.mark.parametrize("question", [
    "What topics does this course cover?",
    "شو مواضيع هالمادة؟",
    "وما محتوى تلك المادة؟",
])
def test_unbound_content_reference_clarifies_without_knowledge_or_model(monkeypatch, question):
    from src.api.advisor_runtime import _reply

    api = FakeKnowledgeAPI()
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Model must not guess the course")),
    )
    graph = workflow.build_advisor_graph(knowledge=api)

    result = graph.invoke(turn(question), THREAD)

    assert result["needs_clarification"] is True
    assert result["resolved_course_operations"] == []
    assert api.calls == []
    assert _reply(result, question)[0] == "clarification"


def test_explicit_followup_and_new_conversation_are_independently_scoped(monkeypatch):
    api = FakeKnowledgeAPI("evidence_review_pending", "evidence_review_pending", "evidence_review_pending")
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Model classification was unnecessary")),
    )
    graph = workflow.build_advisor_graph(knowledge=api, checkpointer=InMemorySaver())
    first_question = "Does course 0114150 cover intellectual property and professional ethics?"
    second_question = "What topics does course 0114150 cover?"
    selected_question = "What topics does this course cover?"
    other = {"configurable": {"thread_id": "separate-acceptance-conversation"}}

    first = graph.invoke(turn(first_question), THREAD)
    second = graph.invoke(turn(second_question), THREAD)
    contextual = graph.invoke({**turn(selected_question), "selected_course_id": COURSE_ID}, other)
    isolated = graph.invoke(turn(selected_question), {"configurable": {"thread_id": "third-conversation"}})

    assert [item[0] for item in api.calls] == [COURSE_ID] * 3
    assert [item[1] for item in api.calls] == [first_question, second_question, selected_question]
    assert all(result["course_operation_outcomes"][0]["status"] == "blocked"
               for result in (first, second, contextual))
    assert isolated["needs_clarification"] is True
    assert len(api.calls) == 3


def test_selected_arabic_content_hint_expires_on_same_conversation(monkeypatch):
    api = FakeKnowledgeAPI("evidence_review_pending")
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Model must not supply stale context")),
    )
    graph = workflow.build_advisor_graph(knowledge=api, checkpointer=InMemorySaver())
    question = "شو مواضيع هالمادة؟"

    first = graph.invoke({**turn(question), "selected_course_id": COURSE_ID}, THREAD)
    followup = graph.invoke(turn(question), THREAD)

    assert first["course_operation_outcomes"][0]["status"] == "blocked"
    assert followup["needs_clarification"] is True
    assert api.calls == [(COURSE_ID, question, "ar")]


def test_final_semester_negation_is_grounded_before_core():
    assert _explicit_tri_state("This is not my final semester.", "final_semester") == "no"
    assert _explicit_tri_state("I am not sure if this is my final semester.", "final_semester") == "unknown"
    assert _explicit_tri_state("This is my final semester.", "final_semester") == "yes"
    assert _ground_academic_context(
        None, "I completed no courses and this is not my final semester.", ["0420101"]
    ) == {"is_final_semester": "no"}


@pytest.mark.parametrize(
    ("provider_status", "action", "outcome"),
    [
        ("evidence_review_pending", "review_required", "blocked"),
        ("profile_only", "limited_profile", "blocked"),
        ("core_only", "delegate_core", "needs_clarification"),
        ("invalid_question", "clarify_input", "needs_clarification"),
        ("no_index", "unavailable", "error"),
        ("future_status", "unavailable", "error"),
    ],
)
def test_syllabus_alias_resolves_and_only_safe_outcome_is_saved(
    monkeypatch, provider_status, action, outcome
):
    api = FakeKnowledgeAPI(provider_status)
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus())],
        knowledge=api,
    )

    result = graph.invoke(turn(QUESTION), THREAD)
    saved = graph.get_state(THREAD).values

    assert api.calls == [(COURSE_ID, QUESTION, "ar")]
    assert advisor.calls == core_calls == []
    assert result["core_status"] == "not_run"
    assert result["advisor_status"] == "not_run"
    assert result["resolved_request"] is None
    assert result["checks"] == result["retrieved_evidence"] == []
    assert result["course_operation_outcomes"] == [{
        "operation": "course_information",
        "original_reference": COURSE_REFERENCE,
        "canonical_course_id": COURSE_ID,
        "status": outcome,
        "reason_code": action,
    }]
    assert result["answer"]
    assert result["needs_clarification"] == (outcome == "needs_clarification")
    assert PRIVATE_TEXT not in repr(result)
    assert PRIVATE_TEXT not in repr(saved)
    if action == "delegate_core":
        assert "سؤال التسجيل" in result["answer"]


def test_unconfigured_knowledge_returns_safe_unavailable(monkeypatch):
    graph, _, advisor, core_calls = make_graph(
        monkeypatch, [candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus())]
    )

    result = graph.invoke(turn(QUESTION), THREAD)

    assert result["course_operation_outcomes"][0]["reason_code"] == "unavailable"
    assert result["answer"] == "لا تتوفر حالياً إجابة معتمدة عن محتوى المادة."
    assert advisor.calls == core_calls == []


@pytest.mark.parametrize(
    ("text", "proposal", "operation_ref"),
    [
        (QUESTION, syllabus(question="What topics does 0114150 cover?"), COURSE_REFERENCE),
        (QUESTION, syllabus(reference="0142231"), "0142231"),
        (QUESTION, syllabus(), "0142231"),
        ("What topics are taught in 9999999?", syllabus(
            question="What topics are taught in 9999999?", reference="9999999", language="en"
        ), "9999999"),
        (f"احكيلي عن {COURSE_REFERENCE}", syllabus(
            question=f"احكيلي عن {COURSE_REFERENCE}"
        ), COURSE_REFERENCE),
    ],
)
def test_ungrounded_or_unmatched_syllabus_request_does_not_query(
    monkeypatch, text, proposal, operation_ref
):
    api = FakeKnowledgeAPI("profile_only")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch, [candidate(("course_information", operation_ref), syllabus=proposal)],
        knowledge=api,
    )

    result = graph.invoke(turn(text), THREAD)

    assert result["intake_status"] == "needs_clarification"
    assert result["answer"]
    assert api.calls == advisor.calls == core_calls == []


@pytest.mark.parametrize(
    ("extra_text", "other_operations", "scope"),
    [
        (" وهل بقدر أسجلها؟", [("eligibility", COURSE_REFERENCE)], "standalone"),
        (" وأساسيات علم البيانات؟", [("course_information", "أساسيات علم البيانات")], "standalone"),
        (" وكمان كم عدد الساعات؟", [], "combined"),
        (" وكم عدد الساعات؟", [], "standalone"),
        (" وأساسيات علم البيانات؟", [], "standalone"),
        (" or 0142231?", [], "standalone"),
    ],
)
def test_combined_content_requires_separation_without_completing_work(
    monkeypatch, extra_text, other_operations, scope
):
    text = QUESTION.rstrip("؟") + extra_text
    api = FakeKnowledgeAPI("profile_only")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [candidate(
            ("course_information", COURSE_REFERENCE),
            *other_operations,
            syllabus=syllabus(question=text, scope=scope),
        )],
        knowledge=api,
    )

    result = graph.invoke(turn(text), THREAD)

    assert result["intake_status"] == "needs_clarification"
    assert "منفصلة" in result["answer"]
    outcomes = result["course_operation_outcomes"]
    assert len(outcomes) == 1 + len(other_operations)
    assert all(item["status"] == "needs_clarification" for item in outcomes)
    assert api.calls == advisor.calls == core_calls == []


def tool_call(name, args):
    return AIMessage(content="", tool_calls=[
        {"name": name, "args": args, "id": f"synthetic-{name}", "type": "tool_call"}
    ])


@pytest.mark.parametrize("intent", ["eligibility", "course_information", "mixed"])
def test_existing_core_and_catalog_paths_skip_knowledge(monkeypatch, intent):
    wants_core = intent != "course_information"
    wants_catalog = intent != "eligibility"
    eligibility_id = "0142231"
    registration = f"I completed {eligibility_id} and want to register for it again."
    catalog_question = f"Give me Catalog information for {COURSE_ID}."
    text = " ".join(part for include, part in (
        (wants_core, registration), (wants_catalog, catalog_question)
    ) if include)
    operations = []
    responses = []
    draft = {"intent": intent, "proposed_answer": "Verified results."}
    fields = {}
    if wants_core:
        operations.append(("eligibility", eligibility_id))
        fields["completed_course_references"] = [eligibility_id]
        report = workflow.run_advisor({
            "completed_course_ids": [eligibility_id],
            "desired_course_ids": [eligibility_id],
            "message": text,
        })
        check = report["checks"][0]
        draft["eligibility_claims"] = [{
            key: check[key]
            for key in ("course_id", "status", "missing_prerequisites", "source_refs")
        }]
    if wants_catalog:
        operations.append(("course_information", COURSE_ID))
        catalog_course = load_catalog()[0][COURSE_ID]
        draft["course_information"] = [{
            key: catalog_course[key]
            for key in ("course_id", "name_ar", "credits", "category", "review_status",
                        "prerequisite_review_status", "source_ref")
        }]
        responses.append(tool_call("lookup_course_details_tool", {"course_id": COURSE_ID}))
    responses.append(tool_call("submit_advisor_answer_tool", draft))
    api = FakeKnowledgeAPI()
    graph, _, advisor, core_calls = make_graph(
        monkeypatch, [candidate(*operations, **fields)],
        knowledge=api, advisor_responses=responses,
    )

    result = graph.invoke(turn(text), THREAD)

    assert result["advisor_status"] == "ready", result.get("advisor_error")
    assert len(advisor.calls) == len(responses)
    assert len(core_calls) == int(wants_core)
    assert result["core_status"] == ("ready" if wants_core else "not_run")
    assert api.calls == []
    assert all(item["status"] == "ready" for item in result["course_operation_outcomes"])


def test_same_thread_rejects_stale_question_and_then_uses_new_course(monkeypatch):
    second_id = "0142231"
    second_question = f"What topics are taught in {second_id}?"
    api = FakeKnowledgeAPI("profile_only", "no_index")
    graph, understanding, advisor, core_calls = make_graph(
        monkeypatch,
        [
            candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus()),
            candidate(("course_information", second_id), syllabus=syllabus(reference=second_id)),
            candidate(("course_information", second_id), syllabus=syllabus(
                question=second_question, reference=second_id, language="en"
            )),
        ],
        knowledge=api,
    )

    first = graph.invoke(turn(QUESTION), THREAD)
    stale = graph.invoke(turn(second_question), THREAD)
    current = graph.invoke(turn(second_question), THREAD)

    assert first["course_operation_outcomes"][0]["reason_code"] == "limited_profile"
    assert stale["intake_status"] == "needs_clarification"
    assert stale["resolved_course_operations"] == []
    assert current["course_operation_outcomes"][0]["canonical_course_id"] == second_id
    assert current["course_operation_outcomes"][0]["reason_code"] == "unavailable"
    assert current["answer"] != first["answer"]
    assert current["active_request_messages"] == [second_question]
    assert api.calls == [(COURSE_ID, QUESTION, "ar"), (second_id, second_question, "en")]
    assert advisor.calls == core_calls == []
    assert PRIVATE_TEXT not in repr(understanding.calls)
    assert PRIVATE_TEXT not in repr(graph.get_state(THREAD).values)


def test_clarification_only_turn_cannot_replay_a_previous_syllabus_question(monkeypatch):
    api = FakeKnowledgeAPI("invalid_question")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [
            candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus()),
            RequestUnderstanding(
                relation_suggestion="clarification",
                scope="in_scope",
                clarification_only=True,
            ),
        ],
        knowledge=api,
    )

    first = graph.invoke(turn(QUESTION), THREAD)
    result = graph.invoke(turn(COURSE_REFERENCE), THREAD)

    assert first["needs_clarification"] is True
    assert result["needs_clarification"] is True
    assert "أعد إرسال سؤال المحتوى" in result["answer"]
    assert result["resolved_course_operations"] == []
    assert api.calls == [(COURSE_ID, QUESTION, "ar")]
    assert advisor.calls == core_calls == []


@pytest.mark.parametrize("separator", [" و", " "])
def test_omitted_second_course_requires_clarification(monkeypatch, separator):
    question = QUESTION.rstrip("؟") + separator + "معالجة اللغات الطبيعية؟"
    api = FakeKnowledgeAPI("profile_only")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [candidate(
            ("course_information", COURSE_REFERENCE),
            syllabus=syllabus(question=question),
        )],
        knowledge=api,
    )

    result = graph.invoke(turn(question), THREAD)

    assert api.calls == advisor.calls == core_calls == []
    assert result["intake_status"] == "needs_clarification"
    assert result["course_operation_outcomes"][0]["status"] == "needs_clarification"


@pytest.mark.parametrize("selected_first", [True, False])
@pytest.mark.parametrize(
    ("template", "separator", "selected", "omitted", "language"),
    [
        ("شو مواضيع مادة {first}{separator}{second}؟", " مقارنة مع ", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        ("شو مواضيع مادة {first}{separator}{second}؟", " مقارنة ب", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        ("شو مواضيع مادة {first}{separator}{second}؟", " مقابل ", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        ("شو مواضيع مادة {first}{separator}{second}؟", " و", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        ("شو مواضيع مادة {first}{separator}{second}؟", " ", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        ("{first}{separator}شو مواضيع {second}؟", ": ", COURSE_REFERENCE, "معالجة اللغات الطبيعية", "ar"),
        *[
            (
                "What topics are taught in {first}{separator}{second}?",
                f" {word} ",
                "Communication Skills and Professional Ethics",
                "Natural Language Processing",
                "en",
            )
            for word in ("compared with", "compared to", "versus", "vs", "vs.")
        ],
    ],
)
def test_omitted_course_in_comparison_or_list_requires_clarification(
    monkeypatch, selected_first, template, separator, selected, omitted, language
):
    first, second = (selected, omitted) if selected_first else (omitted, selected)
    question = template.format(first=first, separator=separator, second=second)
    api = FakeKnowledgeAPI("profile_only")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [candidate(
            ("course_information", selected),
            syllabus=syllabus(question=question, reference=selected, language=language),
        )],
        knowledge=api,
    )

    result = graph.invoke(turn(question), THREAD)

    assert api.calls == advisor.calls == core_calls == []
    assert result["request_understanding_status"] == "needs_clarification"
    assert result["needs_clarification"] is True
    assert result["course_operation_outcomes"][0]["status"] == "needs_clarification"


@pytest.mark.parametrize(
    ("reference", "question", "language"),
    [
        ("مهارات الاتصال وأخلاقيات المهنة", "شو مواضيع مادة مهارات الاتصال وأخلاقيات المهنة؟", "ar"),
        (COURSE_REFERENCE, "محتوى المادة: أخلاقيات المهنة؟", "ar"),
        (COURSE_ID, f"What topics does {COURSE_ID} cover about how to compare privacy frameworks?", "en"),
        ("Communication Skills and Professional Ethics",
         "What topics are taught in Communication Skills and Professional Ethics about NLP?", "en"),
        ("Communication Skills and Professional Ethics",
         "What topics are taught in Communication Skills and Professional Ethics?", "en"),
    ],
)
def test_single_course_syllabus_with_conjunction_topic_or_colon_is_allowed(
    monkeypatch, reference, question, language
):
    api = FakeKnowledgeAPI("profile_only")
    graph, _, _, _ = make_graph(
        monkeypatch,
        [candidate(
            ("course_information", reference),
            syllabus=syllabus(question=question, reference=reference, language=language),
        )],
        knowledge=api,
    )

    graph.invoke(turn(question), THREAD)

    assert api.calls == [(COURSE_ID, question, language)]


@pytest.mark.parametrize("reverse", [False, True], ids=["a-first", "b-first"])
@pytest.mark.parametrize("omits_second", [False, True], ids=["both-ops", "one-op"])
@pytest.mark.parametrize(
    ("question_template", "references"),
    [
        pytest.param("شو الفرق بين {a} و{b}؟",
                     (COURSE_REFERENCE, "معالجة اللغات الطبيعية"), id="ar-live-difference"),
        pytest.param("ما الفرق بين {a} و{b}؟",
                     (COURSE_ID, "0142441"), id="ar-difference-by-id"),
        pytest.param("اعمل مقارنة بين {a} و{b}؟",
                     (COURSE_REFERENCE, "معالجة اللغات الطبيعية"), id="ar-comparison"),
        pytest.param("قارن مواضيع {a} مقابل {b}.",
                     (COURSE_REFERENCE, "معالجة اللغات الطبيعية"), id="ar-versus"),
        pytest.param("What is the difference between {a} and {b}?",
                     ("Communication Skills and Professional Ethics", "Natural Language Processing"),
                     id="en-difference"),
        pytest.param("Compare {a} with {b}.",
                     ("Communication Skills and Professional Ethics", "Natural Language Processing"),
                     id="en-compare"),
        pytest.param("{a} compared with {b}?", (COURSE_ID, "0142441"), id="en-compared-with"),
        pytest.param("{a} compared to {b}?", (COURSE_ID, "0142441"), id="en-compared-to"),
        pytest.param("{a} versus {b}?", (COURSE_ID, "0142441"), id="en-versus"),
        pytest.param("{a} vs. {b}?", (COURSE_ID, "0142441"), id="en-vs"),
    ],
)
def test_course_comparison_without_syllabus_stops_before_tools(
    monkeypatch, reverse, omits_second, question_template, references
):
    # A spelling failure must not make a comparison regression pass.
    for reference, expected_id in zip(references, (COURSE_ID, "0142441"), strict=True):
        match = match_course(reference)
        assert match["status"] == "matched"
        assert match["course_id"] == expected_id
    a, b = references[::-1] if reverse else references
    proposal = candidate(*(
        ("course_information", ref) for ref in ((a,) if omits_second else (a, b))
    ))
    assert proposal.syllabus_request is None
    api = FakeKnowledgeAPI()
    graph, _, advisor, core_calls = make_graph(
        monkeypatch,
        [proposal],
        knowledge=api,
        advisor_responses=[tool_call(
            "lookup_course_details_tool", {"course_id": COURSE_ID}
        )],
    )

    values = list(graph.stream(
        turn(question_template.format(a=a, b=b)), THREAD,
        stream_mode=["updates", "values"],
    ))
    visited = {node for mode, item in values if mode == "updates" for node in item}
    result = values[-1][1]

    assert visited == {"understand_request", "resolve_request", "advisor_fallback"}
    assert api.calls == advisor.calls == core_calls == []
    assert result["request_understanding_status"] == "needs_clarification"
    assert result["intake_status"] == "needs_clarification"
    assert result["needs_clarification"] is True
    assert result["allowed_catalog_course_ids"] == []
    assert result["resolved_course_operations"] == []
    assert all(outcome["status"] == "needs_clarification"
               for outcome in result["course_operation_outcomes"])


def test_listing_two_courses_can_still_route_to_catalog(monkeypatch):
    course_ids = [COURSE_ID, "0142441"]
    api = FakeKnowledgeAPI()
    graph, _, _, core_calls = make_graph(
        monkeypatch,
        [candidate(*(("course_information", course_id) for course_id in course_ids))],
        knowledge=api,
        advisor_responses=[tool_call("lookup_course_details_tool", {"course_id": COURSE_ID})],
    )

    chunks = list(graph.stream(
        turn(f"List the Catalog details for {course_ids[0]} and {course_ids[1]}."),
        THREAD, stream_mode=["updates", "values"],
    ))
    visited = {node for mode, item in chunks if mode == "updates" for node in item}

    assert {"catalog_operations", "advisor_tools"} <= visited
    assert chunks[-1][1]["allowed_catalog_course_ids"] == course_ids
    assert api.calls == core_calls == []


def test_empty_invocation_does_not_replay_checkpointed_human_message(monkeypatch):
    content = candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus())
    api = FakeKnowledgeAPI("profile_only", "no_index")
    graph, understanding, _, _ = make_graph(
        monkeypatch, [content, content, content], knowledge=api
    )

    graph.invoke(turn(QUESTION), THREAD)
    empty_turn = graph.invoke({"messages": []}, THREAD)

    assert api.calls == [(COURSE_ID, QUESTION, "ar")]
    assert len(understanding.calls) == 1
    assert empty_turn["course_operation_outcomes"] == []
    assert empty_turn["resolved_course_operations"] == []
    assert "last_student_message_id" not in empty_turn

    repeated_text = graph.invoke(turn(QUESTION), THREAD)
    assert api.calls == [(COURSE_ID, QUESTION, "ar")] * 2
    assert repeated_text["course_operation_outcomes"][0]["reason_code"] == "unavailable"


@pytest.mark.parametrize("route", ["knowledge_content", "core", "catalog_operations"])
def test_legacy_checkpoint_cannot_replay_an_empty_turn(monkeypatch, route):
    memory = InMemorySaver()
    legacy = StateGraph(AdvisorState)
    legacy.add_node("saved_turn", lambda state: {})
    legacy.add_edge(START, "saved_turn")
    legacy.add_edge("saved_turn", END)
    legacy_graph = legacy.compile(checkpointer=memory)

    question, proposed = {
        "knowledge_content": (
            QUESTION,
            candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus()),
        ),
        "core": (
            "I have not completed any courses. Can I register for 0142231?",
            candidate(("eligibility", "0142231"), completed_courses_explicitly_empty=True),
        ),
        "catalog_operations": (
            f"How many credits is {COURSE_ID}?",
            candidate(("course_information", COURSE_ID)),
        ),
    }[route]
    legacy_graph.invoke({**turn(question), "intake_status": "ready"}, THREAD)
    legacy_checkpoint = memory.get_tuple(THREAD).checkpoint
    assert "last_student_message_id" not in legacy_checkpoint["channel_values"]
    assert legacy_checkpoint["channel_values"]["messages"][-1].content == question
    assert not legacy_graph.get_state(THREAD).next

    api = FakeKnowledgeAPI("profile_only", "no_index")
    newer_question = "What topics are taught in 0142231?"
    newer_candidate = candidate(
        ("course_information", "0142231"),
        syllabus=syllabus(question=newer_question, reference="0142231", language="en"),
    )
    graph, understanding, advisor, core_calls = make_graph(
        monkeypatch, [proposed, newer_candidate], knowledge=api, checkpointer=memory
    )

    for empty_input in (
        {"messages": []},
        {},
        {"messages": [], "submitted_student_message_id": ""},
    ):
        steps = list(graph.stream(empty_input, THREAD))
        visited = {node for step in steps for node in step}
        assert visited.isdisjoint({"knowledge_content", "core", "catalog_operations", "advisor_tools"})
        assert api.calls == advisor.calls == core_calls == understanding.calls == []
        assert graph.get_state(THREAD).values["course_operation_outcomes"] == []

    if route == "knowledge_content":
        repeat = graph.invoke(turn(question), THREAD)
        assert repeat["course_operation_outcomes"][0]["reason_code"] == "limited_profile"
        assert api.calls == [(COURSE_ID, question, "ar")]

        new = graph.invoke({"messages": [{"role": "user", "content": newer_question}]}, THREAD)
        assert new["course_operation_outcomes"][0]["reason_code"] == "unavailable"
        assert api.calls[-1] == ("0142231", newer_question, "en")
        assert len(understanding.calls) == 2


def test_unclear_turn_clears_resolved_results_but_retains_clarification_context(monkeypatch):
    unclear = RequestUnderstanding(
        relation_suggestion="uncertain",
        scope="unclear",
        needs_clarification=True,
        clarification_question="شو قصدك؟",
    )
    api = FakeKnowledgeAPI("profile_only")
    graph, _, _, _ = make_graph(
        monkeypatch,
        [candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus()), unclear],
        knowledge=api,
    )

    graph.invoke(turn(QUESTION), THREAD)
    result = graph.invoke(turn("ممكن تساعدني؟"), THREAD)

    assert api.calls == [(COURSE_ID, QUESTION, "ar")]
    assert result["active_request_messages"] == [QUESTION]
    assert result["requested_course_operations"][0]["course_reference"] == COURSE_REFERENCE
    for key in ("course_operation_outcomes", "resolved_course_operations", "allowed_catalog_course_ids"):
        assert result[key] == []
        assert graph.get_state(THREAD).values[key] == []


def test_pending_eligibility_can_resume_after_empty_and_unclear_turns(monkeypatch):
    course_id = "0142231"
    question = f"Can I register for {course_id}?"
    clarification = "I have not completed any courses."
    check = workflow.run_advisor({
        "completed_course_ids": [],
        "desired_course_ids": [course_id],
        "message": f"{question}\n{clarification}",
    })["checks"][0]
    draft = {
        "intent": "eligibility",
        "proposed_answer": "Verified results.",
        "eligibility_claims": [{
            key: check[key]
            for key in ("course_id", "status", "missing_prerequisites", "source_refs")
        }],
    }
    api = FakeKnowledgeAPI()
    graph, understanding, _, core_calls = make_graph(
        monkeypatch,
        [
            candidate(("eligibility", course_id)),
            RequestUnderstanding(
                relation_suggestion="uncertain",
                scope="unclear",
                needs_clarification=True,
                clarification_question="هل تقصد نفس الطلب؟",
            ),
            RequestUnderstanding(
                relation_suggestion="clarification",
                scope="in_scope",
                clarification_only=True,
                completed_courses_explicitly_empty=True,
            ),
        ],
        knowledge=api,
        advisor_responses=[tool_call("submit_advisor_answer_tool", draft)],
    )

    first = graph.invoke(turn(question), THREAD)
    empty = graph.invoke({"messages": []}, THREAD)
    unclear = graph.invoke(turn("ممكن توضح؟"), THREAD)
    result = graph.invoke(turn(clarification), THREAD)

    assert first["needs_clarification"] is True
    assert empty["clarification_question"] == first["clarification_question"]
    assert unclear["course_operation_outcomes"] == []
    assert result["advisor_status"] == "ready"
    assert result["checks"][0]["status"] == check["status"]
    assert len(understanding.calls) == 3
    assert len(core_calls) == 1
    assert api.calls == []


def test_ainvoke_keeps_event_loop_available_during_sync_knowledge_call(monkeypatch):
    entered = threading.Event()
    release = threading.Event()
    waited = []
    workers = []

    class BlockingFake(FakeKnowledgeAPI):
        def query(self, *args):
            workers.append(threading.get_ident())
            entered.set()
            waited.append(release.wait(timeout=5))
            return super().query(*args)

    api = BlockingFake("profile_only")
    graph, _, advisor, core_calls = make_graph(
        monkeypatch, [candidate(("course_information", COURSE_REFERENCE), syllabus=syllabus())],
        knowledge=api,
    )

    async def run():
        loop_thread = threading.get_ident()
        task = asyncio.create_task(graph.ainvoke(turn(QUESTION), THREAD))

        async def wait_for_worker():
            while not entered.is_set() and not task.done():
                await asyncio.sleep(0.005)

        try:
            await asyncio.wait_for(wait_for_worker(), timeout=3)
            assert entered.is_set()
            assert workers[0] != loop_thread
            assert not task.done()
        finally:
            release.set()
            result = await asyncio.wait_for(task, timeout=5)
        return result

    result = asyncio.run(run())

    assert waited == [True]
    assert result["course_operation_outcomes"][0]["reason_code"] == "limited_profile"
    assert advisor.calls == core_calls == []


@pytest.mark.parametrize(("question", "language"), [
    ("What topics does this course cover?", "en"),
    ("شو مواضيع هالمادة؟", "ar"),
])
def test_selected_syllabus_context_is_current_turn_only(monkeypatch, question, language):
    api = FakeKnowledgeAPI("evidence_review_pending")
    fallback = candidate(
        ("course_information", COURSE_ID),
        syllabus=syllabus(question, COURSE_ID, language=language),
    )
    monkeypatch.setattr("src.agent.intake.get_llm", lambda: FakeModel([fallback]))
    review_calls = []

    def review(course_id, question, response):
        review_calls.append((course_id, question))
        assert response["evidence"][0]["quote"] == PRIVATE_TEXT
        return {"answer_draft": PRIVATE_TEXT, "citations": [PRIVATE_TEXT]}

    graph = workflow.build_advisor_graph(knowledge=api, review_candidate=review)
    result = graph.invoke({**turn(question), "selected_course_id": COURSE_ID}, THREAD)
    assert api.calls == [(COURSE_ID, question, language)]
    assert review_calls == [(COURSE_ID, question)]
    assert result["course_operation_outcomes"][0]["status"] == "blocked"
    assert result["checks"] == result["retrieved_evidence"] == []
    assert "selected_course_id" not in result
    assert PRIVATE_TEXT not in repr(result)
    assert PRIVATE_TEXT not in repr(graph.get_state(THREAD).values)

    followup = graph.invoke(turn(question), THREAD)
    assert followup["needs_clarification"]
    assert len(api.calls) == 1


@pytest.mark.parametrize(("selected", "question"), [
    ("9999999", "What topics does this course cover?"),
    (114150, "What topics does this course cover?"),
    ("0114150", "Compare this course with 0142211."),
    ("0114150", "Does this course cover topics and can I register?"),
    ("0114150", "ما محتوى هذه المادة و0142211؟"),
])
def test_selected_context_fails_closed_for_unknown_or_ambiguous_reference(selected, question):
    api = FakeKnowledgeAPI()
    graph = workflow.build_advisor_graph(knowledge=api)
    result = graph.invoke({**turn(question), "selected_course_id": selected}, THREAD)
    assert result["needs_clarification"]
    assert not result["checks"]
    assert not api.calls


def test_explicit_course_takes_precedence_and_review_hook_failure_is_safe():
    api = FakeKnowledgeAPI("evidence_review_pending")

    def review(*args):
        raise RuntimeError(PRIVATE_TEXT)

    graph = workflow.build_advisor_graph(knowledge=api, review_candidate=review)
    question = "شو مواضيع مادة 0114150؟"
    result = graph.invoke({**turn(question), "selected_course_id": "0142211"}, THREAD)
    assert api.calls == [(COURSE_ID, question, "ar")]
    assert result["course_operation_outcomes"][0]["reason_code"] == "review_required"
    assert PRIVATE_TEXT not in repr(result)
