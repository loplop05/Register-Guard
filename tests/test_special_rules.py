"""Regression tests for Ammar-owned contracts and deterministic rules."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.contracts import AcademicContext, Course, Prerequisite
from src.core.academic_rules import AcademicRulesValidationError, load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import _parse_courses, load_catalog
from src.core.checker import check_eligibility
from src.knowledge.course_matcher import match_course


def make_course(
    course_id: str,
    *,
    category: str = "major_required",
    coverage_complete: bool = True,
    prerequisite_review_status: str = "verified",
) -> Course:
    return {
        "course_id": course_id,
        "name_ar": f"Test {course_id}",
        "credits": 3,
        "category": category,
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
        self.assertEqual(self.rules.maximum_major_elective_courses, 3)
        self.assertEqual(self.rules.remedial_waiver_min_score, 50)
        self.assertEqual(self.rules.following_course_waiver_min_score, 80)
        self.assertEqual(
            set(self.rules.placement_exams),
            {"computer", "arabic", "english"},
        )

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

    def test_unsupported_course_specific_condition_is_rejected(self) -> None:
        rules_path = Path("data/plan/academic_rules.json")
        invalid_data = json.loads(rules_path.read_text(encoding="utf-8"))
        invalid_data["course_specific_registration_conditions"]["0999999"] = {
            "condition": "future_unhandled_rule",
            "review_status": "verified",
            "source_ref": "synthetic_test_source",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "academic_rules.json"
            path.write_text(json.dumps(invalid_data), encoding="utf-8")
            with self.assertRaisesRegex(
                AcademicRulesValidationError,
                "Unsupported course-specific rule condition",
            ):
                load_academic_rules(path)

    def test_duplicate_catalog_header_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "courses.csv"
            path.write_text(
                "course_id,name_ar,credits,category,review_status,review_status,"
                "source_ref,prerequisite_review_status,prerequisite_coverage_complete\n"
                "1000001,Test,3,major_required,needs_review,verified,synthetic,"
                "verified,true\n",
                encoding="utf-8",
            )
            courses, errors = _parse_courses(path)
        self.assertEqual(courses, {})
        self.assertTrue(any("duplicate columns" in error for error in errors))

    def test_unknown_completed_course_needs_review(self) -> None:
        check = check_eligibility(
            ["9999999"],
            ["9999999"],
            {},
            [],
            academic_rules=self.rules,
        )[0]
        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(check["unmet_conditions"][0]["code"], "unknown_course")

    def test_invalid_elective_limit_is_rejected(self) -> None:
        rules_path = Path("data/plan/academic_rules.json")
        invalid_data = json.loads(rules_path.read_text(encoding="utf-8"))
        invalid_data["elective_limits"]["major_elective"][
            "maximum_completed_courses"
        ] = -1
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "academic_rules.json"
            path.write_text(json.dumps(invalid_data), encoding="utf-8")
            with self.assertRaises(AcademicRulesValidationError):
                load_academic_rules(path)

    def test_non_contiguous_placement_ranges_are_rejected(self) -> None:
        rules_path = Path("data/plan/academic_rules.json")
        invalid_data = json.loads(rules_path.read_text(encoding="utf-8"))
        invalid_data["placement_exams"]["results"][0]["score_max"] = 48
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
        courses = {cid: dict(c) for cid, c in courses.items()}
        courses["0142230"]["prerequisite_coverage_complete"] = False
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

    def test_actual_catalog_regression_examples_with_verified_coverage(self) -> None:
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
                "0142230": "eligible",
                "0142231": "eligible",
                "0142490": "eligible",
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

    def test_placement_score_boundaries_for_following_course(self) -> None:
        remedial_id = "0120001"
        following_id = "0125130"
        courses = {
            remedial_id: make_course(remedial_id, category="remedial"),
            following_id: make_course(following_id),
        }
        prerequisites = [make_prerequisite(following_id, remedial_id)]
        expected = {
            49: "ineligible",
            50: "eligible",
            79: "eligible",
            80: "already_completed",
        }

        for score, status in expected.items():
            with self.subTest(score=score):
                check = self.check_one(
                    following_id,
                    context={"placement_exam_scores": {"computer": score}},
                    courses=courses,
                    prerequisites=prerequisites,
                )
                self.assertEqual(check["status"], status)

    def test_missing_or_invalid_placement_score_needs_review(self) -> None:
        remedial_id = "0120001"
        following_id = "0125130"
        courses = {
            remedial_id: make_course(remedial_id, category="remedial"),
            following_id: make_course(following_id),
        }
        prerequisites = [make_prerequisite(following_id, remedial_id)]
        contexts: list[AcademicContext | None] = [
            None,
            {"placement_exam_scores": {"computer": None}},
            {"placement_exam_scores": {"computer": -1}},
            {"placement_exam_scores": {"computer": 101}},
        ]

        for context in contexts:
            with self.subTest(context=context):
                check = self.check_one(
                    following_id,
                    context=context,
                    courses=courses,
                    prerequisites=prerequisites,
                )
                self.assertEqual(check["status"], "needs_review")
                self.assertEqual(
                    check["unmet_conditions"][0]["code"],
                    "placement_exam_score",
                )

    def test_explicit_empty_exemption_list_means_not_exempted(self) -> None:
        remedial_id = "0120001"
        following_id = "0125130"
        courses = {
            remedial_id: make_course(remedial_id, category="remedial"),
            following_id: make_course(following_id),
        }
        check = self.check_one(
            following_id,
            context={"exempted_course_ids": []},
            courses=courses,
            prerequisites=[make_prerequisite(following_id, remedial_id)],
        )
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "missing_prerequisite",
        )

    def test_80_score_satisfies_later_prerequisite(self) -> None:
        following_id = "0125130"
        later_id = "1000001"
        courses = {
            following_id: make_course(following_id),
            later_id: make_course(later_id),
        }
        check = self.check_one(
            later_id,
            context={"placement_exam_scores": {"computer": 80}},
            courses=courses,
            prerequisites=[make_prerequisite(later_id, following_id)],
        )
        self.assertEqual(check["status"], "eligible")
        self.assertIn("placement exemption", check["reason"])

    def test_explicit_exemption_satisfies_later_prerequisite(self) -> None:
        following_id = "0125130"
        later_id = "1000001"
        courses = {
            following_id: make_course(following_id),
            later_id: make_course(later_id),
        }
        check = self.check_one(
            later_id,
            context={"exempted_course_ids": [following_id]},
            courses=courses,
            prerequisites=[make_prerequisite(later_id, following_id)],
        )
        self.assertEqual(check["status"], "eligible")

    def test_conflicting_score_and_exemption_list_needs_review(self) -> None:
        following_id = "0125130"
        check = self.check_one(
            following_id,
            context={
                "placement_exam_scores": {"computer": 80},
                "exempted_course_ids": [],
            },
            courses={following_id: make_course(following_id)},
        )
        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "placement_exam_exemption",
        )

    def test_unreviewed_exemption_course_needs_review(self) -> None:
        course_id = "1000001"
        check = self.check_one(
            course_id,
            context={"exempted_course_ids": [course_id]},
        )
        self.assertEqual(check["status"], "needs_review")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "placement_exam_exemption",
        )

    def test_79_score_does_not_satisfy_later_prerequisite(self) -> None:
        following_id = "0125130"
        later_id = "1000001"
        courses = {
            following_id: make_course(following_id),
            later_id: make_course(later_id),
        }
        check = self.check_one(
            later_id,
            context={"placement_exam_scores": {"computer": 79}},
            courses=courses,
            prerequisites=[make_prerequisite(later_id, following_id)],
        )
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(check["missing_prerequisites"], [following_id])

    def test_exemption_does_not_increase_passed_hour_gate(self) -> None:
        course_id = "0142490"
        context: AcademicContext = {
            "completed_passed_credit_hours": 89,
            "department_approvals": {course_id: "yes"},
            "placement_exam_scores": {"computer": 80},
        }
        check = self.check_one(course_id, context=context)
        self.assertEqual(check["status"], "ineligible")
        self.assertEqual(
            check["unmet_conditions"][0]["code"],
            "completed_passed_credit_hours",
        )

    def test_major_elective_third_allowed_and_fourth_rejected(self) -> None:
        elective_ids = ["1000001", "1000002", "1000003", "1000004"]
        courses = {
            course_id: make_course(course_id, category="major_elective")
            for course_id in elective_ids
        }
        third = self.check_one(
            elective_ids[2],
            courses=courses,
            completed=elective_ids[:2],
        )
        self.assertEqual(third["status"], "eligible")

        checks = check_eligibility(
            elective_ids[:2],
            elective_ids[2:],
            courses,
            [],
            academic_rules=self.rules,
        )
        self.assertEqual(
            [check["status"] for check in checks],
            ["ineligible", "ineligible"],
        )
        self.assertTrue(
            all(
                check["unmet_conditions"][0]["code"]
                == "major_elective_limit"
                for check in checks
            )
        )

    def test_duplicate_major_elective_request_counts_once(self) -> None:
        elective_id = "1000003"
        courses = {
            "1000001": make_course("1000001", category="major_elective"),
            "1000002": make_course("1000002", category="major_elective"),
            elective_id: make_course(elective_id, category="major_elective"),
        }
        checks = check_eligibility(
            ["1000001", "1000002"],
            [elective_id, elective_id],
            courses,
            [],
            academic_rules=self.rules,
        )
        self.assertEqual([check["status"] for check in checks], ["eligible", "eligible"])

    def test_alternatives_respect_existing_major_elective_plan(self) -> None:
        courses = {
            "1000001": make_course("1000001", category="major_elective"),
            "1000002": make_course("1000002", category="major_elective"),
            "1000003": make_course("1000003", category="major_elective"),
            "1000004": make_course("1000004", category="major_elective"),
            "1000005": make_course("1000005"),
        }
        alternatives = find_alternatives(
            ["1000001", "1000002"],
            ["1000003"],
            courses,
            [],
            academic_rules=self.rules,
        )
        self.assertEqual(
            [alternative["course_id"] for alternative in alternatives],
            ["1000005"],
        )


if __name__ == "__main__":
    unittest.main()
