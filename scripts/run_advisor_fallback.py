"""Check the configured HTTP Advisor reply when Knowledge is unavailable."""

from __future__ import annotations

import json
import threading
import time
import urllib.request
from pathlib import Path

import uvicorn
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "artifacts/acceptance/am77_joint_trace_20261216.json"
CASES = ROOT / "data/knowledge/evaluation/am51_joint_acceptance_cases.json"
URL = "http://127.0.0.1:8002/api/v1/advisor/message"


def main() -> None:
    load_dotenv(ROOT / ".env")
    from src.api import advisor_runtime
    from src.api.app import app

    original_api = advisor_runtime._knowledge_api
    original_store = advisor_runtime.conversations
    advisor_runtime._knowledge_api = lambda: None
    advisor_runtime.conversations = advisor_runtime.ConversationStore()
    server = uvicorn.Server(uvicorn.Config(
        app, host="127.0.0.1", port=8002, log_level="error", access_log=False,
    ))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.1)
        if not server.started:
            raise RuntimeError("Fallback API did not start")
        case = json.loads(CASES.read_text(encoding="utf-8"))["scenarios"][0]
        body = json.dumps(case["input"][0], ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            URL, data=body, headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            status = response.status
            payload = json.load(response)
        result = {
            "http_status": status,
            "public_fields": sorted(payload),
            "response_kind": payload.get("kind"),
            "knowledge_provider": "disabled_in_test_process",
        }
        assert result["http_status"] == 200
        assert result["response_kind"] == "review"
        assert result["public_fields"] == ["conversation_id", "kind", "text"]

        report = json.loads(REPORT.read_text(encoding="utf-8"))
        report["j19_j20_controls"]["J20"]["configured_api_without_knowledge"] = result
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Configured HTTP fallback without Knowledge: PASS")
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        advisor_runtime._knowledge_api = original_api
        advisor_runtime.conversations = original_store


if __name__ == "__main__":
    main()
