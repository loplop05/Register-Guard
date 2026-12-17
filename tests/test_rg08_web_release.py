"""Publication and verified local pilot boundaries."""
import hashlib
import json
from types import SimpleNamespace

from src.api.schemas import AdvisorMessageResponse
from src.knowledge import rg08_web_release as service
from src.knowledge.academic_request import AcademicOperation


def test_local_pilot_uses_exact_source_and_separate_references(monkeypatch, tmp_path):
    evidence = [{
        "course_id": "0114150", "section_id": "03", "quote": "One test outcome.",
        "active_pdf_page": 1, "original_source_sha256": None,
        "active_pdf_sha256": service.ACTIVE_SHA256, "official_university_document": False,
    }]
    result = {"evidence": evidence, "coverage": "full"}
    monkeypatch.setattr(service, "pilot_enabled", lambda root: True)
    monkeypatch.setattr(service.AcademicReviewer, "from_api", lambda *a: SimpleNamespace(review=lambda *a, **k: result))
    question = service.Question("0114150", "ما مخرجات التعلم؟", "ar", AcademicOperation.OUTCOMES)
    answer = service.prepare_pilot_answer(tmp_path, object(), question, "Course name")
    wire = AdvisorMessageResponse(conversation_id="test", kind="answer", text="Local", academic=answer.academic)
    assert wire.approved_sources is None
    assert wire.academic.scope == "local_pilot"
    assert wire.academic.coverage == "partial"
    assert wire.academic.sections[0].language == "en"
    assert wire.academic.pilot_references[0].recorded_original_page == 2
    result["coverage"] = "none"
    assert service.prepare_pilot_answer(tmp_path, object(), question, "Course name") is None
    result["coverage"] = "full"
    evidence[0]["original_source_sha256"] = "wrong"
    assert service.prepare_pilot_answer(tmp_path, object(), question, "Course name") is None


def test_missing_or_stale_release_is_gated(monkeypatch, tmp_path):
    assert not service.has_approved_release(tmp_path / "repo", None)
    index = tmp_path / "index.json"
    index.write_bytes(b'{"chunks":[]}')
    manifest = tmp_path / "reviewed.json"
    manifest.write_text(json.dumps({"version": 1, "entries": [{"course_id": "0114150"}]}), encoding="utf8")
    monkeypatch.setenv("RG08_RELEASE_MANIFEST", str(manifest))
    assert not service.has_approved_release(tmp_path / "repo", index)
    monkeypatch.setattr(service, "INDEX_SHA256", hashlib.sha256(index.read_bytes()).hexdigest())
    assert not service.has_approved_release(tmp_path / "repo", index)


def test_released_projection_requires_current_evidence_matching_the_approved_claim(monkeypatch, tmp_path):
    question = service.Question("0114150", "What are the learning outcomes?", "en", AcademicOperation.OUTCOMES)
    excerpt = "Test outcome"
    entry = {
        "coverage": "full", "claims": [{"text": excerpt, "evidence": [{"evidence_id": "release-e1", "quote": excerpt}]}],
        "bindings": {"release-e1": {"chunk_id": "source-chunk"}},
    }
    sections = [{"text": excerpt, "language": "en", "references": [1]}]
    candidate = {
        "coverage": "full", "evidence": [{"chunk_id": "source-chunk", "quote": excerpt}],
        "claims": [{"text": excerpt, "evidence": [1]}],
    }
    monkeypatch.setattr(service, "_approved_entries", lambda *a: iter([(entry, (sections, [{}]))]))
    monkeypatch.setattr(service.AcademicReviewer, "from_api", lambda *a: SimpleNamespace(review=lambda *a, **kw: candidate))
    assert service.prepare_released_answer(tmp_path, "index", object(), question, "Course").academic["scope"] == "released"
    candidate["evidence"][0]["chunk_id"] = "different-course-chunk"
    assert service.prepare_released_answer(tmp_path, "index", object(), question, "Course") is None

def test_local_manifest_is_course_specific_and_fails_closed_per_entry(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone
    import pymupdf
    from src.knowledge.rg08_local_display import configured_local_scopes

    repo = tmp_path / "repo"
    kb = repo / "data" / "knowledge"
    (kb / "metadata").mkdir(parents=True)
    (kb / "raw").mkdir()
    manifest = tmp_path / "review-decisions.json"
    now = datetime.now(timezone.utc)

    def create_decision(cid):
        original = tmp_path / f"{cid}.pdf"
        with pymupdf.open() as report:
            for page in range(1, 4):
                report.new_page().insert_text((40, 40), f"{cid} example page {page}")
            report.save(original)
        original_sha = hashlib.sha256(original.read_bytes()).hexdigest()
        active = kb / "raw" / f"{cid}.pdf"
        active.write_bytes(original.read_bytes() + b"\n% test adaptation")
        active_sha = hashlib.sha256(active.read_bytes()).hexdigest()
        sections = [
            {"section_id": "02", "source_pages": [1], "source_file": original.name,
             "original_source_sha256": original_sha, "retrieval_allowed": False},
            {"section_id": "03", "source_pages": [2, 3], "source_file": original.name,
             "original_source_sha256": original_sha, "retrieval_allowed": True},
        ]
        if cid == "0142335":
            sections[1] = {
                "section_id": "03", "retrieval_allowed": True,
                "original_pages": [2, 3], "citation_original_page_numbers": [2, 3],
                "citation_source_file": original.name, "citation_course_id": cid,
                "citation_original_sha256": original_sha,
            }
        (kb / "metadata" / f"{cid}.json").write_text(json.dumps({
            "course_id": cid, "canonical_course_id": cid,
            "source": {"original_course_id": cid, "original_filename": original.name, "sha256": original_sha},
            **({} if cid == "0142335" else {"original_source": {"sha256": original_sha}}),
            "rag_sections": sections,
            "project_adaptation": {"not_official_syllabus": True, "active_pdf_sha256": active_sha},
        }), encoding="utf8")
        return {
            "course_id": cid, "original_path": str(original), "original_sha256": original_sha,
            "active_sha256": active_sha, "scope": "local_internal_display", "approved": True,
            "reviewer": "Synthetic reviewer", "decision_id": f"synthetic-{cid}",
            "approved_at": (now - timedelta(days=1)).isoformat(), "expires_at": (now + timedelta(days=1)).isoformat(),
            "sections": {"03": [2, 3]},
        }

    def write(entries):
        manifest.write_text(json.dumps({
            "version": 1, "index_sha256": service.INDEX_SHA256, "pipeline_sha256": service.PIPELINE_SHA256,
            "entries": entries,
        }), encoding="utf8")

    first, second = create_decision("0101221"), create_decision("0142335")
    monkeypatch.setenv("RG08_LOCAL_DISPLAY_MANIFEST", str(manifest))
    monkeypatch.setenv("RG_ADVISOR_MESSAGING", "local")
    write([first, second])
    assert set(configured_local_scopes(repo)) == {"0101221", "0142335"}
    assert configured_local_scopes(repo, "0142335")["0142335"].original_pages == {"03": (2, 3)}
    assert not configured_local_scopes(repo, "0112212")

    for invalid in (
        first | {"expires_at": now.isoformat()},
        first | {"original_path": second["original_path"]},
        first | {"sections": {"02": [1]}},
        first | {"sections": {"03": [3]}},
    ):
        write([invalid, second])
        assert set(configured_local_scopes(repo)) == {"0142335"}
    write([first, first, second])
    assert set(configured_local_scopes(repo)) == {"0142335"}
    metadata_file = kb / "metadata" / "0142335.json"
    metadata = json.loads(metadata_file.read_text(encoding="utf8"))
    for invalid_source in ([], {"original_course_id": "0142334"}):
        metadata_file.write_text(json.dumps(metadata | {"original_source": invalid_source}), encoding="utf8")
        write([first, second])
        assert set(configured_local_scopes(repo)) == {"0101221"}
    metadata["rag_sections"][1]["source_pages"] = [1]
    metadata_file.write_text(json.dumps(metadata), encoding="utf8")
    write([first, second])
    assert set(configured_local_scopes(repo)) == {"0101221"}

    monkeypatch.setenv("RG_ADVISOR_MESSAGING", "proxy")
    assert not configured_local_scopes(repo)


def test_local_projection_uses_only_the_requested_course_and_approved_sections(monkeypatch, tmp_path):
    from src.knowledge.rg08_local_display import LocalDisplayScope

    scope = LocalDisplayScope("test-active", "test-original", {"03": (2, 3)})
    monkeypatch.setattr(service, "local_pilot_scopes", lambda *_: {"0101221": scope})
    evidence = [{
        "course_id": "0101221", "section_id": "03", "quote": "Verified example.",
        "active_pdf_page": 4, "original_source_sha256": "test-original",
        "active_pdf_sha256": "test-active", "official_university_document": False,
    }]

    def review(question, *, allowed_sections, **_):
        assert question.course_id == "0101221"
        assert set(allowed_sections) == {"03"}
        return {"coverage": "full", "evidence": evidence}

    monkeypatch.setattr(service.AcademicReviewer, "from_api", lambda *_: SimpleNamespace(review=review))
    question = service.Question.parse("0101221", "What are the learning outcomes?", "en")
    answer = service.prepare_pilot_answer(tmp_path, object(), question, "Linear Algebra")
    wire = AdvisorMessageResponse(conversation_id="test", kind="answer", text="Local", academic=answer.academic)
    reference = wire.model_dump(exclude_none=True)["academic"]["pilot_references"][0]
    assert reference == {"section": "Learning outcomes", "active_page": 4, "recorded_original_pages": [2, 3]}

    evidence[0]["course_id"] = "0142335"
    assert service.prepare_pilot_answer(tmp_path, object(), question, "Linear Algebra") is None
