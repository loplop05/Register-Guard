"""Regression tests for Ammar-owned contracts and deterministic rules."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.contracts import AcademicContext, Course, Prerequisite
from src.core.academic_rules import AcademicRulesValidationError, load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility
from src.knowledge.course_matcher import match_course


def make_course(
    course_id: str,
    *,
    coverage_complete: bool = True,
    prerequisite_review_status: str = "verified",
) -> Course:
    return {
        "course_id": course_id,
        "name_ar": f"Test {course_id}",
        "credits": 3,
        "category": "major_required",
        "review_status": "verified",
        "prerequisite_review_status": prerequisite_review_status,
        "prerequisite_coverage_complete": coverage_complete,
        "source_ref": "synthetic_test_source",
    }  # type: ignore[return-value]


def make_prerequisite(course_id: str, required_course_id: str) -> Prerequisite:
    return {
        "course_id": course_id,
        "required_course_id": required_course_id,
        "review_status": "verified",
        "source_ref": "synthetic_test_rule",
    }


class AcademicRuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = load_academic_rules()

    def check_one(
        self,
        course_id: str,
        *,
        context: AcademicContext | None = None,
        courses: dict[str, Course] | None = None,
        prerequisites: list[Prerequisite] | None = None,
        completed: list[str] | None = None,
        desired: list[str] | None = None,
    ):
        catalog = courses or {course_id: make_course(course_id)}
        return check_eligibility(
            completed or [],
            desired or [course_id],
            catalog,
            prerequisites or [],
            academic_context=context,
            academic_rules=self.rules,
        )[0]

    def test_academic_rule_file_has_expected_special_courses(self) -> None:
        self.assertEqual(
            self.rules.credit_approval_course_ids,
            frozenset(
                {
                    "0142490",
                    "0142491",
                    "0142492",
                    "0142451",
                    "0142453",
                }
            ),
        )
        self.assertEqual(self.rules.minimum_completed_passed_credit_hours, 90)
        self.assertIn("0420101", self.rules.final_semester_course_ids)

    def test_invalid_academic_rule_file_is_rejected(self) -> None:
        invalid_data = {
            "rules_review_status": "needs_review",
            "credit_and_approval_conditions": {},
            "course_specific_registration_conditions": {},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "academic_rules.json"
            path.write_text(json.dumps(invalid_data), encoding="utf-8")
            with self.assertRaises(AcademicRulesValidationError):
                load_academic_rules(path)

    def test_old_four_argument_call_stays_compatible(self) -> None:
        course_id = "1000001"
        check = check_eligibility(
            [],
            [course_id],
            {course_id: make_course(course_id)},
            [],
        )[0]
        self.assertEqual(check["status"], "eligible")
        self.assertEqual(check["unmet_conditions"], [])

    def test_legacy_course_without_coverage_flag_fails_closed(self) -> None:
        course_id = "1000001"
        legacy_course = make_course(course_id)
        del legacy_course["prerequisite_coverage_complete"]

        check = check_eligibility(
            [],
            [course_id],
            {course_id: legacy_course},
            [],
            academic_rules=self.rules,
        )[0]

        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "prerequisite_coverage",
        )

    def test_reviewed_relation_is_not_complete_coverage(self) -> None:
        courses, prerequisites = load_catalog()
        check = check_eligibility(
            ["0101140"],
            ["0142230"],
            courses,
            prerequisites,
            academic_rules=self.rules,
        )[0]
        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "prerequisite_coverage",
        )

    def test_actual_catalog_regression_examples_fail_closed(self) -> None:
        courses, prerequisites = load_catalog()
        context: AcademicContext = {
            "completed_passed_credit_hours": 90,
            "department_approvals": {"0142490": "yes"},
        }
        checks = check_eligibility(
            ["0101140", "0125130"],
            ["0142230", "0142231", "0142490"],
            courses,
            prerequisites,
            academic_context=context,
            academic_rules=self.rules,
        )
        self.assertEqual(
            {check["course_id"]: check["status"] for check in checks},
            {
                "0142230": "needs_review",
                "0142231": "needs_review",
                "0142490": "needs_review",
            },
        )

    def test_all_five_restricted_courses_pass_at_90_hours_with_approval(self) -> None:
        for course_id in self.rules.credit_approval_course_ids:
            with self.subTest(course_id=course_id):
                context: AcademicContext = {
                    "completed_passed_credit_hours": 90,
                    "department_approvals": {course_id: "yes"},
                }
                self.assertEqual(
                    self.check_one(course_id, context=context)["status"],
                    "eligible",
                )

    def test_89_hours_is_ineligible(self) -> None:
        course_id = "0142490"
        context: AcademicContext = {
            "completed_passed_credit_hours": 89,
            "department_approvals": {course_id: "yes"},
        }
        check = self.check_one(course_id, context=context)
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(
            {issue["code"] for issue in check["unmet_conditions"]},
            {"completed_passed_credit_hours"},
        )

    def test_missing_department_approval_is_ineligible(self) -> None:
        course_id = "0142490"
        context: AcademicContext = {
            "completed_passed_credit_hours": 90,
            "department_approvals": {course_id: "no"},
        }
        check = self.check_one(course_id, context=context)
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(check["unmet_conditions"][0]["code"], "department_approval")

    def test_unknown_restricted_course_inputs_need_review(self) -> None:
        check = self.check_one("0142490", context={})
        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(
            {issue["code"] for issue in check["unmet_conditions"]},
            {"completed_passed_credit_hours", "department_approval"},
        )

    def test_military_science_final_semester_states(self) -> None:
        course_id = "0420101"
        expected = {
            "yes": "eligible",
            "no": "ineligible",
            "unknown": "needs_review",
        }
        for value, status in expected.items():
            with self.subTest(value=value):
                context: AcademicContext = {
                    "is_final_semester": value  # type: ignore[typeddict-item]
                }
                self.assertEqual(
                    self.check_one(course_id, context=context)["status"],
                    status,
                )

    def test_same_term_request_does_not_satisfy_prerequisite(self) -> None:
        prerequisite_id = "1000001"
        course_id = "1000002"
        courses = {
            prerequisite_id: make_course(prerequisite_id),
            course_id: make_course(course_id),
        }
        checks = check_eligibility(
            [],
            [prerequisite_id, course_id],
            courses,
            [make_prerequisite(course_id, prerequisite_id)],
            academic_rules=self.rules,
        )
        self.assertEqual(checks[0]["status"], "eligible")
        self.assertEqual(checks[1]["status"], "ineligible")
        self.assertEqual(checks[1]["missing_prerequisites"], [prerequisite_id])

    def test_completed_prerequisite_produces_eligible(self) -> None:
        prerequisite_id = "1000001"
        course_id = "1000002"
        courses = {
            prerequisite_id: make_course(prerequisite_id),
            course_id: make_course(course_id),
        }
        check = self.check_one(
            course_id,
            courses=courses,
            prerequisites=[make_prerequisite(course_id, prerequisite_id)],
            completed=[prerequisite_id],
        )
        self.assertEqual(check["status"], "eligible")

    def test_alternatives_exclude_restricted_course_without_context(self) -> None:
        ordinary_id = "1000001"
        restricted_id = "0142490"
        courses = {
            ordinary_id: make_course(ordinary_id),
            restricted_id: make_course(restricted_id),
        }
        alternatives = find_alternatives(
            [],
            [],
            courses,
            [],
            academic_rules=self.rules,
        )
        self.assertEqual(
            [alternative["course_id"] for alternative in alternatives],
            [ordinary_id],
        )

    def test_matcher_result_flows_into_special_rule_check(self) -> None:
        match = match_course("Field Training")
        self.assertEqual(match["status"], "matched")
        self.assertEqual(match["course_id"], "0142490")
        course_id = match["course_id"]
        self.assertIsNotNone(course_id)
        assert course_id is not None

        courses, prerequisites = load_catalog()
        context: AcademicContext = {
            "completed_passed_credit_hours": 89,
            "department_approvals": {"0142490": "yes"},
        }
        check = check_eligibility(
            [],
            [course_id],
            courses,
            prerequisites,
            academic_context=context,
            academic_rules=self.rules,
        )[0]
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "completed_passed_credit_hours",
        )


if __name__ == "__main__":
    unittest.main()
