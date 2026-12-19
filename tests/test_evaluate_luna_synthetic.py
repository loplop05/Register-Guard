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


def test_prior_usage_reserve_is_included_in_shared_budget_guard() -> None:
    evaluation._validate_budget(4.83, 0.17)
    report = evaluation._build_report(
        [], _empty_suite(), CostBudget(limit_usd=4.83), {}, "index", "selector", None,
        prior_usage_reserve_usd=0.17,
    )

    assert report["budget"]["shared_limit_usd"] == 5.0
    assert report["budget"]["aggregate_reserved_upper_bound_usd"] == 0.17
    assert report["budget"]["within_cap"] is True


def test_run_budget_and_prior_reserve_cannot_exceed_shared_cap() -> None:
    try:
        evaluation._validate_budget(4.84, 0.17)
    except ValueError as error:
        assert "shared $5 cap" in str(error)
    else:
        raise AssertionError("Over-cap evaluation budget was accepted")


def test_live_evaluation_prewarms_pinned_knowledge(monkeypatch) -> None:
    from src.api import advisor_runtime

    class Knowledge:
        warmed = False

        def prepare(self):
            self.warmed = True

    knowledge = Knowledge()
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: knowledge)

    evaluation._prewarm_verified_knowledge()

    assert knowledge.warmed is True


def test_live_evaluation_fails_before_provider_work_if_knowledge_is_unavailable(monkeypatch) -> None:
    from src.api import advisor_runtime

    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: None)

    try:
        evaluation._prewarm_verified_knowledge()
    except RuntimeError as error:
        assert "Knowledge API is unavailable" in str(error)
    else:
        raise AssertionError("Live evaluation proceeded without the pinned Knowledge API")


def test_http_evaluation_paces_to_the_advisor_per_actor_limit() -> None:
    class Clock:
        now = 0.0

        def monotonic(self):
            return self.now

        def sleep(self, seconds):
            self.now += seconds

    clock = Clock()
    pacer = evaluation._HttpRatePacer(
        max_requests=6,
        window_seconds=60,
        clock=clock.monotonic,
        sleeper=clock.sleep,
    )

    waits = [pacer.wait_for_slot() for _ in range(6)]
    seventh_wait = pacer.wait_for_slot()

    assert waits == [0.0] * 6
    assert seventh_wait >= 61.0


def test_partial_evaluation_report_is_written_as_json(tmp_path) -> None:
    report_path = tmp_path / "partial-report.json"
    expected = {"synthetic_only": True, "evaluation_aborted": True}

    evaluation._write_report(report_path, expected)

    assert json.loads(report_path.read_text(encoding="utf-8")) == expected
