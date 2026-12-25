"""Human acceptance and separate bilingual engineering paraphrases."""
import re

import pytest

from src.api.advisor_guidance import guidance
from src.api.schemas import AdvisorStudentPlan

COMPLETED = ["0120001", "0125130", "0112120", "0101101", "0101140"]
DESIRED = ["0112220", "0112212", "0142230", "0142232", "0420101"]
PLAN = AdvisorStudentPlan(completed_course_ids=COMPLETED, desired_course_ids=DESIRED,
    academic_context={"completed_passed_credit_hours": 12, "is_final_semester": "no"})
QUESTIONS = [
    "أنا طالب جديد ومحتار شو أنزل أول فصل، كيف ممكن تساعدني؟",
    "شو المواد اللي أنا مخلصها حسب خطتي الحالية؟",
    "كم ساعة ناجحة عندي؟",
    "شو المتطلبات الناقصة عندي حسب خطتي؟",
    "اقترحلي مواد مناسبة بناءً على المواد اللي خلصتها.",
    "طيب لو خلصت البرمجة الكينونية، شو بتغير بخطتي؟",
]


@pytest.mark.parametrize("case", range(6), ids=[f"UAT-{x:02}" for x in range(1, 7)])
def test_human_acceptance(case):
    reply = guidance(QUESTIONS[case], student_plan=PLAN if case else None)
    assert reply is not None and reply.kind == "answer"
    ids = set(re.findall(r"\b[0-9]{7}\b", reply.text))
    if case == 0:
        assert {"المخطط", "المتطلبات السابقة", "نتائج المستوى"} <= set(re.findall(r"المخطط|المتطلبات السابقة|نتائج المستوى", reply.text))
        assert not ids
    elif case == 1:
        assert ids == set(COMPLETED)
    elif case == 2:
        assert reply.text.endswith(": 12.") and not ids
    elif case == 3:
        assert {"0112212", "0112220", "0142232", "0142210"} <= ids
        assert reply.text.count("المتطلبات السابقة الموثقة غير المستوفاة") == 2
        assert "أي مقرر تقصد" not in reply.text
    elif case == 4:
        assert ids - set(COMPLETED) and not ids.intersection(DESIRED)
        assert reply.text.count("الساعات المعتمدة المسجلة") == 3
        assert "المتطلبات السابقة" in reply.text
    else:
        assert {"0112220", "0112212"} <= ids and "تم استيفاء" in reply.text
        assert "لم تتغير" in reply.text and PLAN.completed_course_ids == COMPLETED


@pytest.mark.parametrize(("question", "use_plan", "expected_ids", "text"), [
    ("بدي أرتب أول فصل بالجامعة، من وين أبدأ؟", False, set(), "المخطط"),
    ("اعرض المقررات التي أتممتها", True, set(COMPLETED), "كمكتملة"),
    ("شو الcourses اللي حاطها ضمن خطتي المرغوبة؟", True, set(DESIRED), "المرغوبة"),
    ("How many credits have I earned so far?", True, set(), ": 12."),
    ("كم ساعة ناجحة حسب خطتي؟", False, set(), "شارك خطتك"),
    ("كم credits مادة كينونية؟", False, {"0112220"}, ": 3."),
    ("كم credits مادة الكينونية؟", False, {"0112220"}, ": 3."),
    ("What are the prerequisites of 9999999?", False, {"9999999"}, "not in the reviewed catalog"),
    ("Can I take OOP? I haven't completed Programming Principles.", True, set(), "Update the shared plan"),
    ("What are the prerequisites for OOP and Data Structures; how many credits is it?", False,
     {"0112120", "0112220", "0112212"}, "Which course do you mean?"),
])
def test_independently_written_paraphrases(question, use_plan, expected_ids, text):
    reply = guidance(question, student_plan=PLAN if use_plan else None)
    assert reply
    assert set(re.findall(r"\b[0-9]{7}\b", reply.text)) == expected_ids
    assert text in reply.text


def test_previously_passing_personalized_questions():
    desired = guidance("شو المواد اللي اخترتها للفصل القادم؟", student_plan=PLAN)
    assert desired.kind == "answer"
    assert set(re.findall(r"\b[0-9]{7}\b", desired.text)) == set(DESIRED)
    explanation = guidance("ليش أنا مش مؤهل لمادة تراكيب البيانات؟", student_plan=PLAN)
    assert explanation.kind == "answer"
    assert set(re.findall(r"\b[0-9]{7}\b", explanation.text)) == {"0112212", "0112220"}


def test_missing_prerequisites_distinguish_unsupplied_final_semester():
    unknown = AdvisorStudentPlan(completed_course_ids=COMPLETED, desired_course_ids=DESIRED)
    reply = guidance(QUESTIONS[3], student_plan=unknown)
    assert reply.kind == "answer"
    assert "شروط غير معروفة: الفصل الأخير." in reply.text
    assert "شروط أخرى غير مستوفاة: الفصل الأخير." not in reply.text


def test_semantic_classifier_sends_only_public_cues(monkeypatch):
    from src.api import advisor_intents

    class RecordingModel:
        model_name = "synthetic"
        openai_api_key = "test-only"

        def __init__(self, **kwargs):
            if kwargs:
                assert kwargs["timeout"] == 8 and kwargs["max_retries"] == 0

        def with_structured_output(self, schema, *, method, include_raw=False):
            assert schema is advisor_intents.IntentDecision
            assert method == "function_calling"
            assert include_raw is True
            return self

        def bind(self, **kwargs):
            return self

        def invoke(self, messages):
            assert messages[-1] == ("human", "first term organize classes")
            return {"intent": "planning"}

    monkeypatch.setattr(advisor_intents, "get_llm", RecordingModel)
    result = advisor_intents.classify_intent("first term organize classes: someone@example.invalid 12345678")
    assert result == "planning"
    assert advisor_intents.contains_private_details("student id 12345678")
