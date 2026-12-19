from __future__ import annotations

import json

from scripts import evaluate_luna_synthetic as evaluation
from src.openai_provider import CostBudget


def _empty_suite() -> dict:
    return {
        "critical_joint_cases": ["J01"],
        "critical_independent_runs": 3,
        "advisor_cases": [],
        "offline_acceptance_suites": [],
        "fixture_only_joint_cases": [],
    }


def test_live_evaluation_gates_fail_when_no_model_results_exist() -> None:
    report = evaluation._build_report(
        [], _empty_suite(), CostBudget(), {}, "index", "selector", None
    )

    assert report["automated_gates"]["model_usage_reported"] == "failed"
    assert report["automated_gates"]["critical_scenarios_made_model_calls"] == "failed"
    assert report["automated_gates"]["all_critical_runs_completed"] is False
    assert report["automated_gates"]["evaluation_budget"] == "passed"
    assert report["manual_review_required"] is True


def test_partial_evaluation_report_is_written_as_json(tmp_path) -> None:
    report_path = tmp_path / "partial-report.json"
    expected = {"synthetic_only": True, "evaluation_aborted": True}

    evaluation._write_report(report_path, expected)

    assert json.loads(report_path.read_text(encoding="utf-8")) == expected
