"""Independent technical checks for internal RG08 evidence candidates.

This module does not approve academic claims, source use, or student release.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import pymupdf

from . import rg08_full_index, rg08_project_kb

COURSE_ID = re.compile(r"^[0-9]{7}$")
SHA256 = re.compile(r"^[a-f0-9]{64}$")
ALLOWED_SECTIONS = {"02", "03", "04", "06", "07"}
EVIDENCE_FIELDS = {
    "chunk_id", "course_id", "section_id", "source_file", "source_pages",
    "source_line_ranges", "original_source_sha256", "active_pdf_sha256",
    "active_pdf_page", "source_class", "citation_kind", "content_scope",
    "schedule_scope", "official_university_document",
    "provenance_is_original_page_exact", "recorded_original_course_id",
    "text", "quote", "source_context", "score",
}


def _normalise_text(value: str) -> str:
    """Match PDF extraction whitespace and Unicode forms without changing words."""
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def _inside(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _load_metadata(root: Path, course_id: str, expected_hash: str) -> tuple[dict[str, Any] | None, list[str]]:
    path = root / "data" / "knowledge" / "metadata" / f"{course_id}.json"
    if not path.is_file():
        return None, ["metadata_missing"]
    raw = path.read_bytes()
    try:
        metadata = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, ["metadata_invalid_json"]
    if not isinstance(metadata, dict):
        return None, ["metadata_invalid_object"]
    # The evaluated index includes both LF and CRLF metadata fingerprints. A
    # checkout can change line endings without changing the evaluated content.
    lf = raw.replace(b"\r\n", b"\n")
    if not any(hashlib.sha256(value).hexdigest() == expected_hash
               for value in (raw, lf, lf.replace(b"\n", b"\r\n"))):
        return metadata, ["metadata_content_hash_mismatch"]
    return metadata, []


def _source_records(metadata: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    source = metadata.get("source") or {}
    original = metadata.get("original_source") or {}
    return (source if isinstance(source, dict) else {},
            original if isinstance(original, dict) else {})


def _authorization_status(metadata: dict[str, Any], current_source_sha: str | None) -> str:
    record = metadata.get("source_use_authorization")
    if not isinstance(record, dict) or record.get("approved") is not True:
        return "unverified"
    if not all(str(record.get(key) or "").strip() for key in ("reviewer", "approved_at", "scope")):
        return "invalid_record"
    if current_source_sha and record.get("source_sha256") != current_source_sha:
        return "stale_record"
    if record.get("public_redistribution") is not True:
        return "internal_only_or_unspecified"
    return "approved_record_present"


def _human_review_status(metadata: dict[str, Any], course_id: str,
                         evidence_id: str, index_sha256: str | None) -> str:
    record = metadata.get("academic_release_approval")
    if not isinstance(record, dict) or record.get("approved") is not True:
        return "pending"
    if record.get("course_id") != course_id or evidence_id not in (record.get("evidence_ids") or []):
        return "stale_or_wrong_scope"
    if index_sha256 and record.get("index_sha256") != index_sha256:
        return "stale_or_wrong_index"
    if not all(str(record.get(key) or "").strip()
               for key in ("reviewer", "approved_at", "decision_id")):
        return "invalid_record"
    return "record_present_requires_release_owner_check"


def validate_evidence(root: Path, index: dict[str, Any], requested_course_id: str,
                      candidate: dict[str, Any], *, index_sha256: str | None = None) -> dict[str, Any]:
    """Validate one citation candidate against the pinned index and active PDF.

    The result is internal diagnostic data. A technically valid result still
    needs semantic assessment, source-use authorization, and academic release.
    """
    root = Path(root).resolve()
    reasons: list[str] = []

    def reject(reason: str) -> None:
        if reason not in reasons:
            reasons.append(reason)

    if not isinstance(candidate, dict):
        candidate = {}
        reject("candidate_not_object")
    if set(candidate) - EVIDENCE_FIELDS:
        reject("unexpected_evidence_fields")
    if not isinstance(requested_course_id, str) or not COURSE_ID.fullmatch(requested_course_id):
        reject("invalid_requested_course_id")
    if index.get("schema_version") != rg08_full_index.SCHEMA:
        reject("invalid_index_schema")
    if index.get("student_facing") is not False:
        reject("index_not_internal")

    chunk_id = candidate.get("chunk_id")
    if not isinstance(chunk_id, str) or not chunk_id:
        reject("missing_chunk_id")
    matches = [chunk for chunk in index.get("chunks", [])
               if isinstance(chunk, dict) and chunk.get("chunk_id") == chunk_id]
    if len(matches) != 1:
        reject("chunk_id_missing_or_duplicate")
        chunk: dict[str, Any] = {}
    else:
        chunk = matches[0]

    course_id = requested_course_id if isinstance(requested_course_id, str) else ""
    if chunk and chunk.get("course_id") != course_id:
        reject("cross_course_chunk")
    if candidate.get("course_id") not in (None, course_id):
        reject("candidate_course_mismatch")
    if chunk and chunk.get("section_id") not in ALLOWED_SECTIONS:
        reject("section_not_allowed")
    if chunk and chunk.get("content_scope") != "project_adapted_content":
        reject("content_scope_not_independently_mappable")
    if candidate.get("section_id") not in (None, chunk.get("section_id")):
        reject("candidate_section_mismatch")

    profile = (index.get("course_profiles") or {}).get(course_id)
    if not isinstance(profile, dict) or profile.get("status") != "candidate_content":
        reject("course_profile_not_educational")
        profile = {}
    if not chunk or not profile:
        metadata = None
        metadata_problems = ["course_or_chunk_unavailable"]
    else:
        metadata, metadata_problems = _load_metadata(root, course_id,
                                                     str(profile.get("metadata_sha256") or ""))
    for problem in metadata_problems:
        reject(problem)
    if metadata is None:
        metadata = {}

    canonical_metadata_id = metadata.get("canonical_course_id") or metadata.get("course_id")
    if canonical_metadata_id != course_id:
        reject("metadata_course_mismatch")

    adaptation = metadata.get("project_adaptation") or {}
    expected_pdf = f"data/knowledge/raw/{course_id}.pdf"
    active_pdf = profile.get("active_pdf")
    if active_pdf != expected_pdf:
        reject("active_source_identity_mismatch")
    recorded_filename = adaptation.get("active_pdf_filename")
    recorded_path = adaptation.get("active_pdf_path")
    if recorded_filename and recorded_filename != f"{course_id}.pdf":
        reject("metadata_active_source_filename_mismatch")
    if recorded_path and recorded_path.replace("\\", "/") != expected_pdf:
        reject("metadata_active_source_path_mismatch")
    pdf_path = (root / expected_pdf).resolve()
    actual_pdf_sha256 = None
    page_count = 0
    page_text = ""
    page_read = False
    if not _inside(root, pdf_path):
        reject("active_source_path_escape")
    elif not pdf_path.is_file():
        reject("active_source_missing")
    else:
        try:
            pdf_bytes = pdf_path.read_bytes()
            actual_pdf_sha256 = hashlib.sha256(pdf_bytes).hexdigest()
            with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
                page_count = document.page_count
                page_number = chunk.get("active_pdf_page")
                if type(page_number) is not int or not 1 <= page_number <= page_count:
                    reject("active_pdf_page_out_of_range")
                else:
                    page_text = document[page_number - 1].get_text()
                    page_read = True
        except (OSError, RuntimeError, ValueError):
            reject("active_source_pdf_unreadable")
    if actual_pdf_sha256 != profile.get("actual_active_pdf_sha256"):
        reject("index_active_pdf_hash_mismatch")
    if actual_pdf_sha256 != adaptation.get("active_pdf_sha256"):
        reject("metadata_active_pdf_hash_mismatch")
    root_hash = metadata.get("pdf_sha256")
    source, original = _source_records(metadata)
    original_hash = source.get("sha256") or original.get("sha256")
    if root_hash is not None and (not isinstance(root_hash, str) or not SHA256.fullmatch(root_hash)):
        reject("metadata_root_pdf_hash_invalid")
    elif root_hash and root_hash not in {actual_pdf_sha256, original_hash}:
        reject("metadata_root_pdf_hash_mismatch")
    if actual_pdf_sha256 != chunk.get("active_pdf_sha256"):
        reject("chunk_active_pdf_hash_mismatch")
    if page_count and profile.get("active_pdf_page_count") != page_count:
        reject("index_active_pdf_page_count_mismatch")
    if adaptation.get("active_pdf_page_count") is not None and adaptation.get("active_pdf_page_count") != page_count:
        reject("metadata_active_pdf_page_count_mismatch")
    if chunk and chunk.get("source_file") != expected_pdf:
        reject("chunk_source_file_mismatch")
    if chunk and chunk.get("source_class") != profile.get("source_class"):
        reject("chunk_source_class_mismatch")
    if metadata and profile and rg08_project_kb.source_class(metadata) != profile.get("source_class"):
        reject("metadata_source_class_mismatch")
    if candidate.get("source_class") not in (None, chunk.get("source_class")):
        reject("candidate_source_class_mismatch")
    if candidate.get("source_file") not in (None, chunk.get("source_file")):
        reject("candidate_source_file_mismatch")
    if candidate.get("active_pdf_sha256") not in (None, chunk.get("active_pdf_sha256")):
        reject("candidate_source_version_mismatch")
    candidate_chunk_fields = {
        "active_pdf_page": "active_pdf_page",
        "source_pages": "source_pages",
        "source_line_ranges": "source_line_ranges",
        "original_source_sha256": "original_source_sha256",
        "citation_kind": "citation_kind",
        "content_scope": "content_scope",
        "schedule_scope": "schedule_scope",
        "official_university_document": "official_university_document",
        "recorded_original_course_id": "recorded_original_course_id",
    }
    for candidate_key, chunk_key in candidate_chunk_fields.items():
        if candidate.get(candidate_key) is not None and candidate.get(candidate_key) != chunk.get(chunk_key):
            reject(f"candidate_{candidate_key}_mismatch")
    if candidate.get("score") is not None:
        reject("retrieval_score_not_citation_evidence")
    if chunk.get("citation_kind") != "active_project_pdf_page":
        reject("unsupported_citation_kind")
    if chunk.get("official_university_document") is not False:
        reject("official_source_claim_unverified")

    sections = metadata.get("rag_sections") or []
    bindings = [item for item in sections if isinstance(item, dict)
                and str(item.get("section_id")) == str(chunk.get("section_id"))] if isinstance(sections, list) else []
    section = bindings[0] if len(bindings) == 1 else None
    if len(bindings) > 1:
        reject("metadata_section_ambiguous")
    elif not section or section.get("retrieval_allowed") is not True:
        reject("metadata_section_not_allowed")
    elif section.get("canonical_course_id") not in (None, course_id):
        reject("metadata_section_course_mismatch")
    if not isinstance(chunk.get("source_pages"), list) or not chunk.get("source_pages"):
        reject("source_page_locator_missing")
    elif any(not isinstance(page, int) or isinstance(page, bool) or page < 1
             for page in chunk["source_pages"]):
        reject("source_page_locator_invalid")
    elif chunk.get("source_pages") != [chunk.get("active_pdf_page")]:
        reject("active_page_locator_mismatch")

    source, original = _source_records(metadata)
    source_course_id = source.get("original_course_id") or original.get("original_course_id")
    source_alignment = metadata.get("source_alignment") or {}
    if original.get("original_course_id") not in (None, source_course_id):
        reject("original_source_course_conflict")
    identity_matches = source_course_id == course_id
    equivalence_approved = source_alignment.get("source_to_catalog_equivalence_established") is True
    if not identity_matches and not equivalence_approved:
        reject("source_course_identity_unverified")
    if chunk.get("recorded_original_course_id") not in (None, source_course_id):
        reject("recorded_original_course_mismatch")
    if original.get("sha256") and source.get("sha256") and original.get("sha256") != source.get("sha256"):
        reject("original_source_hash_conflict")
    if chunk.get("original_source_sha256") not in (None, original_hash):
        reject("chunk_original_source_hash_mismatch")

    text = chunk.get("text")
    quote = candidate.get("quote")
    chunk_on_page = False
    if not isinstance(text, str) or not text.strip():
        reject("chunk_text_missing")
    elif not page_read or _normalise_text(text) not in _normalise_text(page_text):
        reject("chunk_text_not_on_active_page")
    else:
        chunk_on_page = True
    if not isinstance(quote, str) or not quote.strip():
        reject("quote_missing")
    elif not isinstance(text, str) or quote not in text:
        reject("quote_not_exact_chunk_text")
    if candidate.get("text") not in (None, quote):
        reject("candidate_text_quote_mismatch")
    if candidate.get("source_context") not in (None, text):
        reject("candidate_source_context_mismatch")
    if candidate.get("official_university_document") not in (None, chunk.get("official_university_document")):
        reject("candidate_official_status_mismatch")
    if candidate.get("provenance_is_original_page_exact") not in (
            None, chunk.get("provenance_is_original_page_exact")):
        reject("candidate_original_page_claim_mismatch")

    original_page_status = (
        "verified" if chunk.get("provenance_is_original_page_exact") is True
        else "not_verified_active_project_page_only"
    )
    source_use = _authorization_status(metadata, original_hash)
    project_review = metadata.get("review_approval") or {}
    project_review_status = "recorded" if isinstance(project_review, dict) and project_review.get("approved") is True else "pending"
    human_status = _human_review_status(metadata, course_id, str(chunk_id or ""), index_sha256)
    technical_status = "verified" if not reasons else "rejected"
    return {
        "technical_integrity": technical_status,
        "semantic_support": "not_assessed",
        "human_approval": human_status,
        "project_review": project_review_status,
        "source_use_authorization": source_use,
        "release_eligible": False,
        "course_id": course_id,
        "chunk_id": str(chunk_id or ""),
        "section_id": str(chunk.get("section_id") or ""),
        "active_pdf_page": chunk.get("active_pdf_page"),
        "active_page_read": page_read,
        "full_chunk_on_active_page": chunk_on_page,
        "original_page_mapping": original_page_status,
        "reasons": reasons,
    }
