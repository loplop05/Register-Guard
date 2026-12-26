"""Unseen engineering paraphrases with independently specified expected fields."""

import pytest

from src.api.advisor_guidance import guidance
from src.api.schemas import AdvisorStudentPlan


@pytest.fixture
def plan():
    return AdvisorStudentPlan(
        completed_course_ids=["0112120"], desired_course_ids=["0112220"],
        academic_context={"completed_passed_credit_hours": 27, "exempted_course_ids": ["0120001"]},
    )


@pytest.mark.parametrize(("question", "fragments"), [
    ("How many credits have I earned so far?", ["27", "reported"]),
    ("قديش معي ساعات ناجحة؟", ["27", "المصرح"]),
    ("شو my passed credit hours؟", ["27"]),
    ("Which courses would you recommend for next term?", ["Options to review"]),
    ("شو بتنصحني آخذ الفصل الجاي؟", ["خيارات للمراجعة"]),
    ("What are the prerequisites for OOP; how many credits is it?", ["0112120", "0112220", "Recorded credits: 3"]),
    ("How many credits does OOP carry; what does it unlock?", ["Recorded credits: 3", "0112212"]),
    ("Can I take OOP? I haven't completed Programming Principles.", ["Update the shared plan"]),
    ("Which prerequisite is missing after sharing my plan?", ["0112220", "Core status: eligible", "No missing prerequisites"]),
])
def test_unseen_shared_plan_paraphrase(plan, question, fragments):
    reply = guidance(question, student_plan=plan)
    assert reply and all(fragment in reply.text for fragment in fragments)


def test_missing_hours_stay_unknown_and_opt_out_never_uses_plan():
    empty_hours = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=[])
    query = "How many credits have I earned?"
    assert "unknown" in guidance(query, student_plan=empty_hours).text
    assert "Share your current plan" in guidance(query).text


def test_explicit_topic_switch_and_ambiguous_previous_course():
    result = guidance("How many credits is Machine Learning; what are its prerequisites?", "0112220")
    assert result.explicit_course == "0142232" and "0142210" in result.text and "0112120" not in result.text
    ambiguous = guidance("What are the prerequisites for OOP and Data Structures; how many credits is it?")
    assert "Which course do you mean?" in ambiguous.text


def test_prewarm_initializes_once_without_model_calls(monkeypatch):
    from src.knowledge import rg08_api
    instance = rg08_api.KnowledgeAPI("unused")
    created = []
    monkeypatch.setattr(instance, "_load", lambda: {"chunks": []})
    monkeypatch.setattr(rg08_api, "Retriever", lambda *args, **kwargs: created.append(object()) or created[-1])
    monkeypatch.setattr(rg08_api.pipeline, "run_with_recovery",
                        lambda *args: pytest.fail("Prewarming must not generate content"))
    instance.prepare()
    instance.prepare()
    assert len(created) == 1
