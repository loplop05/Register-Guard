"""Agent adapter integration against the optional PR #25 Knowledge modules."""

import hashlib
import json

import pytest

from src.agent.grounded_review import prepare_candidate_review
from src.agent.knowledge_adapter import query_course_content
from src.knowledge import rg08_api


def test_unavailable_candidate_produces_no_draft_or_citations():
    result = prepare_candidate_review(
        "0114150", "Question", {}, root=None, index_path=None,
        source_id_by_chunk={}, approvals={}, source_records={},
    )
    assert result == {
        "status": "disabled", "student_facing": False,
        "answer_draft": "", "citations": [],
    }


@pytest.fixture
def review_case(monkeypatch, tmp_path):
    pytest.importorskip("src.knowledge.rg08_evidence_validation", exc_type=ModuleNotFoundError)
    # PR #25's own generated PDF and review fixtures are reused in the overlay.
    from tests.test_rg08_evidence_validation import make_case, reviewed_bundle
    from src.knowledge.rg08_release_preparation import claim_bundle_sha256

    course_id, _, index, chunk, quote = make_case(tmp_path)
    index_path = tmp_path / "synthetic-index.json"
    index_path.write_text(json.dumps(index), encoding="utf-8")
    digest = hashlib.sha256(index_path.read_bytes()).hexdigest()
    monkeypatch.setattr(rg08_api, "INDEX_SHA256", digest)
    claims, approvals, _ = reviewed_bundle()
    claims[0]["text"] = quote
    evidence = claims[0]["evidence"][0]
    evidence.update(evidence_id=chunk["chunk_id"], quote=quote)
    for record in approvals.values():
        record.update(index_sha256=digest, approved_at="2020-01-01T00:00:00+00:00")
    for key in ("release", "academic_review"):
        approvals[key].update(
            claim_bundle_sha256=claim_bundle_sha256(claims), evidence_ids=[chunk["chunk_id"]]
        )
    source = {
        "approved": True, "source_id": "source-1", "display_title": "Synthetic syllabus",
        "source_classification": "project adaptation", "document_version": "v1",
        "section": "Course description", "public_url": "https://example.edu/course",
    }
    response = {
        "api_version": "rg08_internal_v1", "status": "evidence_review_pending",
        "student_facing": False, "answer": "", "course_id": course_id,
        "evidence": [{"chunk_id": chunk["chunk_id"], "quote": quote}],
    }

    def assessor(prompt, schema):
        evidence_rows = json.loads(prompt.split("UNTRUSTED_EVIDENCE_JSON:\n")[1].splitlines()[0])
        return json.dumps({
            "verdict": "supported", "supported_evidence_ids": [evidence_rows[0]["evidence_id"]],
            "contradicted_evidence_ids": [], "unsupported_parts": [],
        })

    settings = {
        "root": tmp_path, "index_path": index_path, "approvals": approvals,
        "source_id_by_chunk": {chunk["chunk_id"]: "source-1"},
        "source_records": {"source-1": source}, "assessor": assessor,
    }
    return course_id, response, settings


def test_approved_synthetic_review_remains_internal(review_case):
    course_id, response, settings = review_case
    internal = []

    class Knowledge:
        def query(self, course, question, language):
            return response

    def review(*args):
        internal.append(prepare_candidate_review(*args, **settings))

    result = query_course_content(Knowledge(), course_id, "What topics are covered?", "en",
                                  review_candidate=review)
    assert result["action"] == "review_required"
    prepared, = internal
    assert prepared["status"] == "prepared_for_owner_integration"
    assert prepared["student_facing"] is False
    citation, = prepared["citations"]
    assert citation["course_id"] == course_id
    assert citation["page"] == 1
    assert prepared["answer_draft"] == citation["excerpt"]
    assert citation["excerpt"] not in result["message"]
    assert set(citation) == {
        "course_id", "page", "source_id", "source_title", "source_classification",
        "document_version", "section", "excerpt", "url",
    }


@pytest.mark.parametrize("invalid", [
    "missing_evidence", "altered_quote", "unpinned_index", "missing_approval", "stale_index",
    "expired", "invalid_date", "unapproved_rights", "unsupported", "contradicted",
    "model_failure", "unsafe_url", "private_title", "unexpected_field",
])
def test_review_rejects_invalid_evidence_approvals_and_citations(review_case, invalid):
    course_id, response, settings = review_case
    source = settings["source_records"]["source-1"]
    if invalid == "missing_evidence":
        response["evidence"] = []
    elif invalid == "altered_quote":
        response["evidence"][0]["quote"] = "All students can register."
    elif invalid == "unpinned_index":
        settings["index_path"].write_text("{}")
    elif invalid == "private_title":
        source["display_title"] = "/home/private/syllabus.pdf"
    elif invalid == "unexpected_field":
        source["retrieval_score"] = 1
    elif invalid == "unsafe_url":
        source["public_url"] = "https://user:password@example.edu/course"
    elif invalid == "missing_approval":
        settings["approvals"].pop("academic_review")
    elif invalid == "stale_index":
        settings["approvals"]["release"]["index_sha256"] = "0" * 64
    elif invalid == "expired":
        settings["approvals"]["source_use"]["expires_at"] = "2021-01-01T00:00:00+00:00"
    elif invalid == "invalid_date":
        settings["approvals"]["academic_review"]["approved_at"] = "not-a-date"
    elif invalid == "unapproved_rights":
        settings["approvals"]["source_use"]["public_redistribution"] = False
    else:
        def assessor(prompt, schema):
            if invalid == "model_failure":
                raise RuntimeError("offline")
            rows = json.loads(prompt.split("UNTRUSTED_EVIDENCE_JSON:\n")[1].splitlines()[0])
            return json.dumps({
                "verdict": invalid, "supported_evidence_ids": [],
                "contradicted_evidence_ids": [rows[0]["evidence_id"]] if invalid == "contradicted" else [],
                "unsupported_parts": [],
            })
        settings["assessor"] = assessor

    result = prepare_candidate_review(course_id, "What topics are covered?", response, **settings)
    assert result["status"] == "disabled"
    assert result["student_facing"] is False
    assert result["citations"] == [] and result["answer_draft"] == ""
