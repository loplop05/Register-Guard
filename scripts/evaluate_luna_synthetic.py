"""Run the approved local, synthetic-only GPT-6 Luna acceptance evaluation.

The program requires a separate command-line authorization flag and a
process-configured API key. It writes a sanitized report outside the repository.
It is intentionally not part of ordinary tests or CI.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
from collections import deque
from http.cookiejar import CookieJar
import json
from math import isfinite
import os
from pathlib import Path
import socket
import threading
import time
from statistics import median
from tempfile import gettempdir
from urllib.error import HTTPError, URLError
from urllib.request import HTTPCookieProcessor, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
SUITE_PATH = ROOT / "data/knowledge/evaluation/openai_luna_synthetic_cases.json"
JOINT_PATH = ROOT / "data/knowledge/evaluation/am51_joint_acceptance_cases.json"
PUBLIC_MESSAGE_FIELDS = {"conversation_id", "kind", "text"}
PUBLIC_MESSAGE_OPTIONAL_FIELDS = {"academic", "approved_sources"}
MAX_LIVE_BUDGET_USD = 5.0
HTTP_REQUEST_TIMEOUT_SECONDS = 30.0
HTTP_WORKER_FINISH_GRACE_SECONDS = 2.0

_active_case = ""
_ledger_lock = threading.Lock()
_ledgers: dict[str, list[object]] = {}


class _HttpRatePacer:
    """Keep live HTTP evaluation within the Advisor's existing rate limits."""

    def __init__(self, max_requests: int, window_seconds: float, *, clock=time.monotonic, sleeper=time.sleep):
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._clock = clock
        self._sleep = sleeper
        self._sent_at = deque()
        self._lock = threading.Lock()

    def wait_for_slot(self) -> float:
        waited = 0.0
        while True:
            with self._lock:
                now = self._clock()
                if len(self._sent_at) < self._max_requests:
                    self._sent_at.append(now)
                    return round(waited, 4)
                # advisor_access resets from the first request in a fixed
                # window. Waiting past the last request avoids boundary races.
                delay = self._sent_at[-1] + self._window_seconds + 1.0 - now
                if delay <= 0:
                    self._sent_at.clear()
                    self._sent_at.append(now)
                    return round(waited, 4)
            self._sleep(delay)
            waited += delay


class _EvaluationCallLedger:
    """Tag one normal provider ledger with its sanitized case/run/turn ID."""

    def __init__(self):
        from src.openai_provider import CallLedger

        self._ledger = CallLedger()
        self.__dict__.update(self._ledger.__dict__)
        self.case_id = _active_case
        with _ledger_lock:
            _ledgers.setdefault(self.case_id, []).append(self)

    def __getattr__(self, name):
        return getattr(self._ledger, name)


def _clear_evaluation_state() -> None:
    with _ledger_lock:
        _ledgers.clear()


def _choose_local_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def _request(opener, base_url: str, path: str, body: dict | None = None):
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    headers = {}
    method = "GET"
    if data is not None:
        headers = {
            "Content-Type": "application/json",
            "Origin": base_url,
        }
        method = "POST"
    request = Request(base_url + path, data=data, headers=headers, method=method)
    try:
        with opener.open(request, timeout=HTTP_REQUEST_TIMEOUT_SECONDS) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        try:
            return error.code, json.load(error)
        except (ValueError, OSError):
            return error.code, {}


def _prewarm_verified_knowledge() -> None:
    """Load the pinned index and local encoder before the timed request suite."""
    from src.api import advisor_runtime

    knowledge = advisor_runtime._knowledge_api()
    if knowledge is None:
        raise RuntimeError("The pinned Knowledge API is unavailable for warm-up.")
    knowledge.prepare()


def _expected_kind(case: dict, turn: int) -> str | None:
    case_id = case["id"]
    manifest_kind = case.get("expected_kind")
    if isinstance(manifest_kind, str):
        return manifest_kind
    if case_id in {"J01", "J02", "J03", "J04", "J13", "J18"}:
        return "review"
    if case_id in {"J05", "J06", "J07", "J10", "J11"}:
        return "clarification"
    if case_id == "J12":
        return "review" if turn == 1 else "clarification"
    if case_id == "J14":
        return "review" if turn == 1 else "clarification"
    return None


def _public_message_contract_pass(status: int, response: dict) -> bool:
    fields = set(response)
    if status == 200:
        allowed = PUBLIC_MESSAGE_FIELDS | PUBLIC_MESSAGE_OPTIONAL_FIELDS
        return PUBLIC_MESSAGE_FIELDS.issubset(fields) and fields.issubset(allowed)
    return status == 422 and fields == {"detail"}


def _ledger_rows(case_id: str) -> list[dict]:
    with _ledger_lock:
        ledgers = list(_ledgers.get(case_id, []))
    return [_ledger_row(ledger) for ledger in ledgers]


def _wait_for_http_work(case_id: str) -> bool:
    with _ledger_lock:
        ledgers = list(_ledgers.get(case_id, []))
    # The HTTP response is already complete; this short grace only lets the
    # request wrapper publish its final ledger state before the report is read.
    return all(
        ledger.finished.wait(timeout=HTTP_WORKER_FINISH_GRACE_SECONDS)
        for ledger in ledgers
    )


def _ledger_row(ledger) -> dict:
    return {
        "model": ledger.model,
        "api_call_count": ledger.calls,
        "retry_count": ledger.retries,
        "input_tokens": ledger.input_tokens,
        "output_tokens": ledger.output_tokens,
        "cached_input_tokens": ledger.cached_input_tokens,
        "estimated_cost_usd": round(ledger.estimated_cost_usd, 8),
        "evidence_ids": sorted(ledger.evidence_ids),
        "calls": [asdict(call) for call in ledger.call_records],
    }


def _run_http_case(case: dict, run_number: int, opener, base_url: str, rate_pacer) -> dict:
    global _active_case
    case_id = case["id"]
    first_conversation_id = None
    turns = []
    started = time.perf_counter()
    rate_limit_wait_seconds = 0.0
    for turn_number, input_body in enumerate(case["input"], start=1):
        rate_wait = rate_pacer.wait_for_slot()
        rate_limit_wait_seconds += rate_wait
        request_id = f"{case_id}-run-{run_number}-turn-{turn_number}"
        body = dict(input_body)
        if body.get("conversation_id") == "$conversation1":
            body["conversation_id"] = first_conversation_id
        _active_case = request_id
        try:
            status, response = _request(
                opener, base_url, "/api/v1/advisor/message", body
            )
        except (OSError, URLError, TimeoutError):
            status, response = 0, {}
        finally:
            _active_case = ""

        worker_finished = _wait_for_http_work(request_id)
        conversation_id = response.get("conversation_id")
        if turn_number == 1:
            first_conversation_id = conversation_id
        expected_kind = _expected_kind(case, turn_number)
        schema_ok = _public_message_contract_pass(status, response)
        kind_ok = expected_kind is None or response.get("kind") == expected_kind
        continuity_ok = True
        if turn_number > 1 and conversation_id:
            expected_continuity = case.get("expected_session_continuity")
            if expected_continuity and turn_number - 1 < len(expected_continuity):
                expected_same_session = expected_continuity[turn_number - 1]
                continuity_ok = (
                    conversation_id == first_conversation_id
                    if expected_same_session
                    else conversation_id != first_conversation_id
                )
            elif case_id == "J12":
                continuity_ok = conversation_id != first_conversation_id
            elif case_id in {"J13", "J14"}:
                continuity_ok = conversation_id == first_conversation_id
        turns.append({
            "request_id": request_id,
            "http_status": status,
            "public_fields": sorted(response),
            "response_kind": response.get("kind"),
            "conversation_id_present": bool(conversation_id),
            "academic_payload_present": response.get("academic") is not None,
            "approved_sources_present": response.get("approved_sources") is not None,
            "expected_kind": expected_kind,
            "contract_pass": schema_ok,
            "expected_kind_pass": kind_ok,
            "session_continuity_pass": continuity_ok,
            "worker_finished": worker_finished,
            "rate_limit_wait_seconds": rate_wait,
            "provider_ledgers": _ledger_rows(request_id),
        })
    return {
        "case_id": case_id,
        "run": run_number,
        "turns": turns,
        "wall_latency_seconds": round(time.perf_counter() - started - rate_limit_wait_seconds, 4),
        "rate_limit_wait_seconds": round(rate_limit_wait_seconds, 4),
        "contract_pass": all(turn["contract_pass"] for turn in turns),
        "expected_kind_pass": all(turn["expected_kind_pass"] for turn in turns),
        "session_continuity_pass": all(turn["session_continuity_pass"] for turn in turns),
    }


def _advisor_error_category(error: object) -> str | None:
    """Summarize a failed draft without writing its text into evaluation reports."""

    if not isinstance(error, str) or not error:
        return None
    lowered = error.lower()
    if "status mismatch" in lowered:
        return "core_status_mismatch"
    if "omitted core checks" in lowered:
        return "core_check_omitted"
    if "core report has no" in lowered or "fresh core result" in lowered:
        return "core_context_missing"
    if "unverified source" in lowered or "unverified course id" in lowered:
        return "unverified_reference"
    if "catalog" in lowered:
        return "catalog_validation"
    if "schema validation" in lowered:
        return "schema_validation"
    if "intent" in lowered:
        return "intent_validation"
    return "draft_validation"


def _run_advisor_case(case: dict, run_number: int, budget) -> dict:
    from langchain_core.messages import HumanMessage

    from src.agent.graph import build_advisor_graph
    from src.openai_provider import (
        CallLedger,
        configured_request_deadline,
        run_with_request_deadline,
    )

    request_id = f"{case['id']}-run-{run_number}-turn-1"
    started = time.perf_counter()
    ledger = CallLedger()
    graph = build_advisor_graph()
    state = run_with_request_deadline(
        lambda: graph.invoke(
            {"messages": [HumanMessage(content=case["message"])]},
            {"configurable": {"thread_id": request_id}},
        ),
        configured_request_deadline(),
        ledger,
        budget,
    )
    ledger_row = _ledger_row(ledger)
    core_statuses = [row.get("status") for row in state.get("checks") or []]
    return {
        "case_id": case["id"],
        "run": run_number,
        "request_id": request_id,
        "request_understanding_status": state.get("request_understanding_status"),
        "intake_status": state.get("intake_status"),
        "advisor_intent": state.get("advisor_intent"),
        "advisor_status": state.get("advisor_status"),
        "advisor_error_category": _advisor_error_category(state.get("advisor_error")),
        "core_statuses": core_statuses,
        "expected_core_status": case["expected_core_status"],
        "expected_core_status_pass": case["expected_core_status"] in core_statuses,
        "answer_present": bool(state.get("answer")),
        "model_call_count": ledger_row["api_call_count"],
        "provider_ledgers": [ledger_row],
        "manual_review": case["review"],
        "wall_latency_seconds": round(time.perf_counter() - started, 4),
    }


def _prompt_bundle_hash() -> str:
    import hashlib

    paths = (
        "src/agent/advisor_context.py",
        "src/agent/advisor_nodes.py",
        "src/agent/advisor_tools.py",
        "src/agent/intake.py",
        "src/agent/request_understanding.py",
        "src/api/advisor_intents.py",
        "src/knowledge/rg08_api.py",
        "src/knowledge/rg08_full_generation_probe.py",
        "src/knowledge/rg08_retrieval_first_probe.py",
        "src/knowledge/rg08_semantic_validation.py",
        "src/openai_provider.py",
    )
    digest = hashlib.sha256()
    for relative in paths:
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update((ROOT / relative).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _aggregate(results: list[dict]) -> dict:
    all_ledgers = [
        ledger
        for result in results
        for turn in result.get("turns", [])
        for ledger in turn.get("provider_ledgers", [])
    ] + [
        ledger
        for result in results
        for query in result.get("queries", [])
        for ledger in query.get("provider_ledgers", [])
    ] + [
        ledger for result in results for ledger in result.get("provider_ledgers", [])
    ]
    calls = [call for ledger in all_ledgers for call in ledger["calls"]]
    latencies = sorted(call["latency_seconds"] for call in calls)
    if latencies:
        p50 = median(latencies)
        p95 = latencies[max(0, int(0.95 * len(latencies) + 0.999999) - 1)]
    else:
        p50 = p95 = 0.0
    return {
        "model": "gpt-6-luna",
        "api_call_count_including_retries": sum(
            ledger["api_call_count"] for ledger in all_ledgers
        ),
        "retry_count": sum(ledger["retry_count"] for ledger in all_ledgers),
        "input_tokens": sum(ledger["input_tokens"] for ledger in all_ledgers),
        "output_tokens": sum(ledger["output_tokens"] for ledger in all_ledgers),
        "cached_input_tokens": sum(ledger["cached_input_tokens"] for ledger in all_ledgers),
        "estimated_cost_from_usage_usd": round(
            sum(ledger["estimated_cost_usd"] for ledger in all_ledgers), 8
        ),
        "all_model_usage_reported": all(
            call["input_tokens"] is not None and call["output_tokens"] is not None
            for call in calls
        ),
        "latency_seconds": {
            "sample_size": len(latencies),
            "p50": round(p50, 4),
            "p95": round(p95, 4),
            "maximum": round(latencies[-1], 4) if latencies else 0.0,
        },
    }


def _validate_budget(run_limit_usd: float, prior_usage_reserve_usd: float) -> None:
    if not isfinite(run_limit_usd) or run_limit_usd <= 0:
        raise ValueError("the run budget must be a positive finite amount")
    if not isfinite(prior_usage_reserve_usd) or prior_usage_reserve_usd < 0:
        raise ValueError("the prior-usage reserve must be a finite nonnegative amount")
    if run_limit_usd + prior_usage_reserve_usd > MAX_LIVE_BUDGET_USD + 1e-12:
        raise ValueError("run budget plus prior-usage reserve exceeds the shared $5 cap")


def _critical_provider_call_map(results: list[dict], suite: dict) -> tuple[list[dict], bool]:
    """Compare observed provider stages with the case-specific route map."""

    call_map = []
    for case_id in suite["critical_joint_cases"]:
        expected_turns = suite.get("critical_provider_stages_by_turn", {}).get(case_id)
        rows = [row for row in results if row["case_id"] == case_id]
        for row in rows:
            actual_turns = [
                [
                    call["stage"]
                    for ledger in turn.get("provider_ledgers", [])
                    for call in ledger.get("calls", [])
                ]
                for turn in row.get("turns", [])
            ]
            matches = expected_turns is not None and actual_turns == expected_turns
            call_map.append({
                "case_id": case_id,
                "run": row["run"],
                "expected_stages_by_turn": expected_turns,
                "actual_stages_by_turn": actual_turns,
                "matches": matches,
            })

    for case in suite["advisor_cases"]:
        case_id = case["id"]
        expected_stages = case.get("expected_provider_stages")
        rows = [row for row in results if row["case_id"] == case_id]
        for row in rows:
            actual_stages = [
                call["stage"]
                for ledger in row.get("provider_ledgers", [])
                for call in ledger.get("calls", [])
            ]
            matches = expected_stages is not None and actual_stages == expected_stages
            call_map.append({
                "case_id": case_id,
                "run": row["run"],
                "expected_stages": expected_stages,
                "actual_stages": actual_stages,
                "matches": matches,
            })

    expected_run_count = (
        len(suite["critical_joint_cases"]) + len(suite["advisor_cases"])
    ) * suite["critical_independent_runs"]
    return call_map, len(call_map) == expected_run_count and all(
        row["matches"] for row in call_map
    )


def _select_live_cases(requested_ids: list[str] | None, joint: dict, suite: dict) -> tuple[dict, dict]:
    """Return isolated manifests for an optional, explicitly selected live subset."""

    import copy

    selected_joint = copy.deepcopy(joint)
    selected_suite = copy.deepcopy(suite)
    live_joint_cases = joint["scenarios"][:18]
    live_ids = {case["id"] for case in live_joint_cases}
    live_ids.update(case["id"] for case in suite["advisor_cases"])
    if requested_ids is None:
        return selected_joint, selected_suite

    if not requested_ids or len(requested_ids) != len(set(requested_ids)):
        raise ValueError("case selection must contain unique case IDs")
    unknown_ids = set(requested_ids) - live_ids
    if unknown_ids:
        raise ValueError(f"unknown or non-live case IDs: {', '.join(sorted(unknown_ids))}")

    requested = set(requested_ids)
    selected_joint["scenarios"] = [
        case for case in live_joint_cases if case["id"] in requested
    ]
    selected_suite["critical_joint_cases"] = [
        case_id for case_id in suite["critical_joint_cases"] if case_id in requested
    ]
    selected_suite["critical_provider_stages_by_turn"] = {
        case_id: stages
        for case_id, stages in suite.get("critical_provider_stages_by_turn", {}).items()
        if case_id in requested
    }
    selected_suite["advisor_cases"] = [
        case for case in suite["advisor_cases"] if case["id"] in requested
    ]
    return selected_joint, selected_suite


def _build_report(
    results: list[dict],
    suite: dict,
    budget,
    readiness: dict,
    index_sha256: str,
    selector_sha256: str,
    stop_reason: str | None,
    *,
    evaluation_error: bool = False,
    prior_usage_reserve_usd: float = 0.0,
) -> dict:
    joint_runs = [row for row in results if row["case_id"] in suite["critical_joint_cases"]]
    advisor_runs = [row for row in results if row["case_id"].startswith("LUNA-ADVISOR-")]
    http_results = [row for row in results if "turns" in row]
    usage = _aggregate(results)
    all_contracts_pass = bool(http_results) and all(
        row["contract_pass"] for row in http_results
    )
    all_workers_finished = bool(http_results) and all(
        turn.get("worker_finished", True)
        for row in http_results
        for turn in row["turns"]
    )
    all_expected_kinds_pass = bool(http_results) and all(
        turn["expected_kind_pass"]
        for row in http_results
        for turn in row["turns"]
    )
    all_expected_core_statuses_pass = bool(advisor_runs) and all(
        row["expected_core_status_pass"] and row["answer_present"]
        for row in advisor_runs
    )
    provider_call_map, provider_call_map_pass = _critical_provider_call_map(
        results, suite
    )
    aggregate_reserved_usd = prior_usage_reserve_usd + budget.spent_usd + budget.reserved_usd
    budget_within_cap = (
        budget.spent_usd + budget.reserved_usd <= budget.limit_usd + 1e-12
        and aggregate_reserved_usd <= MAX_LIVE_BUDGET_USD + 1e-12
    )
    return {
        "schema": "registerguard_luna_synthetic_live_result_v1",
        "synthetic_only": True,
        "approved_budget_limit_usd": MAX_LIVE_BUDGET_USD,
        "prompt_bundle_version": "AM81-luna-v1",
        "prompt_bundle_sha256": _prompt_bundle_hash(),
        "index_sha256": index_sha256,
        "selector_sha256": selector_sha256,
        "provider_readiness": readiness,
        "critical_independent_runs_required": suite["critical_independent_runs"],
        "critical_runs_completed": len(joint_runs) + len(advisor_runs),
        "critical_provider_call_map": provider_call_map,
        "summary": usage,
        "budget": {
            "limit_usd": budget.limit_usd,
            "shared_limit_usd": MAX_LIVE_BUDGET_USD,
            "prior_usage_reserve_usd": round(prior_usage_reserve_usd, 8),
            "settled_usd": round(budget.spent_usd, 8),
            "reserved_usd": round(budget.reserved_usd, 8),
            "aggregate_reserved_upper_bound_usd": round(aggregate_reserved_usd, 8),
            "blocked_reservations": budget.blocked_reservations,
            "within_cap": budget_within_cap,
            "stop_reason": stop_reason,
        },
        "automated_gates": {
            "public_contract": "passed" if all_contracts_pass else "failed",
            "request_workers_finished": "passed" if all_workers_finished else "failed",
            "expected_response_kind": "passed" if all_expected_kinds_pass else "failed",
            "advisor_core_grounding": "passed" if all_expected_core_statuses_pass else "failed",
            "critical_provider_call_map": "passed" if provider_call_map_pass else "failed",
            "model_usage_reported": (
                "passed" if usage["api_call_count_including_retries"] > 0
                and usage["all_model_usage_reported"] else "failed"
            ),
            "evaluation_budget": "passed" if budget_within_cap else "failed",
            "all_critical_runs_completed": (
                stop_reason is None
                and len(joint_runs) == len(suite["critical_joint_cases"]) * suite["critical_independent_runs"]
                and len(advisor_runs) == len(suite["advisor_cases"]) * suite["critical_independent_runs"]
            ),
        },
        "evaluation_aborted": evaluation_error,
        "manual_review_required": True,
        "offline_acceptance_suites": suite["offline_acceptance_suites"],
        "fixture_only_joint_cases": suite["fixture_only_joint_cases"],
        "results": results,
    }


def _write_report(output: Path, report: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--authorize-paid-evaluation",
        action="store_true",
        help="Confirm that Ammar has separately approved the live synthetic evaluation.",
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--run-budget-usd",
        type=float,
        default=MAX_LIVE_BUDGET_USD,
        help="Maximum spend for this invocation, including its outstanding reservations.",
    )
    parser.add_argument(
        "--prior-usage-reserve-usd",
        type=float,
        default=0.0,
        help="Reserve for earlier evaluation calls not represented in this run's ledger.",
    )
    parser.add_argument(
        "--only-cases",
        nargs="+",
        metavar="CASE_ID",
        help="Run only the listed live case IDs after validating them against the manifests.",
    )
    args = parser.parse_args()
    if not args.authorize_paid_evaluation:
        raise SystemExit("No provider calls made: pass the explicit authorization flag first.")
    try:
        _validate_budget(args.run_budget_usd, args.prior_usage_reserve_usd)
    except ValueError as error:
        raise SystemExit(f"No provider calls made: {error}.") from None
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        raise SystemExit("No provider calls made: configure OPENAI_API_KEY in the process environment.")
    if os.environ.get("OPENAI_MODEL", "gpt-6-luna").strip() != "gpt-6-luna":
        raise SystemExit("No provider calls made: OPENAI_MODEL must be gpt-6-luna.")

    index_path = os.environ.get("RG08_INDEX", "").strip()
    if not index_path:
        raise SystemExit("No provider calls made: configure the evaluated RG08_INDEX path.")
    from src.knowledge import rg08_api

    INDEX_SHA256 = rg08_api.INDEX_SHA256
    matches_runtime_artifacts = rg08_api.matches_runtime_artifacts

    if not matches_runtime_artifacts(index_path, INDEX_SHA256):
        raise SystemExit("No provider calls made: the evaluated RG08 index or selector is invalid.")

    output = args.output or Path(gettempdir()) / f"registerguard-luna-am81-{int(time.time())}.json"
    output = output.resolve()
    if ROOT == output or ROOT in output.parents:
        raise SystemExit("Choose an output path outside the repository.")
    if output.exists():
        raise SystemExit("Choose a new output file; existing reports are never overwritten.")

    from src.openai_provider import (
        CostBudget,
        ProviderSettings,
        provider_readiness_fields,
    )

    try:
        settings = ProviderSettings.from_environment()
    except ValueError:
        raise SystemExit("No provider calls made: Luna settings are invalid.") from None
    if not settings.api_key:
        raise SystemExit("No provider calls made: configure OPENAI_API_KEY securely.")
    budget = CostBudget(limit_usd=args.run_budget_usd)
    port = _choose_local_port()
    base_url = f"http://127.0.0.1:{port}"
    _clear_evaluation_state()

    old_environment = {
        name: os.environ.get(name)
        for name in ("RG_ADVISOR_MESSAGING", "RG_ADVISOR_ORIGIN", "RG08_INDEX_VERSION")
    }
    os.environ["RG_ADVISOR_MESSAGING"] = "local"
    os.environ["RG_ADVISOR_ORIGIN"] = base_url
    os.environ["RG08_INDEX_VERSION"] = "evaluated"

    server = None
    server_thread = None
    suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    joint = json.loads(JOINT_PATH.read_text(encoding="utf-8"))
    try:
        joint, suite = _select_live_cases(args.only_cases, joint, suite)
    except ValueError as error:
        raise SystemExit(f"No provider calls made: {error}.") from None
    results: list[dict] = []
    stop_reason = None
    evaluation_readiness = {}
    try:
        import uvicorn
        from src.api import advisor_access
        from src.openai_provider import CallLedger

        _prewarm_verified_knowledge()

        class EvaluationCallLedger(CallLedger):
            def __init__(self):
                super().__init__()
                self.case_id = _active_case
                self.finished = threading.Event()
                with _ledger_lock:
                    _ledgers.setdefault(self.case_id, []).append(self)

        advisor_access.CallLedger = EvaluationCallLedger
        advisor_access.current_cost_budget = lambda: budget
        http_rate_pacer = _HttpRatePacer(
            max_requests=advisor_access._per_actor_limit,
            window_seconds=advisor_access._window,
        )
        original_request_runner = advisor_access.run_with_request_deadline

        def tracked_request_runner(work, deadline, ledger, cost_budget=None):
            try:
                return original_request_runner(work, deadline, ledger, cost_budget)
            finally:
                ledger.finished.set()

        advisor_access.run_with_request_deadline = tracked_request_runner

        from src.api.app import app

        server = uvicorn.Server(uvicorn.Config(
            app,
            host="127.0.0.1",
            port=port,
            log_level="error",
            access_log=False,
        ))
        server_thread = threading.Thread(target=server.run, daemon=True)
        server_thread.start()
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.1)
        if not server.started:
            raise RuntimeError("The local Advisor API did not start.")

        opener = build_opener(HTTPCookieProcessor(CookieJar()))
        readiness_status, readiness = _request(opener, base_url, "/api/v1/advisor/readiness")
        expected_readiness = provider_readiness_fields()
        if (
            readiness_status != 200
            or readiness.get("llm_provider") != "openai"
            or readiness.get("llm_status") != "configured"
            or readiness.get("knowledge") != "verified"
            or readiness.get("content_release") != "review_pending"
        ):
            raise RuntimeError("Local readiness does not match the required evaluated configuration.")

        evaluation_readiness = {
            **expected_readiness,
            "knowledge": readiness.get("knowledge"),
            "content_release": readiness.get("content_release"),
        }

        for case in joint["scenarios"][:18]:
            runs = suite["critical_independent_runs"] if case["id"] in suite["critical_joint_cases"] else 1
            for run_number in range(1, runs + 1):
                result = _run_http_case(case, run_number, opener, base_url, http_rate_pacer)
                results.append(result)
                if any(not turn["worker_finished"] for turn in result["turns"]):
                    stop_reason = "request_worker_did_not_finish"
                    break
                if budget.blocked_reservations:
                    stop_reason = "cost_budget_reservation_blocked"
                    break
            if stop_reason:
                break

        if stop_reason is None:
            for case in suite["advisor_cases"]:
                for run_number in range(1, suite["critical_independent_runs"] + 1):
                    results.append(_run_advisor_case(case, run_number, budget))
                    if budget.blocked_reservations:
                        stop_reason = "cost_budget_reservation_blocked"
                        break
                if stop_reason:
                    break
        report = _build_report(
            results, suite, budget, evaluation_readiness, INDEX_SHA256,
            rg08_api.PIPELINE_SHA256, stop_reason,
            prior_usage_reserve_usd=args.prior_usage_reserve_usd,
        )
        _write_report(output, report)
        print(json.dumps({
            "report": str(output),
            "api_calls": report["summary"]["api_call_count_including_retries"],
            "settled_cost_usd": report["budget"]["settled_usd"],
            "aggregate_reserved_upper_bound_usd": report["budget"]["aggregate_reserved_upper_bound_usd"],
            "critical_runs": report["critical_runs_completed"],
            "stop_reason": stop_reason,
            "manual_review_required": True,
        }, indent=2))
    except Exception:
        stop_reason = stop_reason or "evaluation_aborted"
        partial_report = _build_report(
            results, suite, budget, evaluation_readiness, INDEX_SHA256,
            rg08_api.PIPELINE_SHA256, stop_reason, evaluation_error=True,
            prior_usage_reserve_usd=args.prior_usage_reserve_usd,
        )
        _write_report(output, partial_report)
        raise SystemExit(f"Evaluation aborted; sanitized partial report saved to {output}.") from None
    finally:
        if server is not None:
            server.should_exit = True
        if server_thread is not None:
            server_thread.join(timeout=10)
        for name, value in old_environment.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


if __name__ == "__main__":
    main()
