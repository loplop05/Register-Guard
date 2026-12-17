"""Structural coverage and fail-closed checks for the restricted reviewer."""
from src.knowledge.academic_request import AcademicOperation, academic_operation, syllabus_query
from src.knowledge.rg08_academic_answer import Question, compose


def test_academic_request_normalizes_scope_but_keeps_explicit_topic():
    assert academic_operation("شو المهارات اللي رح أكتسبها في المادة؟") == AcademicOperation.OUTCOMES
    assert academic_operation("What mathematical concepts are covered in Linear Algebra?") == AcademicOperation.TOPICS
    assert academic_operation("شو الـLearning Outcomes للمادة؟") == AcademicOperation.OUTCOMES
    focus = "Which concepts are related to gradient descent?"
    assert academic_operation(focus) == AcademicOperation.FOCUSED
    assert syllabus_query(focus, AcademicOperation.FOCUSED, "en") == focus


def test_model_cannot_cite_missing_evidence_and_partial_claim_survives():
    class Review:
        def __init__(self):
            self.calls = 0

        def __call__(self, prompt, schema, *, timeout):
            self.calls += 1
            if self.calls == 1:
                return '{"claims":[{"text":"The course covers matrices.","evidence":[1]},' \
                       '{"text":"The course covers orbital mechanics.","evidence":[99]}]}'
            assert "orbital mechanics" not in prompt
            return '{"supported":[1],"coverage":"partial"}'

    question = Question.parse("0101221", "What mathematical concepts are covered?", "en")
    result = compose(question, [{"quote": "Matrices and their operations", "section_id": "02"}], model=Review())
    assert result["coverage"] == "partial"
    assert result["claims"] == [{"text": "The course covers matrices.", "evidence": [1]}]


def test_overview_full_requires_all_verified_scope_and_invalid_judgment_abstains():
    question = Question.parse("0101221", "What are its main topics?", "en")
    evidence = [{"quote": "Matrices", "section_id": "02"}, {"quote": "Vector spaces", "section_id": "02"}]
    draft = '{"claims":[{"text":"Matrices are covered.","evidence":[1]}]}'
    for verdict, coverage in (('{"supported":[1],"coverage":"full"}', "partial"),
                              ('{"supported":[99],"coverage":"full"}', "none")):
        replies = iter((draft, verdict))
        result = compose(question, evidence, model=lambda *a, **kw: next(replies))
        assert result["coverage"] == coverage


def test_language_mismatch_abstains_without_inventing_translation():
    question = Question.parse("0101221", "شو المواضيع؟", "ar")
    result = compose(
        question, [{"quote": "Matrices", "section_id": "02"}],
        model=lambda *a, **kw: '{"claims":[{"text":"Matrices are covered.","evidence":[1]}]}',
    )
    assert not result["claims"]



def test_arabic_summary_counts_as_partial_and_translation_stays_a_proposal(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    english = "The description covers indexes and evaluation."
    arabic = "ملخّص تحريري: يتناول المساق الفهارس."
    source = {"text": english + " " + arabic, "section_id": "02"}
    question = Question.parse("0142335", "شو مواضيع المادة؟", "ar")
    quotes = candidate._broad_quotes(source, question.operation, question.text, question.language)
    assert quotes == [arabic, english]
    monkeypatch.setattr(candidate, "_translate_group", lambda *args: [{"text": "الفهارس والتقييم", "evidence": [2]}])
    result = candidate.compose_section(question, [{"quote": item, "section_id": "02"} for item in quotes])
    assert result["coverage"] == "partial"
    assert [item["evidence"] for item in result["claims"]] == [[1]]
    assert [item["evidence"] for item in result["translation_proposals"]] == [[2]]


def test_explicit_explanation_subject_keeps_supported_evidence_without_inventing_steps():
    from src.knowledge import rg08_academic_answer as candidate

    question = Question.parse("0101221", "According to the syllabus, how are Gaussian elimination and matrix inverses used?", "en")
    evidence = [
        {"quote": "The course uses Gaussian elimination and matrix inverses to solve linear systems.", "section_id": "03"},
        {"quote": "The course introduces vector spaces.", "section_id": "02"},
    ]
    scoped = candidate._focused_scope(question, evidence)
    assert scoped == evidence[:1]
    answer = candidate.compose_focused(question, scoped)
    assert answer["coverage"] == "partial"
    assert answer["claims"][0]["text"] == evidence[0]["quote"]
