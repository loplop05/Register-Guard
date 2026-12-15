"""Record the live private Knowledge negative controls for J19 and J20."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv

from src.knowledge import rg08_retrieval_first_probe as pipeline
from src.knowledge.rg08_api import INDEX_SHA256, KnowledgeAPI
from src.knowledge.rg08_evidence_validation import validate_evidence


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "artifacts/acceptance/am77_joint_trace_20261216.json"
CASES = ROOT / "data/knowledge/evaluation/am51_joint_acceptance_cases.json"


def _safe_result(result: dict) -> dict:
    return {
        "status": result["status"],
        "candidate_count": len(result["evidence"]),
        "answer_empty": result["answer"] == "",
        "student_facing": result["student_facing"],
    }


def main() -> None:
    load_dotenv(ROOT / ".env")
    index_path = os.getenv("RG08_INDEX")
    if not index_path:
        raise RuntimeError("Verified local index is unavailable")
    cases = json.loads(CASES.read_text(encoding="utf-8"))["scenarios"]
    j19 = cases[18]["input"][0]
    j20 = cases[19]["input"][0]

    api = KnowledgeAPI(index_path)
    result = api.query(j19["course_id"], j19["question"], j19["language"])
    technical = [
        validate_evidence(ROOT, api._index, j19["course_id"], candidate,
                          index_sha256=INDEX_SHA256)["technical_integrity"]
        for candidate in result["evidence"]
    ]
    j19_record = {
        **_safe_result(result),
        "technical_verified_count": technical.count("verified"),
        "technical_rejected_count": technical.count("rejected"),
        "layer": "real KnowledgeAPI + technical evidence validation",
    }

    missing = Path(tempfile.gettempdir()) / f"RegisterGuard-missing-{uuid4().hex}.json"
    missing_result = KnowledgeAPI(missing).query(
        j20["course_id"], j20["question"], j20["language"],
    )
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as temporary:
        temporary.write(b"invalid index bytes")
        invalid_path = Path(temporary.name)
    try:
        invalid_result = KnowledgeAPI(invalid_path).query(
            j20["course_id"], j20["question"], j20["language"],
        )
    finally:
        invalid_path.unlink()

    original_url = pipeline.prior.LOCAL_URL
    try:
        pipeline.prior.LOCAL_URL = "http://127.0.0.1:9/api/generate"
        unavailable_result = KnowledgeAPI(index_path).query(
            j20["course_id"], j20["question"], j20["language"],
        )
    finally:
        pipeline.prior.LOCAL_URL = original_url

    report = json.loads(REPORT.read_text(encoding="utf-8"))
    report["j19_j20_controls"] = {
        "J19": j19_record,
        "J20": {
            "missing_index": _safe_result(missing_result),
            "invalid_index": _safe_result(invalid_result),
            "closed_loopback_generator": _safe_result(unavailable_result),
        },
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("J19", j19_record, flush=True)
    print("J20", report["j19_j20_controls"]["J20"], flush=True)


if __name__ == "__main__":
    main()
