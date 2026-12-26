"""Development acceptance against the real reviewed catalog and rules."""

import json
from pathlib import Path

import pytest

from src.api.advisor_guidance import InvalidStudentPlan, guidance
from src.api.schemas import AdvisorStudentPlan
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility


def _core_checks_for(plan, course_ids):
    courses, rules = load_catalog()
    facts = plan.academic_context.model_dump(exclude_none=True, exclude_unset=True) if plan.academic_context else {}
    return check_eligibility(plan.completed_course_ids, course_ids, courses, rules, academic_context=facts)


def _assert_core_report(text, checks):
    for check in checks:
        status = check["status"]
        reason = check["reason"]
        if "نتيجة فحص الأهلية" in text:
            labels = {"eligible": "مؤهل حسب القواعد المراجعة", "ineligible": "غير مؤهل حسب القواعد المراجعة",
                      "needs_review": "تحتاج الأهلية إلى مراجعة", "already_completed": "المتطلب مستوفى"}
            assert f"نتيجة فحص الأهلية: {labels[status]}." in text
            assert "السبب:" in text and all(cid in text for cid in check["missing_prerequisites"])
            assert status not in text and reason not in text
        else:
            assert f"Core status: {status}." in text
            assert f"Core reason: {reason}" in text


@pytest.mark.parametrize("question", ["شو رأيك بالمواد اللي اخترتها؟", "How does my course selection look?"])
def test_plan_feedback_uses_current_core_snapshot(question):
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220", "0112212"])
    reply = guidance(question, student_plan=plan)
    assert reply.kind == "answer"
    assert all(cid in reply.text for cid in ("0112220", "0112212"))
    assert "0112220" in reply.text.splitlines()[-1]
    assert guidance(question).kind == "clarification"


@pytest.mark.parametrize("question", ["Build a 15-credit semester plan", "بدي فصل ١٥ ساعة بس ما يكون كثير صعب"])
def test_credit_target_is_a_jointly_checked_proposal(question):
    import re
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220", "0112212"])
    reply = guidance(question, student_plan=plan)
    assert reply.kind == "answer"
    proposed = re.findall(r"\((\d{7})\) —", reply.text)
    assert proposed and "0112212" not in proposed
    assert all(item["status"] == "eligible" for item in _core_checks_for(plan, proposed))
    courses, _ = load_catalog()
    assert sum(courses[cid]["credits"] for cid in proposed) == 15
    if "صعب" in question:
        assert "صعوبة" in reply.text


def test_hypothetical_followup_uses_focused_course_without_mutating_plan():
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220", "0112212"])
    before = plan.model_dump()
    reply = guidance("لو نجحت بهاي المادة شو بفتحلي الفصل الجاي؟", previous_course_id="0112220", student_plan=plan)
    assert reply.kind == "answer" and "0112212" in reply.text and "افتراض" in reply.text
    assert plan.model_dump() == before
    assert guidance("لو نجحت بهاي المادة شو بفتحلي الفصل الجاي؟", student_plan=plan).kind == "clarification"


@pytest.mark.parametrize("question", ["ما مخرجات تعلم مقرر 0101221؟", "شو مهارات تطبيقات التعلم الآلي 0142436؟"])
def test_fresh_arabic_academic_intent(question):
    from src.knowledge.academic_request import AcademicOperation, academic_operation
    assert academic_operation(question) == AcademicOperation.OUTCOMES


def test_arabic_plan_recommends_an_eligible_missing_prerequisite():
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112212"])
    reply = guidance("طيب شو البديل المناسب؟", student_plan=plan)
    assert "0112220" in reply.text and "0112212" in reply.text
    assert "متطلبًا ناقصًا" in reply.text
    assert _core_checks_for(plan, ["0112220"])[0]["status"] == "eligible"
    hypothetical = guidance("لو نجحت بهاي المادة شو بفتحلي الفصل الجاي؟",
                            previous_course_id="0112220", student_plan=plan)
    assert "الأهلية في هذا الافتراض: مؤهل" in hypothetical.text
    assert "Core" not in hypothetical.text and "eligible" not in hypothetical.text


def test_plan_change_replaces_stale_conversation_context(monkeypatch):
    from src.api import advisor_runtime
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    old = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220"])
    new = AdvisorStudentPlan(completed_course_ids=["0112220"], desired_course_ids=["0112212"])
    cid, _ = advisor_runtime.ask_with_presentation("Can I take 0112220?", None, owner="synthetic", student_plan=old)
    _, reply = advisor_runtime.ask_with_presentation("شو صار رأيك هسا؟", cid, owner="synthetic", student_plan=new)
    assert reply.kind == "answer" and "0112212" in reply.text and "0112220" not in reply.text
    _, followup = advisor_runtime.ask_with_presentation("What am I missing?", cid, owner="synthetic", student_plan=new)
    _assert_core_report(followup.text, _core_checks_for(new, ["0112212"]))
    assert "0112212" in followup.text.splitlines()[0]
    _, private = advisor_runtime.ask_with_presentation("Which courses did I select?", cid, owner="synthetic")
    assert private.kind == "clarification" and "0112212" not in private.text


@pytest.mark.parametrize("followup", [
    "Compare those two courses; which suits my plan?",
    "Which of the two fits my schedule?",
])
def test_compare_then_plan_fit_keeps_both_courses(monkeypatch, followup):
    from src.api import advisor_runtime
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    pair = ["0112220", "0112212"]
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=pair)
    cid = None
    for question in ("Compare 0112220 and 0112212.", "Which of these two courses can I take?", followup):
        cid, reply = advisor_runtime.ask_with_presentation(question, cid, owner="synthetic", student_plan=plan)
        assert reply.kind == "answer"
        assert all(course in reply.text for course in pair)
    _assert_core_report(reply.text, _core_checks_for(plan, pair))


@pytest.mark.parametrize("question,kind", [
    ("مرحبا، شو بتقدر تساعدني فيه؟", "answer"),
    ("Hello! How can you help me?", "answer"),
    ("What is the final exam date for 0114150?", "unsupported"),
    ("متى امتحان 0114150؟", "unsupported"),
])
def test_simple_introduction_and_unavailable_schedule_need_no_model(monkeypatch, question, kind):
    from src.api import advisor_runtime
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda: pytest.fail("Unexpected model call"))
    _, result = advisor_runtime.ask_with_presentation(question, None, owner="synthetic")
    assert result.kind == kind and result.presentation is None


def test_la01_prerequisite_answer_shows_core_status_only_with_current_plan():
    question = "شو لازم أكون مخلص قبل ما أنزل 0112220؟"
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220"])
    with_plan = guidance(question, student_plan=plan)
    assert with_plan and with_plan.kind == "answer"
    check, = _core_checks_for(plan, ["0112220"])
    assert check["status"] == "eligible"
    _assert_core_report(with_plan.text, [check])
    assert "0112120" in with_plan.text
    assert "موافقة تسجيل رسمية" in with_plan.text

    without_plan = guidance(question)
    assert without_plan and "0112120" in without_plan.text
    assert "Core status" not in without_plan.text and "حالة Core" not in without_plan.text


def test_core_followups_keep_the_plan_and_switch_course(monkeypatch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    plan = AdvisorStudentPlan(completed_course_ids=["0125130"], desired_course_ids=["0112220"])
    conversation, first = advisor_runtime.ask_with_presentation(
        "Can I take 0112220?", None, owner="synthetic", student_plan=plan
    )
    assert first.kind == "answer"
    _assert_core_report(first.text, _core_checks_for(plan, ["0112220"]))
    _, missing = advisor_runtime.ask_with_presentation(
        "What am I missing?", conversation, owner="synthetic", student_plan=plan
    )
    assert missing.kind == "answer" and "0112120" in missing.text
    _assert_core_report(missing.text, _core_checks_for(plan, ["0112220"]))

    switched = AdvisorStudentPlan(completed_course_ids=["0125130"], desired_course_ids=["0142433"])
    _, second = advisor_runtime.ask_with_presentation(
        "What about 0142433?", conversation, owner="synthetic", student_plan=switched
    )
    assert second.kind == "answer" and "0142433" in second.text
    assert "0142334" in second.text and "0112120" not in second.text
    _assert_core_report(second.text, _core_checks_for(switched, ["0142433"]))
    _, fresh = advisor_runtime.ask_with_presentation(
        "What am I missing?", None, owner="synthetic"
    )
    assert fresh.kind == "clarification"


def test_comparison_includes_distinct_core_results_only_with_plan(monkeypatch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    question = "Compare 0112220 and 0142433 for me"
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220", "0142433"])
    _, with_plan = advisor_runtime.ask_with_presentation(question, None, owner="synthetic", student_plan=plan)
    assert "Reviewed Catalog comparison" in with_plan.text
    _assert_core_report(with_plan.text, _core_checks_for(plan, ["0112220", "0142433"]))
    assert "Core status: eligible." in with_plan.text
    assert "Core status: ineligible." in with_plan.text and "0142334" in with_plan.text
    assert "0112220" in with_plan.text and "0142433" in with_plan.text
    _, without_plan = advisor_runtime.ask_with_presentation(question, None, owner="synthetic")
    assert "Reviewed Catalog comparison" in without_plan.text
    assert "Not eligible" not in without_plan.text
    assert "Core status: eligible" not in without_plan.text


@pytest.mark.parametrize(("first", "missing", "switch"), [
    ("Can I take 0112220?", "What am I missing?", "What about 0142433?"),
    ("بقدر أنزل 0112220؟", "شو ناقصني؟", "وماذا عن 0142433؟"),
])
def test_bilingual_core_followup_keeps_current_course_only(monkeypatch, first, missing, switch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    before = AdvisorStudentPlan(completed_course_ids=["0125130"], desired_course_ids=["0112220"])
    after = AdvisorStudentPlan(completed_course_ids=["0125130"], desired_course_ids=["0142433"])
    conversation, _ = advisor_runtime.ask_with_presentation(first, None, owner="synthetic", student_plan=before)
    _, explanation = advisor_runtime.ask_with_presentation(missing, conversation, owner="synthetic", student_plan=before)
    assert explanation.kind == "answer" and "0112120" in explanation.text
    _assert_core_report(explanation.text, _core_checks_for(before, ["0112220"]))
    _, switched = advisor_runtime.ask_with_presentation(switch, conversation, owner="synthetic", student_plan=after)
    assert switched.kind == "answer" and "0142334" in switched.text
    assert "0112120" not in switched.text
    _assert_core_report(switched.text, _core_checks_for(after, ["0142433"]))


def test_omitted_selection_does_not_reappear_in_followup(monkeypatch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    question = "What topics does this course cover?"
    conversation, first = advisor_runtime.ask_with_presentation(
        question, None, "0114150", owner="synthetic"
    )
    _, second = advisor_runtime.ask_with_presentation(question, conversation, owner="synthetic")
    assert first.kind == "review" and second.kind == "clarification"


def test_core_course_switch_rejects_multiple_references_and_missing_plan(monkeypatch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220", "0142433"])
    conversation, _ = advisor_runtime.ask_with_presentation(
        "Can I take 0112220?", None, owner="synthetic", student_plan=plan
    )
    _, ambiguous = advisor_runtime.ask_with_presentation(
        "What about 0142433 and 0112220?", conversation, owner="synthetic", student_plan=plan
    )
    assert ambiguous.kind == "clarification" and "0142334" not in ambiguous.text
    _, no_plan = advisor_runtime.ask_with_presentation(
        "What about 0142433?", None, owner="synthetic"
    )
    assert "Core status: eligible" not in no_plan.text

    resumed, _ = advisor_runtime.ask_with_presentation(
        "Can I take 0112220?", None, owner="other-student", student_plan=plan
    )
    _, private = advisor_runtime.ask_with_presentation(
        "What about 0142433? My GPA is 3.5", resumed, owner="other-student", student_plan=plan
    )
    assert "Core status: eligible" not in private.text and "0142334" not in private.text
    _, without_context = advisor_runtime.ask_with_presentation(
        "What am I missing?", resumed, owner="other-student"
    )
    assert without_context.kind == "clarification"
    _, after_gap = advisor_runtime.ask_with_presentation(
        "What about 0142433?", resumed, owner="other-student", student_plan=plan
    )
    assert after_gap.text.strip().endswith("(0142433)")


def test_explicit_catalog_request_does_not_inherit_eligibility_intent(monkeypatch):
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220"])
    conversation, _ = advisor_runtime.ask_with_presentation(
        "Can I take 0112220?", None, owner="synthetic", student_plan=plan
    )
    _, credits = advisor_runtime.ask_with_presentation(
        "What about 0142433 credits?", conversation, owner="synthetic", student_plan=plan
    )
    assert "Recorded credits: 3" in credits.text
    assert "Core status" not in credits.text and "0142334" not in credits.text


CASES = json.loads(
    (Path(__file__).parents[1] / "data/demo/advisor_product_cases.json").read_text(encoding="utf-8")
)


@pytest.mark.parametrize("case,question,kind,expected", CASES, ids=[case[0] for case in CASES])
def test_manual_regression(case, question, kind, expected):
    reply = guidance(question)
    assert reply is not None and reply.kind == kind
    assert all(fragment in reply.text for fragment in expected)


@pytest.mark.parametrize(("question", "course", "previous", "expected"), [
    ("What are its prerequisites?", "0142232", None, ["0142232", "0142210"]),
    ("What does it unlock?", None, "0112120", ["0112220", "0125220", "0142220"]),
    ("How many credits does it have?", None, "0142232", ["0142232", ": 3"]),
    ("What are its prerequisites?", "0142232", "0112220", ["0112220", "0112120"]),
    ("What about OOP?", "0142232", None, ["0112220"]),
    ("Give the indirect prerequisites for Data Structures.", None, None, ["0112120", "0125130"]),
    ("What credits does nueral have?", None, None, ["0142442", ": 3"]),
    ("شو prerequisites مادة Machine Learning؟", None, None, ["0142232", "0142210"]),
    ("Compare Data Structures and OOP.", None, None, ["0112212", "0112220", "0112120", "Recorded credits"]),
    ("What prerequisites and syllabus topics does OOP have?", None, None, ["0112120", "remain under academic review"]),
    ("What courses unlock when I finish 9999999?", "0112120", None, ["9999999", "not in the reviewed catalog"]),
])
def test_unseen_catalog_requests(question, course, previous, expected):
    reply = guidance(question, course, previous)
    assert reply and all(fragment in reply.text for fragment in expected)
    if "OOP?" in question:
        assert "0142232" not in reply.text


def test_personalized_context_is_explicit_current_and_hypothetical():
    old = AdvisorStudentPlan(completed_course_ids=["0125130"], desired_course_ids=["0112220"])
    new = AdvisorStudentPlan(completed_course_ids=["0125130", "0112120"], desired_course_ids=["0112220"])
    assert "Share your current plan" in guidance("Which courses have I completed?").text
    assert "0125130" in guidance("Which courses have I completed?", student_plan=old).text
    assert "0112220" in guidance("Which courses did I select?", student_plan=old).text
    missing = guidance("Which prerequisites am I missing?", student_plan=old).text
    assert "0112120" in missing and "Missing verified prerequisites" in missing
    eligible = guidance("Can I take OOP?", student_plan=new).text
    _assert_core_report(eligible, _core_checks_for(new, ["0112220"]))
    assert "0112120" in eligible and "Missing verified prerequisites" not in eligible
    hypothetical = guidance("What if I complete Programming Principles?", student_plan=old).text
    assert "Hypothetical only" in hypothetical
    assert "Conditional Core status: eligible." in hypothetical
    assert "official registration approval" in hypothetical
    assert old.completed_course_ids == ["0125130"]
    assert "Update the shared plan" in guidance("Can I take OOP? I completed Programming Principles.", student_plan=old).text
    assert "Options to review" in guidance("What alternative courses can I consider?", student_plan=old).text
    invalid = AdvisorStudentPlan(completed_course_ids=["9999999"], desired_course_ids=[])
    with pytest.raises(InvalidStudentPlan):
        guidance("Which courses have I completed?", student_plan=invalid)


@pytest.fixture(scope="module")
def catalog():
    return load_catalog()


def _core(catalog, desired, completed=(), **facts):
    return check_eligibility(list(completed), desired, *catalog, academic_context=facts)


def test_core_manual_baseline_and_changed_selection(catalog):
    completed = ["0120001", "0125130", "0101101", "0101140"]
    desired = ["0112120", "0112220", "0142230", "0142232", "0420101"]
    before = _core(catalog, desired, completed)
    assert [row["status"] for row in before] == ["eligible", "ineligible", "eligible", "ineligible", "needs_review"]
    assert before[1]["missing_prerequisites"] == ["0112120"]
    assert before[3]["missing_prerequisites"] == ["0142210"]
    assert [row["status"] for row in _core(catalog, desired[1:], [*completed, "0112120"])] == [
        "eligible", "eligible", "ineligible", "needs_review",
    ]


@pytest.mark.parametrize(("fact", "status"), [("unknown", "needs_review"), ("no", "ineligible"), ("yes", "eligible")])
def test_c03_final_semester(catalog, fact, status):
    result, = _core(catalog, ["0420101"], is_final_semester=fact)
    assert result["status"] == status
    assert [item["code"] for item in result.get("unmet_conditions", [])] == ([] if fact == "yes" else ["final_semester"])


@pytest.mark.parametrize(("hours", "approval", "status", "condition"), [
    (89, "yes", "ineligible", "completed_passed_credit_hours"),
    (89, "no", "ineligible", "department_approval"),
    (89, "unknown", "ineligible", "department_approval"),
    (90, "yes", "eligible", None),
    (90, "no", "ineligible", "department_approval"),
    (90, "unknown", "needs_review", "department_approval"),
])
def test_c04_field_training(catalog, hours, approval, status, condition):
    result, = _core(catalog, ["0142490"], completed_passed_credit_hours=hours, department_approvals={"0142490": approval})
    assert result["status"] == status
    codes = [item["code"] for item in result.get("unmet_conditions", [])]
    assert condition in codes if condition else not codes


@pytest.mark.parametrize(("score", "statuses"), [
    (49, ["eligible", "ineligible"]), (50, ["already_completed", "eligible"]),
    (79, ["already_completed", "eligible"]), (80, ["already_completed", "already_completed"]),
])
def test_c05_computer_placement_threshold(catalog, score, statuses):
    results = _core(catalog, ["0120001", "0125130"], placement_exam_scores={"computer": score})
    assert [item["status"] for item in results] == statuses
    if score == 49:
        assert results[1]["missing_prerequisites"] == ["0120001"]


def test_c06_major_elective_limit_without_missing_prerequisites(catalog):
    result, = _core(catalog, ["0142410"], ["0142337", "0142338", "0142339", "0142232"])
    assert result["status"] == "ineligible" and result["missing_prerequisites"] == []
    assert {item["code"] for item in result["unmet_conditions"]} == {"major_elective_limit"}
