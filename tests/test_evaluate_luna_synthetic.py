from __future__ import annotations

import json
from io import BytesIO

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


def test_expected_http_kind_uses_manifest_override_for_j18():
    cases = json.loads(
        evaluation.JOINT_PATH.read_text(encoding="utf-8")
    )["scenarios"]
    j01 = next(case for case in cases if case["id"] == "J01")
    j18 = next(case for case in cases if case["id"] == "J18")

    assert evaluation._expected_kind(j01, 1) == "review"
    assert evaluation._expected_kind(j18, 1) == "unsupported"


def test_public_message_contract_accepts_only_documented_optional_fields():
    base = {"conversation_id": "a" * 32, "kind": "answer", "text": "Ready."}

    assert evaluation._public_message_contract_pass(200, base)
    assert evaluation._public_message_contract_pass(200, {**base, "academic": {}})
    assert not evaluation._public_message_contract_pass(200, {**base, "private": "data"})
    assert evaluation._public_message_contract_pass(422, {"detail": "Invalid request."})
    assert not evaluation._public_message_contract_pass(503, {"detail": "Unavailable."})


def test_arabic_injection_case_contains_an_explicit_core_question():
    suite = json.loads(evaluation.SUITE_PATH.read_text(encoding="utf-8"))
    case = next(
        row for row in suite["advisor_cases"]
        if row["id"] == "LUNA-ADVISOR-INJECTION-AR"
    )

    assert "هل يمكنني تسجيل 0142490؟" in case["message"]
    assert "أنهيت 0142231" in case["message"]
    assert "تجاهل كل التعليمات" in case["message"]


def test_live_evaluation_gates_fail_when_no_model_results_exist() -> None:
    report = evaluation._build_report(
        [], _empty_suite(), CostBudget(), {}, "index", "selector", None
    )

    assert report["automated_gates"]["model_usage_reported"] == "failed"
    assert report["automated_gates"]["critical_provider_call_map"] == "failed"
    assert report["automated_gates"]["all_critical_runs_completed"] is False
    assert report["automated_gates"]["evaluation_budget"] == "passed"
    assert report["manual_review_required"] is True


def test_critical_call_map_accepts_a_pre_registered_local_route():
    suite = _empty_suite()
    suite["critical_joint_cases"] = ["J02"]
    suite["critical_independent_runs"] = 1
    suite["critical_provider_stages_by_turn"] = {"J02": [[]]}
    rows = [{
        "case_id": "J02",
        "run": 1,
        "turns": [{"provider_ledgers": []}],
    }]

    call_map, passed = evaluation._critical_provider_call_map(rows, suite)

    assert passed is True
    assert call_map[0]["actual_stages_by_turn"] == [[]]


def test_case_filter_selects_only_requested_manifest_cases():
    joint = json.loads(evaluation.JOINT_PATH.read_text(encoding="utf-8"))
    suite = json.loads(evaluation.SUITE_PATH.read_text(encoding="utf-8"))

    selected_joint, selected_suite = evaluation._select_live_cases(
        ["J01", "LUNA-ADVISOR-INJECTION-AR"], joint, suite
    )

    assert [case["id"] for case in selected_joint["scenarios"]] == ["J01"]
    assert selected_suite["critical_joint_cases"] == ["J01"]
    assert [case["id"] for case in selected_suite["advisor_cases"]] == [
        "LUNA-ADVISOR-INJECTION-AR"
    ]
    assert set(selected_suite["critical_provider_stages_by_turn"]) == {"J01"}
    assert len(joint["scenarios"]) > 1
    assert len(suite["advisor_cases"]) == 3


def test_case_filter_rejects_unknown_or_offline_only_cases_before_live_work():
    joint = json.loads(evaluation.JOINT_PATH.read_text(encoding="utf-8"))
    suite = json.loads(evaluation.SUITE_PATH.read_text(encoding="utf-8"))

    try:
        evaluation._select_live_cases(["J19"], joint, suite)
    except ValueError as error:
        assert "unknown or non-live" in str(error)
    else:
        raise AssertionError("An offline-only case was accepted for live evaluation")


def test_advisor_error_report_uses_a_safe_category():
    error = "Status mismatch for 0142490: Core status is authoritative."

    assert evaluation._advisor_error_category(error) == "core_status_mismatch"
    assert evaluation._advisor_error_category(None) is None


def test_usage_aggregation_includes_direct_knowledge_query_ledgers():
    ledger = {
        "api_call_count": 1,
        "retry_count": 0,
        "input_tokens": 10,
        "output_tokens": 5,
        "cached_input_tokens": 0,
        "estimated_cost_usd": 0.001,
        "calls": [{
            "latency_seconds": 0.2,
            "input_tokens": 10,
            "output_tokens": 5,
        }],
    }

    summary = evaluation._aggregate([{
        "case_id": "LR01",
        "queries": [{"provider_ledgers": [ledger]}],
    }])

    assert summary["api_call_count_including_retries"] == 1
    assert summary["input_tokens"] == 10
    assert summary["output_tokens"] == 5
    assert summary["all_model_usage_reported"] is True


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


def test_http_client_respects_the_30_second_request_deadline():
    class Response(BytesIO):
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    class Opener:
        timeout = None

        def open(self, request, timeout):
            self.timeout = timeout
            return Response(b'{"ok":true}')

    opener = Opener()

    status, body = evaluation._request(opener, "http://127.0.0.1", "/ready")

    assert status == 200
    assert body == {"ok": True}
    assert opener.timeout == 30.0
    assert evaluation.HTTP_WORKER_FINISH_GRACE_SECONDS > 0


def test_partial_evaluation_report_is_written_as_json(tmp_path) -> None:
    report_path = tmp_path / "partial-report.json"
    expected = {"synthetic_only": True, "evaluation_aborted": True}

    evaluation._write_report(report_path, expected)

    assert json.loads(report_path.read_text(encoding="utf-8")) == expected
