import hashlib

from src.knowledge import rg08_project_information as project
from src.knowledge.academic_request import AcademicOperation, academic_operation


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
