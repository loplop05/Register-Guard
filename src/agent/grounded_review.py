"""Prepare RG08 candidates for an internal review owner, outside graph state."""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit


def is_review_candidate(response, course_id):
    return (
        isinstance(course_id, str)
        and re.fullmatch(r"[0-9]{7}", course_id) is not None
        and isinstance(response, dict)
        and response.get("api_version") == "rg08_internal_v1"
        and response.get("course_id") == course_id
        and response.get("status") == "evidence_review_pending"
        and response.get("student_facing") is False
        and response.get("answer") == ""
    )


_CITATION_TEXT_LIMITS = {
    "source_id": 80,
    "source_title": 200,
    "source_classification": 100,
    "document_version": 120,
    "section": 120,
    "excerpt": 1600,
}
_INTERNAL_TEXT = re.compile(
    r"(?:[a-f0-9]{64}|(?:^|\s)(?:[A-Z]:[\\/]|/[^\s/]+/|\\\\)|file://)",
    re.IGNORECASE,
)


def _valid_citation(citation, course_id):
    expected = {"course_id", "page", *_CITATION_TEXT_LIMITS}
    if not isinstance(citation, dict) or set(citation) - {"url"} != expected:
        return False
    page = citation["page"]
    if citation["course_id"] != course_id or type(page) is not int or not 1 <= page < 2**53:
        return False
    for field, limit in _CITATION_TEXT_LIMITS.items():
        text = citation[field]
        if (
            not isinstance(text, str)
            or not text.strip()
            or len(text.encode("utf-16-le")) // 2 > limit
            or any(ord(char) < 32 and char not in "\t\n\r" for char in text)
            or _INTERNAL_TEXT.search(text)
        ):
            return False
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", citation["source_id"]):
        return False
    if "url" not in citation:
        return True
    url = citation["url"]
    if not isinstance(url, str) or re.search(r"[\s\\\x00-\x1f\x7f]", url):
        return False
    parsed = urlsplit(url)
    return (
        parsed.scheme == "https"
        and bool(parsed.hostname)
        and parsed.username is None
        and parsed.password is None
        and not _INTERNAL_TEXT.search(unquote(parsed.path).lstrip("/"))
        and not _INTERNAL_TEXT.search(unquote(parsed.query))
        and not _INTERNAL_TEXT.search(unquote(parsed.fragment))
    )


def _approval_dates_valid(approvals):
    # Knowledge checks expiry and scope. Also reject malformed/future issuance.
    if not isinstance(approvals, dict) or not approvals:
        return False
    now = datetime.now(timezone.utc)
    for record in approvals.values():
        issued = datetime.fromisoformat(record["approved_at"])
        expires = datetime.fromisoformat(record["expires_at"])
        if issued.tzinfo is None or expires.tzinfo is None or not issued <= now < expires:
            return False
    return True


def prepare_candidate_review(
    course_id, question, response, *, root, index_path,
    source_id_by_chunk, approvals, source_records, assessor=None,
):
    """Use owner-supplied source IDs and approvals for the exact pinned evidence.

    The caller is internal. The source mapping and approvals must come from
    the owners' review records, never from the student or a model.
    """
    disabled = {
        "status": "disabled", "student_facing": False,
        "answer_draft": "", "citations": [],
    }
    if not is_review_candidate(response, course_id):
        return disabled

    try:
        if not _approval_dates_valid(approvals):
            return disabled
        from src.knowledge.rg08_api import INDEX_SHA256
        from src.knowledge.rg08_evidence_validation import validate_evidence
        from src.knowledge.rg08_release_preparation import prepare_grounded_answer, project_citations
        from src.knowledge.rg08_semantic_validation import assess_claim

        candidates = response.get("evidence")
        if not isinstance(candidates, list) or not 1 <= len(candidates) <= 9:
            return disabled
        raw_index = Path(index_path).read_bytes()
        if hashlib.sha256(raw_index).hexdigest() != INDEX_SHA256:
            return disabled
        index = json.loads(raw_index)
        verified_evidence = []
        semantic_evidence = []
        for candidate in candidates:
            verified = validate_evidence(
                Path(root), index, course_id, candidate, index_sha256=INDEX_SHA256,
            )
            if verified["technical_integrity"] != "verified":
                return disabled
            chunk_id = verified["chunk_id"]
            source_id = source_id_by_chunk.get(chunk_id)
            if not isinstance(source_id, str) or not source_id:
                return disabled
            # Use only exact extractive claims from the technical validation step.
            evidence = {
                "evidence_id": chunk_id, "course_id": course_id,
                "technical_integrity": "verified", "quote": candidate["quote"],
            }
            semantic_evidence.append({
                **evidence, "source_context": candidate.get("source_context", evidence["quote"]),
            })
            verified_evidence.append({
                **evidence, "section_id": verified["section_id"],
                "page": verified["active_pdf_page"], "source_id": source_id,
            })
        if len({item["evidence_id"] for item in verified_evidence}) != len(verified_evidence):
            return disabled

        claims = []
        for evidence in verified_evidence:
            assessment = assess_claim(question, evidence["quote"], semantic_evidence, assessor)
            if (
                assessment["semantic_support"] != "supported_candidate"
                or evidence["evidence_id"] not in assessment.get("supporting_evidence_ids", [])
            ):
                return disabled
            claims.append({
                "claim_id": f"claim-{len(claims) + 1}", "course_id": course_id,
                "text": evidence["quote"],
                "evidence": [{**evidence, "semantic_support": assessment["semantic_support"]}],
            })
        prepared = prepare_grounded_answer(course_id, claims, approvals, INDEX_SHA256)
        if prepared["status"] != "prepared_for_owner_integration":
            return disabled
        projection = project_citations(course_id, claims, approvals, INDEX_SHA256, source_records)
        citations = projection["citations"]
        if (
            projection["status"] != "prepared_for_owner_integration"
            or not isinstance(citations, list)
            or len(citations) != len(claims)
            or not all(_valid_citation(item, course_id) for item in citations)
        ):
            return disabled
    except Exception:
        # Draft Knowledge modules and local model/source data may be unavailable.
        return disabled

    return {
        **disabled, "status": "prepared_for_owner_integration",
        "answer_draft": prepared["answer_draft"], "citations": citations,
    }
