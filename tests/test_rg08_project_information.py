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


def test_verified_translation_keeps_project_locator(monkeypatch):
    row = {"course_id": "0142335", "section_id": "02", "active_pdf_page": 3,
           "text": "Information retrieval finds relevant documents."}
    monkeypatch.setattr(project, "arabic_rendering",
                        lambda item: "يهدف استرجاع المعلومات إلى إيجاد الوثائق ذات الصلة.")
    result = project.answer([row], "ما المواضيع؟", AcademicOperation.TOPICS, True)
    assert "الوثائق ذات الصلة" in result[0]
    assert "مقرر 0142335" in result[0] and "صفحة المشروع 3" in result[0]
    assert "ترجمة المشروع" in result[0]
    assert "Information retrieval" in project.answer([row], "What topics?", AcademicOperation.TOPICS, False)[0]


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
    arabic_activities = "شو الأنشطة العملية بالمادة؟"
    assert academic_operation(arabic_activities) == AcademicOperation.OVERVIEW
    assert "صفحة المشروع 5" in project.answer(rows, arabic_activities, AcademicOperation.OVERVIEW, True)[0]
    assert not project.answer(rows[:-1], arabic_activities, AcademicOperation.OVERVIEW, True)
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


def test_version_two_owner_reference_requires_identity_digest_and_permission(tmp_path):
    from src.knowledge import rg08_reference_notes as reference
    from scripts.prepare_rg08_references import verify_bytes

    root = tmp_path / "repo"
    manifest = root / reference.MANIFEST_V2
    manifest.parent.mkdir(parents=True)
    refs = tmp_path / "refs"
    refs.mkdir()
    cid = "0420134"
    source = refs / f"{cid}.pdf"
    with pymupdf.open() as document:
        document.new_page().insert_text((45, 45), "420134 Sports and Health")
        document[0].insert_text((45, 65), "Physical activity and health")
        document.save(source)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    entry = {"source_kind": "owner_supplied_original", "printed_course_id": "420134",
             "sha256": digest, "version": "2026/2027", "identity_page": 1,
             "identity_title": "Sports and Health", "notes": [
                 {"kind": "description", "page": 1, "anchors": ["Physical activity"],
                  "en": "The course discusses physical activity and health.",
                  "ar": "يناقش المقرر النشاط البدني والصحة."}]}
    decision = {"schema": "rg08_reference_notes_v1", "scope": "local_informational_project_authored",
                "courses": {cid: entry}}
    manifest.write_text(json.dumps(decision), encoding="utf8")
    profiles = {cid: {"status": "candidate_content"}}
    metadata = {cid: {"source": {"sha256": digest, "original_course_id": cid}}}
    rows, bindings = reference.build(root, refs, profiles, metadata, version=2)
    assert bindings == {cid: digest}
    assert rows[0]["reference_origin"] == "owner_supplied_original"
    assert "owner-supplied project source" in project.answer(rows, "What topics?", AcademicOperation.TOPICS, False)[0]
    verify_bytes(source.read_bytes(), digest)
    with pytest.raises(ValueError, match="fingerprint"):
        verify_bytes(source.read_bytes(), "0" * 64)
    with pytest.raises(ValueError, match="original binding"):
        reference.build(root, refs, profiles, {cid: {"source": {"sha256": digest, "original_course_id": "0420155"}}}, version=2)
    entry["printed_course_id"] = "420135"
    manifest.write_text(json.dumps(decision), encoding="utf8")
    with pytest.raises(ValueError, match="printed course identity"):
        reference.build(root, refs, profiles, metadata, version=2)


def test_public_concept_explanations_are_separate_from_syllabus_coverage():
    from src.knowledge.advisor_topics import concept_background

    result = concept_background("Explain how a forward index differs from an inverted index.", False)
    assert "General educational background" in result
    assert "terms by document" in result and "documents containing it" in result
    assert "project page" not in result
    arabic = concept_background("شو يعني gradient descent؟", True)
    assert "تدرج دالة الخسارة" in arabic
    assert not concept_background("Does course 0142232 cover gradient descent?", False)
    assert not concept_background("What is sourdough?", False)


def test_visual_identity_check_binds_exact_region_and_rejects_changed_rendering():
    from src.knowledge import rg08_reference_notes as reference

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((40, 40), "0420112 Islamic Culture")
        page.insert_text((40, 80), "Educational scope")
        page.insert_text((40, 180), "Another course")
        rect = pymupdf.Rect(25, 25, 300, 100)
        digest = hashlib.sha256(page.get_pixmap(
            clip=rect, matrix=pymupdf.Matrix(2, 2), alpha=False).samples).hexdigest()
        entry = {"identity_page": 1, "identity_title": "Islamic Culture", "visual_identity": {
            "rect": list(rect), "render_sha256": digest, "extracted_code": "0420112",
            "extracted_title": "Islamic Culture"}}
        region = reference._reviewed_visual_region(document, entry)
        assert "educational scope" in region and "another course" not in region
        entry["visual_identity"]["render_sha256"] = "0" * 64
        with pytest.raises(ValueError, match="region does not match"):
            reference._reviewed_visual_region(document, entry)


def test_owner_association_requires_exact_original_project_and_section(tmp_path):
    from src.knowledge import rg08_reference_notes as reference

    root = tmp_path / "repo"
    refs = tmp_path / "refs"
    refs.mkdir()
    cid = "0142337"
    path = root / "data/knowledge/raw" / f"{cid}.pdf"
    path.parent.mkdir(parents=True)
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Course 0135304 Data Security")
        doc[0].insert_text((50, 80), "Confidentiality, integrity and availability.")
        doc.save(refs / f"{cid}.pdf")
    path.write_bytes(b"synthetic project adaptation")
    source_sha = hashlib.sha256((refs / f"{cid}.pdf").read_bytes()).hexdigest()
    project_sha = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata = {cid: {"source": {"sha256": source_sha, "original_course_id": "0135304"},
                      "project_adaptation": {"active_pdf_sha256": project_sha}}}
    entry = {"source_kind": "owner_associated_project",
             "association": "owner_confirmed_project_informational", "extension": ".pdf",
             "sha256": source_sha, "project_pdf_sha256": project_sha, "printed_course_id": "0135304",
             "identity_page": 1, "identity_title": "Data Security", "version": "2024/2025",
             "notes": [{"kind": "description", "page": 1, "anchors": ["confidentiality"],
                        "en": "The course covers confidentiality and information integrity.",
                        "ar": "يتناول المقرر سرية المعلومات وسلامتها."}]}
    manifest = root / reference.MANIFEST_V4
    manifest.parent.mkdir(parents=True, exist_ok=True)
    decision = {"schema": "rg08_reference_notes_v1", "scope": "local_informational_project_authored",
                "courses": {cid: entry}}
    manifest.write_text(json.dumps(decision), encoding="utf8")
    profiles = {cid: {"status": "candidate_content"}}
    chunks = [{"course_id": cid, "section_id": "02", "active_pdf_page": 1, "active_pdf_sha256": project_sha,
               "text": "Confidentiality, integrity and availability."}]
    rows, bindings = reference.build(root, refs, profiles, metadata, version=4, project_chunks=chunks)
    assert bindings == {cid: source_sha}
    assert "owner-associated source" in project.answer(rows, "Course description", AcademicOperation.OVERVIEW, False)[0]
    with pytest.raises(ValueError, match="section anchor"):
        reference.build(root, refs, profiles, metadata, version=4, project_chunks=[])
    entry["association"] = "pending"
    manifest.write_text(json.dumps(decision), encoding="utf8")
    with pytest.raises(ValueError, match="owner association"):
        reference.build(root, refs, profiles, metadata, version=4, project_chunks=chunks)


def test_associated_objective_and_weekly_notes_preserve_scope():
    row = {"course_id": "0420101", "section_id": "03", "reference_page": 1, "reference_version": "undated",
           "reference_origin": "owner_associated_project", "note_kind": "objective", "language": "en",
           "text": "The stated objective is strengthening appreciation of national values."}
    assert project.answer([row], "Course objectives", AcademicOperation.OUTCOMES, False)
    assert not project.answer([row], "Learning outcomes", AcademicOperation.OUTCOMES, False)
    description = row | {"section_id": "02", "note_kind": "description"}
    assert not project.answer([description], "Weekly topics", AcademicOperation.TOPICS, False)


def test_focused_topic_acronyms_and_arabic_attached_conjunction():
    rows = [
        {"course_id": "0142443", "section_id": "02", "reference_page": 1,
         "reference_version": "2025/2026", "language": "en", "text": "Image features include SIFT and other methods."},
        {"course_id": "0142337", "section_id": "04", "reference_page": 2,
         "reference_version": "2024/2025", "language": "ar", "text": "تشمل الموضوعات الخصوصية وإدارة المخاطر."},
    ]
    assert project.answer(rows[:1], "Does course 0142443 cover SIFT?", AcademicOperation.FOCUSED, False)
    assert project.answer(rows[1:], "هل يتناول المقرر 0142337 موضوع إدارة المخاطر؟", AcademicOperation.FOCUSED, True)
    assert not project.answer(rows[:1], "Does course 0142443 cover PID?", AcademicOperation.FOCUSED, False)


def test_integrated_rubric_checks_course_and_locator_for_short_and_long_extracts():
    from scripts.evaluate_rg08_integrated import score
    from src.api.schemas import AdvisorMessageResponse

    chunks = [{"course_id": "0142337", "section_id": "02", "active_pdf_page": 1,
               "text": "Endpoint security. Protecting data from unauthorized access."}]
    case = {"course_id": "0142337", "operation": "description", "language": "en", "question": "Course description?"}
    response = AdvisorMessageResponse(conversation_id="test", kind="answer",
        text="- Endpoint security. [Project KB, course 0142337, section 02, project page 1]\n"
             "- Protecting data from unauthorized access. [Project KB, course 0142337, section 02, project page 1]")
    assert score(response, case, chunks)[0] == "PASS"
    wrong = response.model_copy(update={"text": response.text.replace("0142337", "0142338")})
    assert score(wrong, case, chunks)[0] == "FAIL"
