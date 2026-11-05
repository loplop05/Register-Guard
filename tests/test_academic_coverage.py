"""Project-approved course-prerequisite coverage baseline."""
from src.core.catalog import load_catalog


def test_project_approved_catalog_has_complete_prerequisite_coverage():
    courses, prerequisites = load_catalog()

    assert len(courses) == 61
    assert len(prerequisites) == 37

    assert all(
        course["prerequisite_review_status"] == "verified"
        and course["prerequisite_coverage_complete"] is True
        for course in courses.values()
    )
