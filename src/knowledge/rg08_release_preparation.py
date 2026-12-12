"""Fail-closed internal answer and citation preparation, disconnected from APIs."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

APPROVAL_KEYS = {"academic_review", "source_use", "release"}
CLAIM_KEYS = {"claim_id", "text", "course_id", "evidence"}
EVIDENCE_KEYS = {
    "evidence_id", "course_id", "technical_integrity", "semantic_support",
    "quote", "page", "section_id", "source_id",
}


def claim_bundle_sha256(claims: list[dict[str, Any]]) -> str:
    rows = []
    for claim in claims:
        rows.append({
            "claim_id": claim.get("claim_id"),
            "course_id": claim.get("course_id"),
            "text": claim.get("text"),
            "evidence": [{key: item.get(key) for key in
                          ("evidence_id", "course_id", "technical_integrity", "semantic_support", "quote", "page", "section_id", "source_id")}
                         for item in claim.get("evidence", []) if isinstance(item, dict)],
        })
    raw = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _active_approval(record: Any) -> bool:
    if not isinstance(record, dict) or record.get("approved") is not True:
        return False
    required = ("reviewer_id", "decision_id", "approved_at", "expires_at")
    if not all(isinstance(record.get(key), str) and record[key].strip() for key in required):
        return False
    try:
        expiry = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
    except ValueError:
        return False
    if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
        return False
    return True


def _approval_gate(claims: list[dict[str, Any]], approvals: Any,
                   index_sha256: str) -> list[str]:
    problems: list[str] = []
    if not isinstance(approvals, dict) or set(approvals) != APPROVAL_KEYS:
        return ["approval_records_missing_or_unexpected"]
    academic, source_use, release = (approvals.get("academic_review"), approvals.get("source_use"), approvals.get("release"))
    if not _active_approval(academic) or academic.get("reviewer_role") != "independent_academic_reviewer":
        problems.append("independent_academic_approval_missing_or_stale")
    if not _active_approval(source_use) or source_use.get("public_redistribution") is not True:
        problems.append("public_source_use_authorization_missing_or_stale")
    if not _active_approval(release) or release.get("reviewer_role") != "academic_release_owner":
        problems.append("academic_release_approval_missing_or_stale")
    claim_ids = {claim.get("claim_id") for claim in claims}
    evidence_ids = {item.get("evidence_id") for claim in claims
                    for item in claim.get("evidence", []) if isinstance(item, dict)}
    source_ids = {item.get("source_id") for claim in claims
                  for item in claim.get("evidence", []) if isinstance(item, dict)}
    expected_bundle = claim_bundle_sha256(claims)
    if isinstance(academic, dict):
        if (academic.get("index_sha256") != index_sha256
                or academic.get("claim_bundle_sha256") != expected_bundle
                or not claim_ids.issubset(set(academic.get("claim_ids") or []))
                or not evidence_ids.issubset(set(academic.get("evidence_ids") or []))):
            problems.append("academic_approval_scope_or_version_mismatch")
    if isinstance(source_use, dict):
        if (source_use.get("index_sha256") != index_sha256
                or not source_ids.issubset(set(source_use.get("source_ids") or []))):
            problems.append("source_authorization_scope_or_version_mismatch")
    if isinstance(release, dict):
        if (release.get("index_sha256") != index_sha256
                or release.get("claim_bundle_sha256") != expected_bundle
                or not claim_ids.issubset(set(release.get("claim_ids") or []))
                or not evidence_ids.issubset(set(release.get("evidence_ids") or []))):
            problems.append("release_scope_or_version_mismatch")
    return problems


def prepare_grounded_answer(course_id: str, claims: list[dict[str, Any]], approvals: Any,
                            index_sha256: str) -> dict[str, Any]:
    """Prepare a reviewed claim bundle; never publishes it to a student."""
    problems: list[str] = []
    if not isinstance(claims, list) or not claims:
        claims = []
        problems.append("claims_missing")
    if not isinstance(course_id, str) or len(course_id) != 7 or not course_id.isdigit():
        problems.append("invalid_course_id")
    seen_claims: set[str] = set()
    for claim in claims:
        if not isinstance(claim, dict) or set(claim) != CLAIM_KEYS:
            problems.append("invalid_claim_shape")
            continue
        claim_id = claim.get("claim_id")
        if not isinstance(claim_id, str) or not claim_id or claim_id in seen_claims:
            problems.append("invalid_or_duplicate_claim_id")
        seen_claims.add(claim_id if isinstance(claim_id, str) else "")
        if claim.get("course_id") != course_id or not isinstance(claim.get("text"), str) or not claim["text"].strip():
            problems.append("claim_course_or_text_invalid")
        evidence = claim.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            problems.append("claim_without_evidence")
            continue
        evidence_ids: set[str] = set()
        for item in evidence:
            if not isinstance(item, dict) or set(item) != EVIDENCE_KEYS:
                problems.append("invalid_evidence_shape")
                continue
            if item.get("course_id") != course_id:
                problems.append("cross_course_evidence")
            evidence_id = item.get("evidence_id")
            if not isinstance(evidence_id, str) or not evidence_id or evidence_id in evidence_ids:
                problems.append("invalid_or_duplicate_claim_evidence_id")
            evidence_ids.add(evidence_id if isinstance(evidence_id, str) else "")
            if item.get("technical_integrity") != "verified":
                problems.append("evidence_integrity_not_verified")
            if item.get("semantic_support") != "supported_candidate":
                problems.append("claim_not_semantically_supported_candidate")
            if not isinstance(item.get("quote"), str) or not item["quote"].strip():
                problems.append("supporting_quote_missing")
            if not isinstance(item.get("page"), int) or isinstance(item.get("page"), bool) or item["page"] < 1:
                problems.append("active_page_invalid")
    problems.extend(_approval_gate(claims, approvals, index_sha256))
    problems = list(dict.fromkeys(problems))
    return {
        "status": "prepared_for_owner_integration" if not problems else "disabled",
        "course_id": course_id if isinstance(course_id, str) else "",
        "claim_bundle_sha256": claim_bundle_sha256(claims),
        "answer_draft": " ".join(claim["text"].strip() for claim in claims
                                  if isinstance(claim, dict) and isinstance(claim.get("text"), str)) if not problems else "",
        "student_facing": False,
        "citations": [],
        "reasons": problems,
    }


def _safe_url(value: Any) -> bool:
    if value in (None, ""):
        return True
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc) and not parsed.username and not parsed.password


def project_citations(course_id: str, claims: list[dict[str, Any]], approvals: Any,
                      index_sha256: str, source_records: Any) -> dict[str, Any]:
    """Project only reviewed fields into an allowlisted internal citation list."""
    prepared = prepare_grounded_answer(course_id, claims, approvals, index_sha256)
    if prepared["status"] != "prepared_for_owner_integration":
        return {"status": "rejected", "citations": [], "student_facing": False,
                "reasons": prepared["reasons"]}
    if not isinstance(source_records, dict):
        return {"status": "rejected", "citations": [], "student_facing": False,
                "reasons": ["approved_source_records_missing"]}
    projected = []
    for claim in claims:
        for evidence in claim["evidence"]:
            source = source_records.get(evidence["source_id"])
            if not isinstance(source, dict) or set(source) - {
                    "approved", "source_id", "display_title", "source_classification",
                    "document_version", "section", "public_url"}:
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_record_invalid"]}
            required = ("source_id", "display_title", "source_classification", "document_version", "section")
            if source.get("approved") is not True or not all(
                    isinstance(source.get(key), str) and source[key].strip() for key in required):
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_record_not_approved"]}
            if source["source_id"] != evidence["source_id"] or not _safe_url(source.get("public_url")):
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_identity_or_url_invalid"]}
            citation = {
                "course_id": course_id,
                "source_id": source["source_id"],
                "source_title": source["display_title"],
                "source_classification": source["source_classification"],
                "document_version": source["document_version"],
                "section": source["section"],
                "page": evidence["page"],
                "excerpt": evidence["quote"],
            }
            if source.get("public_url"):
                citation["url"] = source["public_url"]
            projected.append(citation)
    return {"status": "prepared_for_owner_integration", "citations": projected,
            "student_facing": False, "reasons": []}
