"""HTTP boundary tests against the project catalog and deterministic Core."""

from fastapi.testclient import TestClient

from src.api.app import app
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
    assert all(course["name_en"] is None or isinstance(course["name_en"], str) for course in payload["courses"])
    assert "source_ref" not in response.text


def test_catalog_endpoint_returns_a_reviewed_english_name_when_available(monkeypatch):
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
