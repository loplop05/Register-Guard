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

def test_jordanian_followup_retains_requested_operation():
    assert academic_operation("طيب شو مخرجاتها؟") == AcademicOperation.OUTCOMES
    assert academic_operation("احكيلي عن مواضيعها") == AcademicOperation.TOPICS


def test_arabic_rendering_maps_exact_evidence_instead_of_generic_translation(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    question = Question.parse("0114150", "ما مخرجات التعلم؟", "ar")
    item = {"course_id": "0114150", "section_id": "03",
            "active_pdf_sha256": "fdc8b0d3b97e74fc8a7df18b8ca57d6b1ed57311539a8a0871bb09f449f3ccb9",
            "original_source_sha256": "2befce79dbd0073c8f29448634c75467d1ccf1dd1fa66ca727ce89b0572e3aba",
            "quote": "K3 Understand copyright/intellectual property and the consequences of infringement."}
    monkeypatch.setattr(candidate, "_translate_group", lambda *_: [])
    translated = candidate.compose_section(question, [item])
    assert translated["coverage"] == "full"
    assert translated["claims"] == [
        {"text": "K3 فهم حقوق النشر والملكية الفكرية وتبعات انتهاكها.", "evidence": [1],
         "kind": "project_translation"},
    ]
    assert candidate.compose_section(question, [item | {"quote": "Changed English evidence."}])["coverage"] == "none"
    assert candidate.compose_section(question, [item | {"course_id": "0142441"}])["coverage"] == "none"
    focus = Question.parse("0114150", "هل يشمل المقرر موضوع الملكية الفكرية؟", "ar")
    assert candidate._focused_scope(focus, [item], model=lambda *_args, **_kwargs: pytest.fail("no model needed")) == [item]


def test_broad_private_review_checks_sections_without_loading_encoder(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    course = "0101221"
    reviewer = candidate.AcademicReviewer.__new__(candidate.AcademicReviewer)
    reviewer.chunks = {}
    monkeypatch.setattr(reviewer, "prepare", lambda: (_ for _ in ()).throw(AssertionError("unexpected encoder initialization")))
    question = Question.parse(course, "What topics does the course cover?", "en")
    assert reviewer._scope(question, [], {"02"}) == ([], [], False)


def test_source_only_literal_topic_avoids_encoder_initialization(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    course = "0114150"
    reviewer = candidate.AcademicReviewer.__new__(candidate.AcademicReviewer)
    reviewer.chunks = {
        "matching": {"course_id": course, "section_id": "02",
                     "text": "The course discusses intellectual property and professional ethical issues."},
        "other": {"course_id": "0142443", "section_id": "02",
                  "text": "This unrelated course also mentions intellectual property."},
    }
    monkeypatch.setattr(reviewer, "_verify", lambda cid, chunk, quote: {
        "course_id": cid, "section_id": chunk["section_id"], "quote": quote,
    })
    monkeypatch.setattr(reviewer, "prepare", lambda: pytest.fail("unexpected encoder initialization"))
    question = Question.parse(course, "Does course 0114150 cover intellectual property?", "en")
    evidence, hits, _ = reviewer._scope(question, [], {"02"}, literal_first=True)
    assert len(evidence) == 1 and evidence[0]["course_id"] == course and hits == []


def test_combined_topics_and_outcomes_require_both_source_sections(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    course = "0101221"
    topics = "Matrices and vector spaces are two of the main recorded topics."
    outcomes = "Students solve systems using matrices and can explain vector spaces."
    reviewer = candidate.AcademicReviewer.__new__(candidate.AcademicReviewer)
    reviewer.chunks = {
        section: {"course_id": course, "section_id": section, "text": text}
        for section, text in (("02", topics), ("03", outcomes))
    }
    monkeypatch.setattr(reviewer, "_verify", lambda cid, chunk, quote: {
        "course_id": cid, "section_id": chunk["section_id"], "quote": quote,
    })
    question = Question.parse(course, "What are the topics and learning outcomes?", "en")
    evidence, _, complete = reviewer._scope(question, [], {"02", "03"})
    assert complete and [item["quote"] for item in evidence] == [topics, outcomes]
    evidence, _, complete = reviewer._scope(question, [], {"03"})
    assert not complete and [item["quote"] for item in evidence] == [outcomes]


def test_research_index_fingerprint_does_not_replace_evaluated_pin(tmp_path, monkeypatch):
    import hashlib
    import json
    import pytest
    from src.knowledge import rg08_api
    from src.knowledge.rg08_academic_review import RecoveredCandidateAPI

    path = tmp_path / "candidate.json"
    raw = json.dumps({"synthetic": True}).encode()
    path.write_bytes(raw)
    monkeypatch.setattr(RecoveredCandidateAPI, "index_sha256", hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(rg08_api, "check", lambda index: {"chunks": 486})
    assert RecoveredCandidateAPI(path)._load() == {"synthetic": True}
    with pytest.raises(ValueError, match="Index differs"):
        rg08_api.KnowledgeAPI(path)._load()
    path.write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="Index differs"):
        RecoveredCandidateAPI(path)._load()


def test_native_arabic_topic_recovers_only_supported_partial_reference(monkeypatch):
    from src.knowledge import rg08_academic_answer as candidate

    q = Question.parse("0114150", "شو بتغطي المادة بشأن الملكية الفكرية؟", "ar")
    monkeypatch.setattr(candidate, "compose", lambda *args: {"claims": [], "coverage": "none"})
    quotes = [{"quote": "يدرس المقرر الملكية الفكرية ضمن أخلاقيات المهنة."},
              {"quote": "يتناول المقرر حماية البيانات والخصوصية."}]
    result = candidate.compose_focused(q, quotes)
    assert result["coverage"] == "partial"
    assert [claim["evidence"] for claim in result["claims"]] == [[1]]


def test_recovered_reviewer_drops_technically_invalid_selector_claims(monkeypatch):
    from src.knowledge.rg08_api import KnowledgeAPI, RecoveredCandidateAPI
    from src.knowledge import rg08_evidence_validation

    valid = {"chunk_id": "valid", "active_pdf_sha256": "verified"}
    wrong = {"chunk_id": "wrong", "active_pdf_sha256": "rejected"}
    monkeypatch.setattr(KnowledgeAPI, "query", lambda *args: {
        "status": "evidence_review_pending", "evidence": [valid, wrong],
    })
    monkeypatch.setattr(RecoveredCandidateAPI, "_load", lambda _: {})
    monkeypatch.setattr(rg08_evidence_validation, "validate_evidence", lambda *args, **kwargs: {
        "technical_integrity": "verified" if args[3] is valid else "rejected",
    })
    result = RecoveredCandidateAPI("synthetic").query("0101221", "What topics are covered?", "en")
    assert result["evidence"] == [valid]
    assert result["source_versions"] == ["verified"]


def test_recovered_retrieval_pool_excludes_rejected_chunks(monkeypatch):
    from src.knowledge import rg08_api, rg08_evidence_validation

    valid = {"course_id": "0101221", "chunk_id": "verified", "text": "Source A"}
    invalid = {"course_id": "0101221", "chunk_id": "rejected", "text": "Source B"}
    monkeypatch.setattr(rg08_evidence_validation, "validate_evidence", lambda *args, **kwargs: {
        "technical_integrity": "verified" if args[3]["chunk_id"] == "verified" else "rejected",
    })
    monkeypatch.setattr(rg08_api, "Retriever", lambda chunks, **kwargs: chunks)
    api = rg08_api.RecoveredCandidateAPI("synthetic")
    api._prepare_retriever({"chunks": [valid, invalid]})
    assert api._retriever == [valid]


def test_objective_and_combined_knowledge_skill_scopes_are_exact():
    from src.knowledge.rg08_academic_answer import _broad_quotes

    chunk = {"text": "CEO1 Introduce documented techniques. K1 Explain core concepts. S1 Apply relevant methods. C1 Work in teams."}
    operation = AcademicOperation.OUTCOMES
    assert _broad_quotes(chunk, operation, "اشرحلي أهداف المادة", "ar") == ["CEO1 Introduce documented techniques."]
    assert _broad_quotes(chunk, operation, "What are the knowledge and skills?", "en") == [
        "K1 Explain core concepts.", "S1 Apply relevant methods.",
    ]
    assert _broad_quotes({"text": "K1 Explain core concepts."}, operation, "Course objectives", "en") == []
    assert academic_operation("شو رح أتعلم فيها؟") == AcademicOperation.OVERVIEW


def test_missing_knowledge_category_cannot_report_complete_skill_and_knowledge_scope(monkeypatch):
    from src.knowledge.rg08_academic_answer import AcademicReviewer, Question

    reviewer = AcademicReviewer.__new__(AcademicReviewer)
    chunk = {"course_id": "0114150", "section_id": "03", "text": "S1 Apply relevant methods."}
    reviewer.chunks = {"example": chunk}
    monkeypatch.setattr(reviewer, "_verify", lambda cid, row, quote: {"section_id": "03", "quote": quote})
    question = Question.parse("0114150", "What are the knowledge and skills?", "en")
    evidence, _, complete = reviewer._scope(question, [], {"03"})
    assert evidence and not complete


def test_recovered_snapshot_cannot_insert_or_remove_scope(monkeypatch, tmp_path):
    import pytest
    from src.knowledge import rg08_api, rg08_verified_snapshot as snapshot

    row = {"course_id": "0114150", "chunk_id": "verified"}
    index = {"chunks": [row], "course_profiles": {"0114150": {}}}
    api = rg08_api.RecoveredCandidateAPI("synthetic")
    projection = tmp_path / "candidate-projection.json"
    monkeypatch.setenv("RG08_VERIFIED_SNAPSHOT", str(projection))
    monkeypatch.setattr(snapshot, "verified_chunks", lambda *args: [row])
    monkeypatch.setattr(rg08_api, "Retriever", lambda chunks, **kwargs: chunks)
    projection.write_bytes(snapshot.snapshot_bytes(index, api.index_sha256, []))
    with pytest.raises(ValueError, match="does not match"):
        api._prepare_retriever(index)
    projection.write_bytes(snapshot.snapshot_bytes(index, api.index_sha256, [row]))
    api._prepare_retriever(index)
    assert api._retriever == [row]


def test_course_title_skill_word_does_not_narrow_outcomes():
    from src.knowledge.rg08_academic_answer import _broad_quotes

    chunk = {"text": "K1 Explain key concepts. S1 Apply appropriate guidance."}
    question = "ما مخرجات التعلم لمادة مهارات الاتصال وأخلاقيات المهنة؟"
    assert _broad_quotes(chunk, AcademicOperation.OUTCOMES, question, "ar") == [
        "K1 Explain key concepts.", "S1 Apply appropriate guidance.",
    ]


def test_explicit_objectives_and_outcomes_keep_both_types():
    from src.knowledge.rg08_academic_answer import _broad_quotes

    chunk = {"text": "CEO1 Introduce professional practice. K1 Explain key concepts."}
    question = "What are the course objectives and learning outcomes?"
    assert _broad_quotes(chunk, AcademicOperation.OUTCOMES, question, "en") == [
        "CEO1 Introduce professional practice.", "K1 Explain key concepts.",
    ]
