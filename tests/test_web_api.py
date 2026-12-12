"""HTTP boundary tests against the project catalog and deterministic Core."""

import csv
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.app import app
from src.api import advisor_runtime
from src.core.academic_rules import load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility

client = TestClient(app)


def test_catalog_endpoint_serves_real_project_catalog_without_internal_sources():
    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    payload = response.json()
    assert payload["catalog_count"] == 61
    assert payload["data_source"] == "project_reviewed_pilot"
    assert any(course["course_id"] == "0420101" for course in payload["courses"])
    assert all("name_en" in course for course in payload["courses"])
    assert all(isinstance(course["name_en"], str) and course["name_en"].strip() for course in payload["courses"])
    assert "source_ref" not in response.text


def test_catalog_endpoint_preserves_english_and_arabic_names_by_course_id():
    courses_path = Path(__file__).resolve().parents[1] / "data" / "plan" / "courses.csv"
    names_path = Path(__file__).resolve().parents[1] / "data" / "plan" / "course_names_en.csv"
    with courses_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        assert tuple(reader.fieldnames or ()) == (
            "course_id",
            "name_ar",
            "credits",
            "category",
            "review_status",
            "source_ref",
            "prerequisite_review_status",
            "prerequisite_coverage_complete",
        )
        catalog_rows = {row["course_id"]: row for row in reader}
    with names_path.open(encoding="utf-8-sig", newline="") as handle:
        name_rows = {row["course_id"]: row for row in csv.DictReader(handle)}

    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    api_courses = {course["course_id"]: course for course in response.json()["courses"]}
    assert set(api_courses) == set(catalog_rows) == set(name_rows)
    assert len(api_courses) == 61
    allowed_name_classes = {
        "source_english_title_unverified",
        "project_translation",
        "project_descriptor",
        "project_reviewed_label",
    }
    assert Counter(row["name_en_classification"] for row in name_rows.values()) == {
        "source_english_title_unverified": 5,
        "project_translation": 21,
        "project_descriptor": 6,
        "project_reviewed_label": 29,
    }
    for course_id, row in catalog_rows.items():
        assert name_rows[course_id]["name_en"].strip()
        assert name_rows[course_id]["name_en_classification"] in allowed_name_classes
        assert api_courses[course_id]["name_en"] == name_rows[course_id]["name_en"]
        assert api_courses[course_id]["name_ar"] == row["name_ar"]

    assert api_courses["0420101"]["course_id"] == "0420101"
    assert api_courses["0142436"]["name_en"] == "Machine Learning Applications"
    assert api_courses["0142490"]["name_en"] == "Field Training"


def test_catalog_endpoint_returns_english_name_when_available(monkeypatch):
    course = {
        "name_ar": "مقرر تجريبي",
        "name_en": "Synthetic course name",
        "credits": 3,
        "category": "university_required",
        "review_status": "verified",
        "prerequisite_review_status": "verified",
        "prerequisite_coverage_complete": True,
    }
    monkeypatch.setattr("src.api.app.load_catalog", lambda: ({"0420101": course}, []))

    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    assert response.json()["courses"][0]["name_en"] == "Synthetic course name"


def test_invalid_english_name_sidecar_does_not_block_core_catalog(tmp_path, monkeypatch):
    sidecar = tmp_path / "course_names_en.csv"
    sidecar.write_text(
        "course_id,name_en,name_en_classification\n"
        "0420101,Incomplete mapping,project_reviewed_label\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("src.core.catalog._ENGLISH_NAMES_PATH", sidecar)

    courses, _ = load_catalog()

    assert len(courses) == 61
    assert all("name_en" not in course for course in courses.values())


def test_eligibility_endpoint_returns_exact_core_status_for_a_user_request():
    request = {
        "completed_course_ids": [],
        "desired_course_ids": ["0420101"],
        "message": "Check this course",
        "academic_context": {"completed_passed_credit_hours": 0},
    }
    response = client.post("/api/v1/eligibility/check", json=request)

    assert response.status_code == 200
    payload = response.json()
    courses, prerequisites = load_catalog()
    expected = check_eligibility(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=request["academic_context"],
        academic_rules=load_academic_rules(),
    )
    expected_alternatives = find_alternatives(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=request["academic_context"],
        academic_rules=load_academic_rules(),
    )
    assert payload["checks"][0]["status"] == expected[0]["status"]
    assert [item["course_id"] for item in payload["alternatives"]] == [
        item["course_id"] for item in expected_alternatives
    ]
    assert payload["checks"][0]["course_id"] == "0420101"
    assert payload["data_source"] == "project_reviewed_pilot"
    assert "retrieved_evidence" not in response.text
    assert "source_refs" not in response.text


def test_eligibility_endpoint_accepts_frontend_selection_field_names():
    response = client.post(
        "/api/v1/eligibility/check",
        json={"completed": [], "desired": ["0420101"], "message": "Check this course"},
    )

    assert response.status_code == 200
    assert response.json()["checks"][0]["course_id"] == "0420101"


def test_eligibility_endpoint_rejects_malformed_ids_and_unknown_fields():
    malformed = client.post(
        "/api/v1/eligibility/check",
        json={"completed_course_ids": [], "desired_course_ids": ["420101"]},
    )
    unknown_field = client.post(
        "/api/v1/eligibility/check",
        json={
            "completed_course_ids": [],
            "desired_course_ids": ["0420101"],
            "retrieved_evidence": [{"text": "private"}],
        },
    )

    assert malformed.status_code == 422
    assert unknown_field.status_code == 422


def test_eligibility_endpoint_rejects_non_ascii_course_digits():
    response = client.post(
        "/api/v1/eligibility/check",
        json={"completed_course_ids": [], "desired_course_ids": ["٠٤٢٠١٠١"]},
    )

    assert response.status_code == 422


def test_health_endpoint_requires_a_loadable_catalog():
    assert load_catalog()[0]
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "catalog": "available"}


def test_advisor_endpoint_keeps_private_state_server_side_and_clears_conversation(monkeypatch):
    class FakeGraph:
        calls = []

        def invoke(self, payload, config):
            self.calls.append((payload, config))
            return {
                "course_operation_outcomes": [{"status": "blocked"}],
                "answer": "PRIVATE_RG08_SENTINEL",
                "retrieved_evidence": [{"quote": "PRIVATE_RG08_SENTINEL"}],
            }

    graph = FakeGraph()
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: graph)
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: object())
    monkeypatch.setattr(
        advisor_runtime,
        "runtime_readiness",
        lambda: {"status": "configured", "catalog": "available", "deepseek": "configured", "knowledge": "verified", "content_release": "review_pending"},
    )
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())

    first = client.post("/api/v1/advisor/message", json={"message": "What topics does 0114150 cover?"})
    assert first.status_code == 200
    payload = first.json()
    assert set(payload) == {"conversation_id", "kind", "text"}
    assert payload["kind"] == "review"
    assert "PRIVATE_RG08_SENTINEL" not in first.text
    identifier = payload["conversation_id"]

    second = client.post("/api/v1/advisor/message", json={"message": "And this course?", "conversation_id": identifier})
    assert second.status_code == 200
    assert second.json()["conversation_id"] == identifier
    assert len(graph.calls) == 2
    assert all(call[1]["configurable"]["thread_id"] == identifier for call in graph.calls)

    assert client.post("/api/v1/advisor/reset", json={"conversation_id": identifier}).status_code == 204
    expired = client.post("/api/v1/advisor/message", json={"message": "Hello", "conversation_id": identifier})
    assert expired.status_code == 410


def test_advisor_readiness_reports_configuration_without_secrets():
    response = client.get("/api/v1/advisor/readiness")
    assert response.status_code == 200
    assert set(response.json()) == {"status", "catalog", "deepseek", "knowledge", "content_release"}
    assert "DEEPSEEK_API_KEY" not in response.text
    assert "RG08_INDEX" not in response.text


def test_advisor_reply_does_not_publish_positive_status_from_unverified_agent_facts():
    kind, text = advisor_runtime._reply(
        {
            "advisor_status": "ready",
            "answer": "You are eligible.",
            "checks": [{"course_id": "0420101", "status": "eligible"}],
        },
        "Can I take 0420101? I am not in my final semester.",
    )
    assert kind == "review"
    assert "eligible" not in text.lower()
