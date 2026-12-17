"""Unit checks for the private review candidate boundary."""

from src.knowledge import rg08_review_candidate


def test_candidate_uses_only_technically_verified_evidence_from_requested_sections(monkeypatch):
    def verify(root, index, course_id, candidate, **kwargs):
        return {"technical_integrity": candidate["integrity"], "section_id": candidate["section_id"]}

    calls = []

    def assess(question, claim, evidence):
        calls.append((claim, evidence[0]["evidence_id"]))
        return {"semantic_support": "supported_candidate"}

    monkeypatch.setattr(rg08_review_candidate, "validate_evidence", verify)
    monkeypatch.setattr(rg08_review_candidate, "assess_claim", assess)
    evidence = [
        {"chunk_id": "A", "quote": "An excerpt", "section_id": "03", "integrity": "verified"},
        {"chunk_id": "B", "quote": "Same scope but invalid", "section_id": "03", "integrity": "rejected"},
        {"chunk_id": "C", "quote": "Different section", "section_id": "02", "integrity": "verified"},
        {"chunk_id": "D", "quote": "An excerpt", "section_id": "03", "integrity": "verified"},
    ]
    for item in evidence:
        item["course_id"] = "0114150"
        item["source_context"] = item["quote"]

    response = {"api_version": "rg08_internal_v1", "course_id": "0114150", "answer": "",
                "student_facing": False, "status": "evidence_review_pending", "evidence": evidence}
    audit = rg08_review_candidate.review_candidate(
        None, None, "0114150", "What is in the outcomes?", response, sections={"03"},
    )
    assert calls == [("An excerpt", "A")]
    assert [item["evidence"]["chunk_id"] for item in audit if item["selected"]] == ["A"]
    assert not rg08_review_candidate.review_candidate(
        None, None, "0112212", "What is in the outcomes?", response,
    )
    assert not rg08_review_candidate.review_candidate(
        None, None, "0114150", "What is in the outcomes?", {**response, "student_facing": True},
    )
