import hashlib
import json
from unittest.mock import Mock

import pytest

from src.knowledge.rg08_retrieval_first_probe import is_overview, recover_overview
from tests.test_rg08_evidence_validation import make_case as make_evidence_case


def make_case(root):
    course, metadata, index, chunk, quote = make_evidence_case(root)
    index["course_profiles"][course]["candidate_chunk_count"] = 1
    return course, metadata, index, chunk, quote


@pytest.mark.parametrize(("question", "language", "expected"), [
    ("ما موضوعات مقرر 1234567؟", "ar", True),
    ("شو مواضيع هالمادة؟", "ar", True),
    ("What topics does course 1234567 cover?", "en", True),
    ("What topics does this course cover?", "en", True),
    ("What topics does course 7654321 cover?", "en", False),
    ("What topics does this course cover about baking?", "en", False),
    ("شو مواضيع هالمادة وهل بقدر أسجلها؟", "ar", False),
    ("What topics does this course cover and how do I bake bread?", "en", False),
    ("Does the course teach sourdough baking?", "en", False),
])
def test_overview_scope(question, language, expected):
    assert is_overview(question, "1234567", language) is expected


@pytest.mark.parametrize(("question", "language"), [
    ("ما موضوعات مقرر 1234567؟", "ar"),
    ("What topics does course 1234567 cover?", "en"),
])
def test_recovers_with_the_original_question_and_exact_same_course_quote(tmp_path, question, language):
    course, _, index, chunk, quote = make_case(tmp_path)
    digest = hashlib.sha256(json.dumps(index).encode()).hexdigest()
    initial = {"status": "relevance_review_rejected", "retrieved_ids": [chunk["chunk_id"]]}
    prompts = []

    def model(prompt, schema):
        prompts.append(prompt)
        data = json.loads(prompt.split("\nDATA:\n")[1].split("\nEND DATA.")[0])
        assert data["question"] == question
        if "ids" in schema["properties"]:
            assert "main topics" in prompt
            return json.dumps({"ids": ["S1.1"]})
        assert "main topics" not in prompt
        assert data["excerpts"][0]["text"] == quote
        return json.dumps({"accept": True, "reason": "synthetic review"})

    result, trace = recover_overview(tmp_path, index, digest, course, question, language, initial, generate=model)
    assert trace == {"attempted": True, "model_calls": 2, "outcome": "verified_internal_candidate"}
    assert result["status"] == "candidate_extractive_review_pending"
    assert result["claims"][0]["quote"] == quote
    assert result["claims"][0]["active_pdf_page"] == 1
    assert result["answer"] == "" and result["student_facing"] is False
    assert len(prompts) == 2


@pytest.mark.parametrize(("responses", "expected_calls"), [
    ([{"ids": ["wrong"]}], 1),
    ([{"ids": []}], 1),
    ([{"ids": ["S1.1"]}, {"accept": False, "reason": "unsupported"}], 2),
    ([{"ids": ["S1.1"]}, {"accept": True}], 2),
    ([TimeoutError("offline")], 1),
])
def test_malformed_negative_or_unavailable_recovery_stays_rejected(tmp_path, responses, expected_calls):
    course, _, index, chunk, _ = make_case(tmp_path)
    initial = {"status": "relevance_review_rejected", "retrieved_ids": [chunk["chunk_id"]]}
    generate = Mock(side_effect=[json.dumps(r) if isinstance(r, dict) else r for r in responses])
    result, trace = recover_overview(tmp_path, index, "a" * 64, course,
                                     "What topics does this course cover?", "en", initial,
                                     generate=generate)
    assert result is initial
    assert trace["model_calls"] == generate.call_count == expected_calls


def test_accepted_reselection_still_rejects_outdated_source_bytes(tmp_path):
    course, _, index, chunk, _ = make_case(tmp_path)
    (tmp_path / chunk["source_file"]).unlink()
    initial = {"status": "relevance_review_rejected", "retrieved_ids": [chunk["chunk_id"]]}
    model = Mock(side_effect=['{"ids":["S1.1"]}', '{"accept":true,"reason":"synthetic review"}'])
    result, trace = recover_overview(tmp_path, index, "b" * 64, course,
                                     "What topics does this course cover?", "en", initial,
                                     generate=model)
    assert result is initial
    assert trace["outcome"] == "technical_rejection"


@pytest.mark.parametrize("status", ["no_supported_evidence", "core_only", "profile_only",
                                    "generation_unavailable", "candidate_extractive_review_pending"])
def test_never_retries_other_baseline_outcomes(status, tmp_path):
    model = Mock()
    initial = {"status": status}
    result, trace = recover_overview(tmp_path, {}, "", "1234567", "What topics does this course cover?",
                                     "en", initial, generate=model)
    assert result is initial and not trace["attempted"]
    model.assert_not_called()


def test_cross_course_replay_never_reaches_model(tmp_path):
    course, _, index, chunk, _ = make_case(tmp_path)
    initial = {"status": "relevance_review_rejected", "retrieved_ids": ["foreign-" + chunk["chunk_id"]]}
    model = Mock()
    result, trace = recover_overview(tmp_path, index, "", course,
                                     "What topics does this course cover?", "en", initial, generate=model)
    assert result is initial and trace["outcome"] == "retrieval_error"
    model.assert_not_called()
