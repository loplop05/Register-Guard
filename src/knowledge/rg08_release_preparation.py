"""Fail-closed internal answer and citation preparation, disconnected from APIs."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

APPROVAL_KEYS = {"academic_review", "source_use", "release"}
CLAIM_KEYS = {"claim_id", "text", "course_id", "evidence"}
EVIDENCE_KEYS = {
    "evidence_id", "course_id", "technical_integrity", "semantic_support",
    "quote", "page", "section_id", "source_id",
}
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,159}")
_DIGEST = re.compile(r"[a-f0-9]{64}")
_PRIVATE_TEXT = re.compile(r"[a-f0-9]{64}|file://|(?:^|\s)(?:[A-Z]:[\\/]|/[^\s/]+/|\\\\)", re.I)


def _identifier(value: Any) -> bool:
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def _matches(pattern: str, value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _text(value: Any, limit: int) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    if any(ord(char) < 32 and char not in "\t\n\r" or 0xD800 <= ord(char) <= 0xDFFF for char in value):
        return False
    return len(value.encode("utf-16-le")) // 2 <= limit


def _covers(scope: Any, required: set[str]) -> bool:
    return isinstance(scope, list) and all(_identifier(item) for item in scope) and required <= set(scope)


def claim_bundle_sha256(claims: list[dict[str, Any]]) -> str:
    course_id = claims[0].get("course_id") if isinstance(claims, list) and claims and isinstance(claims[0], dict) else None
    if _claim_problems(course_id, claims):
        raise ValueError("invalid_claim_bundle")
    return _fingerprint(claims)


def _fingerprint(claims: list[dict[str, Any]]) -> str:
    rows = []
    for claim in claims:
        rows.append({
            "claim_id": claim.get("claim_id"),
            "course_id": claim.get("course_id"),
            "text": claim.get("text"),
            "evidence": [{key: item.get(key) for key in
                          ("evidence_id", "course_id", "technical_integrity", "semantic_support", "quote", "page", "section_id", "source_id")}
                         for item in claim["evidence"]],
        })
    raw = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _active_approval(record: Any, now: datetime) -> bool:
    if not isinstance(record, dict) or record.get("approved") is not True:
        return False
    required = ("reviewer_id", "decision_id", "approved_at", "expires_at")
    if not all(_text(record.get(key), 160) for key in required):
        return False
    try:
        issued = datetime.fromisoformat(record["approved_at"])
        expiry = datetime.fromisoformat(record["expires_at"])
        return issued.tzinfo is not None and expiry.tzinfo is not None and issued <= now < expiry
    except (ValueError, OverflowError):
        return False


def _approval_gate(claims: list[dict[str, Any]], approvals: Any,
                   index_sha256: str, expected_bundle: str) -> list[str]:
    problems: list[str] = []
    if not isinstance(approvals, dict) or set(approvals) != APPROVAL_KEYS:
        return ["approval_records_missing_or_unexpected"]
    academic, source_use, release = (approvals.get("academic_review"), approvals.get("source_use"), approvals.get("release"))
    now = datetime.now(timezone.utc)
    if not _active_approval(academic, now) or academic.get("reviewer_role") != "independent_academic_reviewer":
        problems.append("independent_academic_approval_missing_or_stale")
    if not _active_approval(source_use, now) or source_use.get("public_redistribution") is not True:
        problems.append("public_source_use_authorization_missing_or_stale")
    if not _active_approval(release, now) or release.get("reviewer_role") != "academic_release_owner":
        problems.append("academic_release_approval_missing_or_stale")
    claim_ids = {claim.get("claim_id") for claim in claims}
    evidence_ids = {item.get("evidence_id") for claim in claims
                    for item in claim.get("evidence", []) if isinstance(item, dict)}
    source_ids = {item.get("source_id") for claim in claims
                  for item in claim.get("evidence", []) if isinstance(item, dict)}
    if isinstance(academic, dict):
        if (academic.get("index_sha256") != index_sha256
                or academic.get("claim_bundle_sha256") != expected_bundle
                or not _covers(academic.get("claim_ids"), claim_ids)
                or not _covers(academic.get("evidence_ids"), evidence_ids)):
            problems.append("academic_approval_scope_or_version_mismatch")
    if isinstance(source_use, dict):
        if (source_use.get("index_sha256") != index_sha256
                or not _covers(source_use.get("source_ids"), source_ids)):
            problems.append("source_authorization_scope_or_version_mismatch")
    if isinstance(release, dict):
        if (release.get("index_sha256") != index_sha256
                or release.get("claim_bundle_sha256") != expected_bundle
                or not _covers(release.get("claim_ids"), claim_ids)
                or not _covers(release.get("evidence_ids"), evidence_ids)):
            problems.append("release_scope_or_version_mismatch")
    return problems


def _claim_problems(course_id: Any, claims: Any) -> list[str]:
    problems: list[str] = []
    if not isinstance(claims, list) or not claims:
        claims = []
        problems.append("claims_missing")
    if not _matches(r"[0-9]{7}", course_id):
        problems.append("invalid_course_id")
    seen_claims: set[str] = set()
    for claim in claims:
        if not isinstance(claim, dict) or set(claim) != CLAIM_KEYS:
            problems.append("invalid_claim_shape")
            continue
        claim_id = claim.get("claim_id")
        if not _identifier(claim_id) or claim_id in seen_claims:
            problems.append("invalid_or_duplicate_claim_id")
        seen_claims.add(claim_id if isinstance(claim_id, str) else "")
        if claim.get("course_id") != course_id or not _text(claim.get("text"), 4000):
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
            if not _identifier(evidence_id) or evidence_id in evidence_ids:
                problems.append("invalid_or_duplicate_claim_evidence_id")
            evidence_ids.add(evidence_id if isinstance(evidence_id, str) else "")
            if item.get("technical_integrity") != "verified":
                problems.append("evidence_integrity_not_verified")
            if item.get("semantic_support") != "supported_candidate":
                problems.append("claim_not_semantically_supported_candidate")
            if not _text(item.get("quote"), 1600):
                problems.append("supporting_quote_missing")
            if type(item.get("page")) is not int or not 1 <= item["page"] < 2**53:
                problems.append("active_page_invalid")
            if not _identifier(item.get("source_id")) or not _identifier(item.get("section_id")):
                problems.append("source_or_section_id_invalid")
    return problems


def prepare_grounded_answer(course_id: str, claims: list[dict[str, Any]], approvals: Any,
                            index_sha256: str) -> dict[str, Any]:
    """Prepare a reviewed claim bundle; never publishes it to a student."""
    problems = _claim_problems(course_id, claims)
    if not isinstance(index_sha256, str) or not _DIGEST.fullmatch(index_sha256):
        problems.append("index_version_invalid")
    fingerprint = None
    if not problems:
        fingerprint = _fingerprint(claims)
        problems.extend(_approval_gate(claims, approvals, index_sha256, fingerprint))
    problems = list(dict.fromkeys(problems))
    return {
        "status": "prepared_for_owner_integration" if not problems else "disabled",
        "course_id": course_id if isinstance(course_id, str) else "",
        "claim_bundle_sha256": fingerprint,
        "answer_draft": " ".join(claim["text"].strip() for claim in claims) if not problems else "",
        "student_facing": False,
        "citations": [],
        "reasons": problems,
    }


def _safe_url(value: Any) -> bool:
    if value in (None, ""):
        return True
    if not _text(value, 2048) or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        return False
    try:
        parsed = urlsplit(value)
        port = parsed.port
        return (
            parsed.scheme == "https" and bool(parsed.hostname)
            and parsed.username is None and parsed.password is None
            and (port is None or port > 0)
            and not _PRIVATE_TEXT.search(unquote(value))
        )
    except ValueError:
        return False


def _binding_matches(source: dict, evidence: dict, index_sha256: str) -> bool:
    entries = source.get("evidence_bindings")
    if not isinstance(entries, dict):
        return False
    binding = entries.get(evidence["evidence_id"])
    return isinstance(binding, dict) and binding == {
        "index_sha256": index_sha256,
        "course_id": evidence["course_id"],
        "section_id": evidence["section_id"],
        "active_project_page": evidence["page"],
        "excerpt": evidence["quote"],
    } and type(binding["active_project_page"]) is int


def source_projection_sha256(citations: list[dict[str, Any]]) -> str:
    """Fingerprint the exact display records and their order for owner review."""
    raw = json.dumps(citations, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_source_binding(root: Path, index_bytes: bytes, index_sha256: str,
                          candidate: dict, reviewed: Any) -> dict[str, Any] | None:
    """Check an owner-supplied mapping against the exact private source and excerpt."""
    from .rg08_evidence_validation import validate_evidence

    if not isinstance(index_bytes, bytes) or hashlib.sha256(index_bytes).hexdigest() != index_sha256:
        return None
    if not isinstance(reviewed, dict) or not isinstance(candidate, dict):
        return None
    course_id = reviewed.get("course_id")
    chunk_id = reviewed.get("chunk_id")
    source_id = reviewed.get("source_id")
    if not _matches(r"[0-9]{7}", course_id) or not _identifier(chunk_id) or not _identifier(source_id):
        return None
    if source_id == chunk_id or _PRIVATE_TEXT.search(source_id):
        return None
    try:
        index = json.loads(index_bytes)
    except (ValueError, UnicodeError):
        return None
    if (not isinstance(index, dict) or not isinstance(index.get("chunks"), list)
            or not isinstance(index.get("course_profiles"), dict)):
        return None
    if (not _matches(r"[a-f0-9]{64}", candidate.get("active_pdf_sha256"))
            or not _text(candidate.get("source_class"), 100)):
        return None
    verified = validate_evidence(root, index, course_id, candidate, index_sha256=index_sha256)
    if verified["technical_integrity"] != "verified" or verified["chunk_id"] != chunk_id:
        return None
    binding = {
        "index_sha256": index_sha256, "course_id": course_id,
        "section_id": verified["section_id"], "active_project_page": verified["active_pdf_page"],
        "excerpt": candidate["quote"],
    }
    expected = {
        **binding, "chunk_id": chunk_id, "source_id": source_id,
        "active_pdf_sha256": candidate["active_pdf_sha256"],
        "source_class": candidate["source_class"],
    }
    if reviewed != expected or type(reviewed["active_project_page"]) is not int:
        return None
    return {"chunk_id": chunk_id, "source_id": source_id, "evidence_binding": binding}


def project_citations(course_id: str, claims: list[dict[str, Any]], approvals: Any,
                      index_sha256: str, source_records: Any, *,
                      require_bound: bool = False) -> dict[str, Any]:
    """Project only reviewed fields into an allowlisted internal citation list."""
    prepared = prepare_grounded_answer(course_id, claims, approvals, index_sha256)
    if prepared["status"] != "prepared_for_owner_integration":
        return {"status": "rejected", "citations": [], "student_facing": False,
                "reasons": prepared["reasons"]}
    if not isinstance(source_records, dict):
        return {"status": "rejected", "citations": [], "student_facing": False,
                "reasons": ["approved_source_records_missing"]}
    projected = []
    binding_flags = []
    for claim in claims:
        for evidence in claim["evidence"]:
            source = source_records.get(evidence["source_id"])
            if not isinstance(source, dict) or set(source) - {
                    "approved", "source_id", "display_title", "source_classification",
                    "document_version", "section", "public_url", "evidence_bindings"}:
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_record_invalid"]}
            limits = {"source_id": 80, "display_title": 200, "source_classification": 100,
                      "document_version": 120, "section": 120}
            if source.get("approved") is not True or not all(
                    _text(source.get(key), limit) and not _PRIVATE_TEXT.search(source[key])
                    for key, limit in limits.items()):
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_record_not_approved"]}
            if (source["source_id"] != evidence["source_id"] or not _safe_url(source.get("public_url"))
                    or not _identifier(source["source_id"]) or source["source_id"] == evidence["evidence_id"]
                    or _PRIVATE_TEXT.search(evidence["quote"])):
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_identity_or_url_invalid"]}
            bound = "evidence_bindings" in source
            binding_flags.append(bound)
            if bound and not _binding_matches(source, evidence, index_sha256):
                return {"status": "rejected", "citations": [], "student_facing": False,
                        "reasons": ["source_evidence_binding_mismatch"]}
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
    # The older Agent fixtures can still rehearse the internal projection. A
    # real binding also needs approval of the exact title, version and link.
    bound_projection = require_bound or any(binding_flags) or any(
        "source_projection_sha256" in record for record in approvals.values()
    )
    if bound_projection:
        fingerprint = source_projection_sha256(projected)
        if not all(binding_flags) or any(
            record.get("source_projection_sha256") != fingerprint for record in approvals.values()
        ):
            return {"status": "rejected", "citations": [], "student_facing": False,
                    "reasons": ["source_projection_approval_mismatch"]}
    return {"status": "prepared_for_owner_integration", "citations": projected,
            "student_facing": False, "reasons": []}
