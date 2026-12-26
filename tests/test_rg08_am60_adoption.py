import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.knowledge import rg08_api as api
from src.knowledge.rg08_am60_evaluate import hits_goal
from src import openai_provider
from tests.test_rg08_evidence_validation import make_case


@pytest.mark.parametrize(("first_accepts", "source_present", "retry_accepts", "expected", "calls"), [
    (True, True, True, "evidence_review_pending", 2),
    (False, True, True, "evidence_review_pending", 4),
    (False, False, True, "no_supported_evidence", 4),
    (False, True, False, "no_supported_evidence", 4),
])
def test_knowledge_api_uses_verified_overview_recovery(
        tmp_path, monkeypatch, first_accepts, source_present, retry_accepts, expected, calls):
    course_id, _, index, chunk, quote = make_case(tmp_path)
    index["course_profiles"][course_id]["candidate_chunk_count"] = 1
    if not source_present:
        (tmp_path / chunk["source_file"]).unlink()
    obj = api.KnowledgeAPI(tmp_path / "index.json")
    monkeypatch.setattr(obj, "_load", lambda: index)
    monkeypatch.setattr(api, "_ROOT", tmp_path)
    obj._retriever = Mock()
    obj._retriever.retrieve.return_value = [
        SimpleNamespace(chunk_id=chunk["chunk_id"], course_id=course_id)
    ]
    selection = {"ids": ["S1.1"]}
    initial_review = {"accept": first_accepts, "reason": "synthetic initial review"}
    recovery_review = {"accept": retry_accepts, "reason": "synthetic recovery review"}
    model = Mock(side_effect=[
        json.dumps(value) for value in (selection, initial_review, selection, recovery_review)
    ])
    stages = []

    def generate(prompt, schema, *, stage, **_kwargs):
        stages.append(stage)
        return model(prompt, schema)

    monkeypatch.setattr(openai_provider, "generate_structured_json", generate)

    reply = obj.query(course_id, f"ما موضوعات مقرر {course_id}؟", "ar")

    assert reply["status"] == expected
    assert model.call_count == calls
    assert stages[:2] == [openai_provider.Stage.EVIDENCE_SELECTION, openai_provider.Stage.KNOWLEDGE_GENERATION]
    if calls == 4:
        assert stages[2:] == [openai_provider.Stage.OVERVIEW_RECOVERY] * 2
    obj._retriever.retrieve.assert_called_once()
    assert reply["answer"] == "" and reply["student_facing"] is False
    assert reply["semantic_entailment_verified"] is False
    assert "draft_answer" not in reply
    if expected == "evidence_review_pending":
        assert reply["review_required"] is True
        assert reply["evidence"][0]["quote"] == quote
        assert reply["evidence"][0]["active_pdf_page"] == 1
        assert reply["evidence"][0]["section_id"] == "02"
    else:
        assert reply["evidence"] == []


def test_evaluated_selector_fingerprint_matches_exact_bytes():
    assert hashlib.sha256(Path(api.pipeline.__file__).read_bytes()).hexdigest() == api.PIPELINE_SHA256


@pytest.mark.parametrize("tamper", ["file", "pin"])
def test_selector_integrity_fails_closed_before_retrieval(tmp_path, monkeypatch, tamper):
    index = tmp_path / "index.json"
    index.write_bytes(b"{}")
    monkeypatch.setattr(api, "INDEX_SHA256", hashlib.sha256(index.read_bytes()).hexdigest())
    if tamper == "file":
        selector = tmp_path / "selector.py"
        selector.write_bytes(Path(api.pipeline.__file__).read_bytes() + b"\n# changed\n")
        monkeypatch.setattr(api.pipeline, "__file__", str(selector))
    else:
        monkeypatch.setattr(api, "PIPELINE_SHA256", "0" * 64)
    retrieve = Mock()
    monkeypatch.setattr(api, "Retriever", retrieve)

    reply = api.KnowledgeAPI(index).query("1234567", "What topics does this course cover?", "en")

    assert reply["status"] == "invalid_index"
    assert reply["evidence"] == [] and reply["answer"] == ""
    retrieve.assert_not_called()


def test_historical_candidate_goal_uses_original_status_and_positive_count():
    row = {"status": "evidence_review_pending", "candidate_count": 2, "verified_count": 0}
    assert hits_goal("evidence_review_pending", row)
    assert not hits_goal("verified", row)
    assert not hits_goal("abstain", row)
    assert not hits_goal("evidence_review_pending", {**row, "candidate_count": 0})
