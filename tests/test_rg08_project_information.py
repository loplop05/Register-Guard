import csv
import hashlib
import json
from pathlib import Path

import pymupdf
import pytest

from scripts.audit_rg08_project_sources import preflight

from src.knowledge import rg08_project_information as project
from src.knowledge.academic_request import AcademicOperation, academic_operation
from src.knowledge.advisor_topics import study_path


def test_project_admission_distinguishes_current_bytes_and_identity():
    row = {"course_id": "0112212", "section_id": "02", "official_university_document": False,
           "content_scope": "project_adapted_content", "text": "An educational description."}
    same = {"source": {"original_course_id": "0112212"}}
    assert project._admission(row, same, {}) is None
    assert project._admission(row, {"source": {"original_course_id": "0112120"}}, {})
    assert project._admission(row | {"section_id": "05"}, same, {})
    assert project._admission(row, same, {"0112212": "explicit review hold"})
    assert project._admission(row, same | {"source_use_authorization": {"local_display": False}}, {})


def test_project_chunks_recheck_exact_source_bindings(tmp_path):
    cid = "0112212"
    header = tmp_path / "data" / "knowledge"
    (header / "raw").mkdir(parents=True)
    (header / "metadata").mkdir()
    pdf = header / "raw" / f"{cid}.pdf"
    pdf.write_bytes(b"pinned bytes")
    meta = header / "metadata" / f"{cid}.json"
    meta.write_bytes(b"{}")
    row = {"course_id": cid}
    index = {"profiles": {cid: {"pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
             "metadata_sha256": hashlib.sha256(meta.read_bytes()).hexdigest(), "review_sha256": None}},
             "chunks": [row, {"course_id": "0112313"}]}
    assert project.course_chunks(tmp_path, index, cid) == [row]
    pdf.write_bytes(b"changed")
    assert not project.course_chunks(tmp_path, index, cid)


def test_focused_answer_abstains_and_projects_only_project_locator():
    row = {"course_id": "0112212", "section_id": "02", "active_pdf_page": 3,
           "text": "This description includes linked lists and related problem-solving methods."}
    assert not project.answer([row], "Does it cover sourdough baking?", AcademicOperation.FOCUSED, False)
    result = project.answer([row], "What topics does it cover?", AcademicOperation.TOPICS, False)
    assert "project page 3" in result[0]
    assert "original" not in result[0]


def test_jordanian_skill_request_detects_the_requested_operation():
    question = "\u0634\u0648 \u0627\u0644\u0645\u0647\u0627\u0631\u0627\u062a \u0627\u0644\u0644\u064a \u0628\u0643\u062a\u0633\u0628\u0647\u0627 \u0645\u0646 Data Structures\u061f"
    assert academic_operation(question) == AcademicOperation.OUTCOMES


def test_project_queries_select_sections_and_match_translated_terms():
    def chunk(section, page, text):
        return {"course_id": "0112212", "section_id": section, "active_pdf_page": page, "text": text}

    rows = [
        chunk("02", 2, "A description of the purpose of the course."),
        chunk("03", 3, "K1: Explain the operations supported by linked lists."),
        chunk("04", 4, "Linked lists and complexity analysis. Another part discusses stacks."),
        chunk("06", 5, "A lab implements a dynamic list."),
    ]
    topics = project.answer(rows, "What are the main topics?", AcademicOperation.TOPICS, False)
    assert "project page 4" in topics[0] and "page 2" not in topics[0]
    outcomes = project.answer(rows, "List the topics and learning outcomes.", AcademicOperation.OUTCOMES, False)
    assert len(outcomes) == 2 and "section 03" in outcomes[1]
    activities = project.answer(rows, "What practical activities are documented?", AcademicOperation.OVERVIEW, False)
    assert "project page 5" in activities[0]
    focus = project.answer(rows, "هل يغطي المقرر موضوع القوائم المترابطة؟", AcademicOperation.FOCUSED, True)
    assert focus and all("linked lists" in line.lower() for line in focus)
    assert all("stacks" not in line for line in focus)
    assert not project.answer(rows, "How do I implement linked lists?", AcademicOperation.FOCUSED, False)


def test_real_replacement_preflight_preserves_approval_boundary():
    root = Path(__file__).resolve().parents[1]
    course = "0420134"
    with (root / "data/plan/courses.csv").open(encoding="utf-8-sig", newline="") as stream:
        canonical = next(row for row in csv.DictReader(stream) if row["course_id"] == course)
    metadata = project.kb.read_json(root / f"data/knowledge/metadata/{course}.json")
    anchor = project.kb.read_json(root / project.kb.MAP_PATH)["courses"][course]
    pdf = root / f"data/knowledge/raw/{course}.pdf"
    result = preflight(pdf, metadata, anchor, canonical, {})
    assert result["candidate_chunks"] > 0 and result["bytes_and_anchors_checked"]
    assert not result["authority_verified"]
    assert "structurally_admissible" not in result["admission_checks"]
    with pytest.raises(ValueError, match="section_map_pdf_digest_mismatch"):
        preflight(pdf, metadata, anchor | {"active_pdf_sha256": "0" * 64}, canonical, {})


def test_mixed_script_career_goal_with_an_attached_arabic_prefix():
    assert study_path("شو المواد اللي بتنصحني فيها إذا بدي أشتغل بالـNLP؟")[0] == "language"


def test_reference_note_uses_only_its_bound_source_and_requested_language(tmp_path, monkeypatch):
    from src.knowledge import rg08_reference_notes as reference

    root = tmp_path / "repo"
    manifest = root / reference.MANIFEST
    manifest.parent.mkdir(parents=True)
    refs = tmp_path / "references"
    refs.mkdir()
    course = "0142232"
    source = refs / f"{course}.pdf"
    with pymupdf.open() as document:
        document.new_page().insert_text((45, 45), "Course No. 0142232 Course name Machine Learning")
        document[0].insert_text((45, 65), "The lab compares model predictions with real labels.")
        document.save(source)
    decision = {"schema": "rg08_reference_notes_v1", "scope": "local_informational_project_authored",
                "courses": {course: {
                    "url": "https://www.zuj.edu.jo/example.pdf",
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                    "version": "2021/2022", "identity_page": 1, "identity_title": "Machine Learning",
                    "notes": [{"kind": "description", "page": 1, "anchors": ["model predictions"],
                               "en": "Learners compare predicted labels with known labels.",
                               "ar": "يقارن المتعلمون الوسوم المتوقعة بالوسوم المعروفة."}],
                }}}
    manifest.write_text(json.dumps(decision), encoding="utf8")
    metadata = root / f"data/knowledge/metadata/{course}.json"
    metadata.write_text("{}", encoding="utf8")
    profiles = {course: {"status": "candidate_content",
                         "metadata_sha256": hashlib.sha256(metadata.read_bytes()).hexdigest()}}
    rows, bindings = reference.build(root, refs, profiles, {course: {}})
    index = {"chunks": rows, "reference_bindings": bindings, "profiles": profiles}
    monkeypatch.setenv("RG08_PROJECT_REFERENCE_DIR", str(refs))
    chunks = project.course_chunks(root, index, course)
    answering = project.answer(chunks, "شو المواضيع؟", AcademicOperation.TOPICS, True)
    assert len(answering) == 1 and "يقارن المتعلمون" in answering[0]
    assert "جامعة الزيتونة 2021/2022، الصفحة 1" in answering[0]
    assert not project.course_chunks(root, index, "0142442")
    denied = {course: {"source_use_authorization": {"informational_display": False}}}
    with pytest.raises(ValueError, match="outside the permitted"):
        reference.build(root, refs, profiles, denied)
    source.write_bytes(b"tampered")
    assert not project.course_chunks(root, index, course)
    with pytest.raises(ValueError, match="Unverified publisher reference"):
        reference.build(root, refs, profiles, {course: {}})
