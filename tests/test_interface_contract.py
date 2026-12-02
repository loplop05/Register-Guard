"""Synthetic request, report, and fallback contract checks."""

from __future__ import annotations

import unittest

from src.agent.workflow import _error_report
from src.agent.core_adapter import run_advisor
from src.contracts import AcademicContext, AuditReport, AuditRequest
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility


class InterfaceContractTests(unittest.TestCase):
    def test_synthetic_request_core_result_and_report_shape(self) -> None:
        context: AcademicContext = {
            "completed_passed_credit_hours": 89,
            "department_approvals": {"0142490": "yes"},
        }
        request: AuditRequest = {
            "completed_course_ids": [],
            "desired_course_ids": ["0142490"],
            "message": "Synthetic request for Field Training.",
            "academic_context": context,
        }
        courses, prerequisites = load_catalog()
        checks = check_eligibility(
            request["completed_course_ids"],
            request["desired_course_ids"],
            courses,
            prerequisites,
            academic_context=request["academic_context"],
        )
        report: AuditReport = {
            "checks": checks,
            "alternatives": [],
            "retrieved_evidence": [],
            "answer": "Synthetic Core result.",
            "warnings": [],
        }

        self.assertEqual(set(report), {
            "checks",
            "alternatives",
            "retrieved_evidence",
            "answer",
            "warnings",
        })
        self.assertEqual(report["checks"][0]["status"], "ineligible")
        self.assertEqual(
            report["checks"][0]["unmet_conditions"][0]["code"],
            "completed_passed_credit_hours",
        )
        self.assertTrue(report["checks"][0]["source_refs"])

    def test_fallback_report_shape_is_fail_closed(self) -> None:
        report = _error_report("synthetic Core failure")

        self.assertEqual(report["checks"], [])
        self.assertEqual(report["alternatives"], [])
        self.assertEqual(report["retrieved_evidence"], [])
        self.assertTrue(report["answer"])
        self.assertEqual(report["warnings"], ["synthetic Core failure"])

    def test_malformed_context_stays_structured_through_core_adapter(self) -> None:
        report = run_advisor({
            "completed_course_ids": [],
            "desired_course_ids": ["0142231"],
            "message": "Synthetic malformed context.",
            "academic_context": "bad",  # type: ignore[typeddict-item]
        })

        self.assertEqual(report["checks"][0]["status"], "needs_review")
        self.assertEqual(
            report["checks"][0]["unmet_conditions"][0]["code"],
            "academic_context",
        )


if __name__ == "__main__":
    unittest.main()
