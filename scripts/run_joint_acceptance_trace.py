"""Run the configured Advisor HTTP cases with a private, test-only observer.

The output deliberately excludes prompts, replies, conversation IDs and evidence.
Run only with synthetic inputs from the checked-in joint acceptance manifest.
"""

from __future__ import annotations

import json
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import uvicorn
from dotenv import load_dotenv

from src.knowledge import rg08_retrieval_first_probe as pipeline
from src.knowledge.rg08_api import INDEX_SHA256, KnowledgeAPI
from src.knowledge.rg08_evidence_validation import validate_evidence
from src.knowledge.rg08_retriever import Retriever


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data/knowledge/evaluation/am51_joint_acceptance_cases.json"
OUTPUT = ROOT / "artifacts/acceptance/am77_joint_trace_20261216.json"
BASE_URL = "http://127.0.0.1:8001"

_active = threading.local()
_traces: list[dict] = []
_trace_lock = threading.Lock()


def _observe_knowledge() -> None:
    original_query = KnowledgeAPI.query
    original_retrieve = Retriever.retrieve
    original_call = pipeline.call
    original_recover = pipeline.recover_overview

    def retrieve(self, *args, **kwargs):
        counts = getattr(_active, "counts", None)
        if counts is not None:
            counts["retrieval_calls"] += 1
        return original_retrieve(self, *args, **kwargs)

    def call(prompt, schema, timeout=180):
        counts = getattr(_active, "counts", None)
        if counts is not None:
            fields = set(schema.get("required", []))
            field = "selector_model_calls" if fields == {"ids"} else "reviewer_model_calls"
            counts[field] += 1
        return original_call(prompt, schema, timeout=timeout)

    def recover(*args, **kwargs):
        result, trace = original_recover(*args, **kwargs)
        counts = getattr(_active, "counts", None)
        if counts is not None:
            counts["recovery_model_calls"] += trace["model_calls"]
        return result, trace

    def query(self, course_id, question, language="ar"):
        counts = {
            "retrieval_calls": 0,
            "selector_model_calls": 0,
            "reviewer_model_calls": 0,
            "recovery_model_calls": 0,
        }
        _active.counts = counts
        try:
            result = original_query(self, course_id, question, language)
        finally:
            _active.counts = None

        evidence = result.get("evidence") or []
        verified = 0
        locator_verified = 0
        for candidate in evidence:
            try:
                check = validate_evidence(
                    ROOT, self._index, course_id, candidate,
                    index_sha256=INDEX_SHA256,
                )
            except Exception:
                continue
            verified += check["technical_integrity"] == "verified"
            locator_verified += (
                check["active_page_read"] is True
                and check["full_chunk_on_active_page"] is True
            )

        row = {
            "course_id": result.get("course_id"),
            "language": result.get("language"),
            "status": result.get("status"),
            "candidate_count": len(evidence),
            "technical_verified_count": verified,
            "active_locator_verified_count": locator_verified,
            **counts,
        }
        with _trace_lock:
            _traces.append(row)
        return result

    Retriever.retrieve = retrieve
    pipeline.call = call
    pipeline.recover_overview = recover
    KnowledgeAPI.query = query


def _request(path: str, body: dict | None = None) -> tuple[int, dict]:
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        BASE_URL + path,
        data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
        method="POST" if data is not None else "GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=360) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def _model_runtime() -> dict:
    try:
        cli = subprocess.check_output(
            ["rtk", "proxy", "ollama", "--version"], text=True, timeout=10,
        ).strip()
        _, version = _request_ollama("/api/version")
        _, tags = _request_ollama("/api/tags")
        digest = next(
            (model.get("digest") for model in tags.get("models", [])
             if model.get("name") == "qwen3:4b"),
            None,
        )
        return {"cli": cli, "server": version.get("version"), "model_digest": digest}
    except (OSError, subprocess.SubprocessError, urllib.error.URLError):
        return {"cli": None, "server": None, "model_digest": None}


def _request_ollama(path: str) -> tuple[int, dict]:
    with urllib.request.urlopen("http://127.0.0.1:11434" + path, timeout=10) as response:
        return response.status, json.load(response)


def _run_cases() -> dict:
    cases = json.loads(CASES.read_text(encoding="utf-8"))["scenarios"][:18]
    attempts: list[dict] = []
    first_ids: dict[str, str | None] = {}
    for case in cases:
        case_id = case["id"]
        for turn, item in enumerate(case["input"], 1):
            body = dict(item)
            if body.get("conversation_id") == "$conversation1":
                body["conversation_id"] = first_ids[case_id]
            with _trace_lock:
                before = len(_traces)
            try:
                http_status, response = _request("/api/v1/advisor/message", body)
            except Exception:
                http_status, response = 0, {}
            with _trace_lock:
                knowledge = list(_traces[before:])
            conversation_id = response.get("conversation_id")
            if turn == 1:
                first_ids[case_id] = conversation_id
            continuity = None
            if turn > 1 and conversation_id is not None:
                continuity = conversation_id == first_ids[case_id]
            row = {
                "case": case_id,
                "turn": turn,
                "attempt": 1,
                "executed_layer": "configured_loopback_http_with_knowledge_observer",
                "http_status": http_status,
                "public_fields": sorted(response),
                "response_kind": response.get("kind"),
                "same_conversation_as_first": continuity,
                "graph_route": "KnowledgeAPI.query observed" if knowledge else "no KnowledgeAPI.query observed",
                "knowledge": knowledge,
            }
            attempts.append(row)
            print(f"{case_id} turn {turn}: HTTP {http_status}, {row['response_kind']}, "
                  f"Knowledge calls {len(knowledge)}", flush=True)

    calls = [call for attempt in attempts for call in attempt["knowledge"]]
    totals = {
        "manifest_j01_j18_request_slots": 23,
        "observed_total_http_requests": len(attempts),
        "knowledge_api_invocations": len(calls),
        **{
            field: sum(call[field] for call in calls)
            for field in (
                "retrieval_calls", "selector_model_calls", "reviewer_model_calls",
                "recovery_model_calls",
            )
        },
    }
    correlated = [
        attempt for attempt in attempts
        if attempt["case"] in {"J01", "J02", "J03", "J04", "J18"}
    ]
    return {"attempts": attempts, "counters": totals, "j23_correlation": correlated}


def main() -> None:
    load_dotenv(ROOT / ".env")
    _observe_knowledge()
    from src.api.app import app

    server = uvicorn.Server(uvicorn.Config(
        app, host="127.0.0.1", port=8001, log_level="error", access_log=False,
    ))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.1)
        if not server.started:
            raise RuntimeError("Observed API did not start")
        _, readiness = _request("/api/v1/advisor/readiness")
        if (readiness.get("status"), readiness.get("deepseek"), readiness.get("knowledge")) != (
            "configured", "configured", "verified"
        ):
            raise RuntimeError(f"Configured runtime unavailable: {readiness}")
        result = {
            "schema": "registerguard_sanitized_joint_trace_v1",
            "input": "am51_joint_acceptance_cases.json J01-J18",
            "runtime": {"readiness": readiness, **_model_runtime()},
            **_run_cases(),
            "disposition": "pending_owner_review_and_independent_release_gates",
        }
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Sanitized trace written to {OUTPUT}", flush=True)
    finally:
        server.should_exit = True
        thread.join(timeout=10)


if __name__ == "__main__":
    main()
