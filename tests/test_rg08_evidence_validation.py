from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pymupdf

from src.knowledge.rg08_evidence_validation import validate_evidence
from src.knowledge.rg08_release_preparation import (
    claim_bundle_sha256,
    prepare_grounded_answer,
    project_citations,
)


def make_case(root: Path):
    course_id = "1234567"
    pdf_path = root / "data/knowledge/raw/1234567.pdf"
    metadata_path = root / "data/knowledge/metadata/1234567.json"
    pdf_path.parent.mkdir(parents=True)
    metadata_path.parent.mkdir(parents=True)
    page_text = "The course introduces machine learning and evaluates model performance."
    document = pymupdf.open()
    document.new_page().insert_text((72, 72), page_text)
    pdf_bytes = document.tobytes()
    document.close()
    pdf_path.write_bytes(pdf_bytes)
    pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()
    source_hash = "a" * 64
    metadata = {
        "canonical_course_id": course_id,
        "source": {
            "source_type": "user_supplied_university_branded_course_plan",
            "original_course_id": course_id,
            "original_filename": "source.pdf",
            "sha256": source_hash,
        },
        "original_source": {"sha256": source_hash, "page_count": 1},
        "project_adaptation": {
            "active_pdf_filename": "1234567.pdf",
            "active_pdf_path": "data/knowledge/raw/1234567.pdf",
            "active_pdf_sha256": pdf_hash,
            "active_pdf_page_count": 1,
            "not_official_syllabus": True,
        },
        "pdf_sha256": pdf_hash,
        "rag_sections": [{
            "section_id": "02", "canonical_course_id": course_id,
            "source_pages": [1], "retrieval_allowed": True,
        }],
    }
    metadata_bytes = (json.dumps(metadata, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    metadata_path.write_bytes(metadata_bytes)
    metadata_hash = hashlib.sha256(metadata_bytes).hexdigest()
    chunk = {
        "chunk_id": "1234567-02-test", "course_id": course_id, "section_id": "02",
        "text": page_text, "source_file": "data/knowledge/raw/1234567.pdf",
        "source_pages": [1], "active_pdf_page": 1, "active_pdf_sha256": pdf_hash,
        "source_class": "university_source_adaptation", "citation_kind": "active_project_pdf_page",
        "content_scope": "project_adapted_content", "schedule_scope": "historical_or_illustrative_not_current",
        "official_university_document": False, "provenance_is_original_page_exact": False,
        "recorded_original_course_id": course_id, "original_source_sha256": None,
        "source_line_ranges": [],
    }
    index = {
        "schema_version": "rg08_full_index_v1", "student_facing": False,
        "course_profiles": {course_id: {
            "course_id": course_id, "status": "candidate_content",
            "active_pdf": "data/knowledge/raw/1234567.pdf",
            "actual_active_pdf_sha256": pdf_hash, "active_pdf_page_count": 1,
            "metadata_sha256": metadata_hash, "source_class": "university_source_adaptation",
        }},
        "chunks": [chunk],
    }
    return course_id, metadata, index, chunk, page_text


def test_exact_active_pdf_quote_is_technical_only_and_not_releasable(tmp_path):
    course_id, _, index, chunk, text = make_case(tmp_path)
    result = validate_evidence(tmp_path, index, course_id,
                               {"chunk_id": chunk["chunk_id"], "quote": text})
    assert result["technical_integrity"] == "verified"
    assert result["original_page_mapping"] == "not_verified_active_project_page_only"
    assert result["semantic_support"] == "not_assessed"
    assert result["human_approval"] == "pending"
    assert result["source_use_authorization"] == "unverified"
    assert result["release_eligible"] is False


def test_altered_quote_cross_course_and_unknown_fields_are_rejected(tmp_path):
    course_id, _, index, chunk, text = make_case(tmp_path)
    altered = validate_evidence(tmp_path, index, course_id,
                                {"chunk_id": chunk["chunk_id"], "quote": text.replace("machine learning", "registration")})
    assert altered["technical_integrity"] == "rejected"
    assert "quote_not_exact_chunk_text" in altered["reasons"]
    cross_course = validate_evidence(tmp_path, index, "1234568",
                                     {"chunk_id": chunk["chunk_id"], "quote": text})
    assert cross_course["technical_integrity"] == "rejected"
    assert "cross_course_chunk" in cross_course["reasons"]
    extra = validate_evidence(tmp_path, index, course_id,
                              {"chunk_id": chunk["chunk_id"], "quote": text, "private_path": "x"})
    assert "unexpected_evidence_fields" in extra["reasons"]


def test_stale_metadata_version_and_wrong_page_are_rejected(tmp_path):
    course_id, metadata, index, chunk, text = make_case(tmp_path)
    metadata["review_status"] = "changed after index"
    path = tmp_path / "data/knowledge/metadata/1234567.json"
    path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    stale = validate_evidence(tmp_path, index, course_id,
                              {"chunk_id": chunk["chunk_id"], "quote": text})
    assert "metadata_content_hash_mismatch" in stale["reasons"]
    chunk["active_pdf_page"] = 2
    bad_page = validate_evidence(tmp_path, index, course_id,
                                 {"chunk_id": chunk["chunk_id"], "quote": text})
    assert "active_pdf_page_out_of_range" in bad_page["reasons"]


def reviewed_bundle():
    index_sha = "b" * 64
    claims = [{
        "claim_id": "claim-1", "course_id": "1234567",
        "text": "The course introduces machine learning.",
        "evidence": [{
            "evidence_id": "chunk-1", "course_id": "1234567",
            "technical_integrity": "verified", "semantic_support": "supported_candidate",
            "quote": "The course introduces machine learning.", "page": 1,
            "section_id": "02", "source_id": "source-1",
        }],
    }]
    future = "2099-01-01T00:00:00+00:00"
    bundle = claim_bundle_sha256(claims)
    common = {"approved": True, "reviewer_id": "reviewer-test", "decision_id": "decision-test",
              "approved_at": "2026-12-01T00:00:00+00:00", "expires_at": future,
              "index_sha256": index_sha}
    approvals = {
        "academic_review": {**common, "reviewer_role": "independent_academic_reviewer",
                             "claim_bundle_sha256": bundle, "claim_ids": ["claim-1"], "evidence_ids": ["chunk-1"]},
        "source_use": {**common, "public_redistribution": True, "source_ids": ["source-1"]},
        "release": {**common, "reviewer_role": "academic_release_owner",
                    "claim_bundle_sha256": bundle, "claim_ids": ["claim-1"], "evidence_ids": ["chunk-1"]},
    }
    return claims, approvals, index_sha


def test_grounded_answer_and_citation_projection_fail_closed_without_real_records():
    claims, _, index_sha = reviewed_bundle()
    result = prepare_grounded_answer("1234567", claims, {}, index_sha)
    assert result["status"] == "disabled"
    assert result["answer_draft"] == ""
    assert result["student_facing"] is False
    citation = project_citations("1234567", claims, {}, index_sha, {})
    assert citation["status"] == "rejected"
    assert citation["citations"] == []


def test_approved_synthetic_bundle_projects_only_allowlisted_citation_fields():
    claims, approvals, index_sha = reviewed_bundle()
    answer = prepare_grounded_answer("1234567", claims, approvals, index_sha)
    assert answer["status"] == "prepared_for_owner_integration"
    assert answer["student_facing"] is False
    projected = project_citations("1234567", claims, approvals, index_sha, {
        "source-1": {"approved": True, "source_id": "source-1", "display_title": "Reviewed syllabus",
                     "source_classification": "approved_project_adaptation", "document_version": "2023/2024",
                     "section": "Course description", "public_url": "https://example.edu/course"},
    })
    assert projected["status"] == "prepared_for_owner_integration"
    citation = projected["citations"][0]
    assert set(citation) == {"course_id", "source_id", "source_title", "source_classification",
                             "document_version", "section", "page", "excerpt", "url"}
    assert "private_path" not in citation
    assert projected["student_facing"] is False


def test_stale_release_or_unapproved_url_rejects_all_citations():
    claims, approvals, index_sha = reviewed_bundle()
    approvals["release"]["index_sha256"] = "c" * 64
    stale = project_citations("1234567", claims, approvals, index_sha, {})
    assert stale["status"] == "rejected" and not stale["citations"]
    claims, approvals, index_sha = reviewed_bundle()
    unsafe = project_citations("1234567", claims, approvals, index_sha, {
        "source-1": {"approved": True, "source_id": "source-1", "display_title": "Reviewed syllabus",
                     "source_classification": "approved_project_adaptation", "document_version": "2023/2024",
                     "section": "Course description", "public_url": "javascript:alert(1)"},
    })
    assert unsafe["status"] == "rejected" and not unsafe["citations"]
