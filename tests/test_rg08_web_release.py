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
