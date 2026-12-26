import json

from src.knowledge.rg08_source_handoff import source_actions


def test_handoff_does_not_create_a_display_decision(tmp_path):
    cid = "0101221"
    (tmp_path / f"{cid}.json").write_text(json.dumps({"source": {"original_course_id": cid}}))
    audit = {"course_profiles": {}, "index_sha256": "evaluated", "courses": {
        cid: {"profile": "candidate_content", "reasons": {}},
    }, "chunks": [{
        "course_id": cid, "chunk_id": "verified", "section_id": "02", "active_pdf_page": 1,
        "technical_integrity": "verified", "original_observation": "no_matching_inventory_binding",
    }]}
    rows, review = source_actions(audit, tmp_path, set())
    assert "printed identity" in rows[0]["owner_next_action"]
    assert review[0]["status"] == "decision_required"
    assert "approved" not in review[0]
