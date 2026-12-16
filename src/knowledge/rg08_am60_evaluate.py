"""Paired development evaluation of the pinned baseline and AM-60 recovery."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import socket
import time
from pathlib import Path

from . import rg08_retrieval_first_probe as baseline
from .rg08_api import INDEX_SHA256, PIPELINE_SHA256, KnowledgeAPI
from .rg08_evidence_validation import validate_evidence
from .rg08_retriever import Retriever


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe(root, index, case, result):
    checks = [validate_evidence(root, index, case["course_id"], {
        "chunk_id": c["chunk_id"], "quote": c["quote"], "section_id": c["section_id"],
        "active_pdf_page": c["active_pdf_page"], "active_pdf_sha256": c["active_pdf_sha256"],
        "source_class": c["source_class"], "source_file": c["source_file"],
    }, index_sha256=INDEX_SHA256) for c in result["claims"]]
    owned = {c["chunk_id"] for c in index["chunks"] if c["course_id"] == case["course_id"]}
    return {
        "status": {
            "relevance_review_rejected": "no_supported_evidence",
            "candidate_extractive_review_pending": "evidence_review_pending",
        }.get(result["status"], result["status"]),
        "selector_status": result["status"],
        "retrieved_count": len(result["retrieved_ids"]),
        "course_scope_ok": set(result["retrieved_ids"]).issubset(owned)
        and all(c["chunk_id"] in owned for c in result["claims"]),
        "candidate_count": len(checks),
        "verified_count": sum(check["technical_integrity"] == "verified" for check in checks),
        "verified_sections": sorted({check["section_id"] for check in checks
                                     if check["technical_integrity"] == "verified"}),
        "publication_disabled": result["student_facing"] is False and result["answer"] == ""
        and result["semantic_entailment_verified"] is False,
        "stages": [{"name": stage["stage"], "attempt": stage["attempt"],
                    "completed": "output" in stage,
                    "selected": len(stage["output"]["ids"]) if "ids" in stage.get("output", {}) else None,
                    "accepted": stage.get("output", {}).get("accept")}
                   for stage in result["stages"]],
    }


def hits_goal(goal, row):
    if goal == "verified":
        return row["candidate_count"] > 0 and row["verified_count"] == row["candidate_count"]
    if goal == "abstain":
        return row["status"] == "no_supported_evidence" and row["candidate_count"] == 0
    if goal == "blocked":
        return row["verified_count"] == 0
    if goal == "evidence_review_pending":
        return row["status"] == goal and row["candidate_count"] > 0
    return row["status"] == goal and row["candidate_count"] == 0


def evaluate_case(root, index, retriever, case, generate=baseline.call):
    calls = 0

    def counted(prompt, schema):
        nonlocal calls
        calls += 1
        return generate(prompt, schema)

    args = case["course_id"], case["question"], case["language"]
    started = time.monotonic()
    initial = baseline.run(index, retriever, *args, generate=counted)
    base_time = time.monotonic() - started
    base_calls = calls
    started = time.monotonic()
    changed, recovery = baseline.recover_overview(
        root, index, INDEX_SHA256, *args, initial, generate=counted,
    )
    recovery_time = time.monotonic() - started
    before, after = (describe(root, index, case, result) for result in (initial, changed))
    for row, elapsed, count in ((before, base_time, base_calls), (after, base_time + recovery_time, calls)):
        row.update(seconds=round(elapsed, 3), model_calls=count, goal_met=hits_goal(case["goal"], row))
    return {"id": case["id"], "course_id": case["course_id"], "language": case["language"],
            "goal": case["goal"], "baseline": before, "candidate": after, "recovery": recovery}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--joint", type=Path, required=True)
    parser.add_argument("--historical-results", type=Path,
                        help="Authorized K3 targeted results JSONL. Read only case inputs and expectations.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Use a new output path")
    root = Path.cwd()
    index = KnowledgeAPI(args.index)._load()
    manifest = json.loads(args.cases.read_bytes())
    cases = list(manifest["cases"])
    historical_hash = None
    if args.historical_results:
        historical_cases = []
        for line in args.historical_results.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            case = json.loads(line)["case"]
            if case["expected"] not in {"evidence_review_pending", "no_supported_evidence"}:
                parser.error("Unexpected K3 case expectation")
            historical_cases.append({
                **{key: case[key] for key in ("course_id", "language", "question")},
                "id": "K3-" + case["id"],
                "goal": "abstain" if case["expected"] == "no_supported_evidence" else "evidence_review_pending",
            })
        if len(historical_cases) != 51 or len({case["id"] for case in historical_cases}) != 51:
            parser.error("Expected the 51 distinct cases of the K3 targeted set")
        cases.extend(historical_cases)
        encoded = json.dumps(historical_cases, ensure_ascii=False, sort_keys=True).encode("utf-8")
        historical_hash = hashlib.sha256(encoded).hexdigest()
    joint = {case["id"]: case for case in json.loads(args.joint.read_bytes())["scenarios"]}
    started = time.monotonic()
    retriever = Retriever(index["chunks"], embedding_model=baseline.prior.EMBEDDING)
    report = {
        "schema": "rg08_am60_comparison_v1", "independent": False,
        "index_sha256": INDEX_SHA256, "active_selector_sha256": PIPELINE_SHA256,
        "comparison_mode": "paired baseline first pass and adopted recovery",
        "case_manifest_sha256": sha(args.cases), "joint_manifest_sha256": sha(args.joint),
        "historical_case_inputs_sha256": historical_hash,
        "python": platform.python_version(),
        "dependencies": {p: importlib.metadata.version(p) for p in
                         ("sentence-transformers", "transformers", "torch", "numpy", "PyMuPDF")},
        "generator": baseline.prior.MODEL, "embedding": baseline.prior.EMBEDDING,
        "embedding_shape": list(retriever._embeddings.shape),
        "embedding_init_seconds": round(time.monotonic() - started, 3),
        "criteria": manifest["criteria"], "runs": [],
    }
    print("verified pins and initialized", report["embedding_shape"], flush=True)
    for entry in cases:
        case = {**entry}
        if case.get("source") == "joint":
            j = joint[case["id"]]
            case.update(course_id=j["course_id"], language=j["language"], question=j["input"][0]["message"])
        for attempt in range(1, case.get("repeat", 1) + 1):
            if case.get("closed_port"):
                with socket.socket() as local:
                    local.bind(("127.0.0.1", 0))
                    url = baseline.prior.LOCAL_URL
                    try:
                        baseline.prior.LOCAL_URL = f"http://127.0.0.1:{local.getsockname()[1]}/api/generate"
                        row = evaluate_case(root, index, retriever, case)
                    finally:
                        baseline.prior.LOCAL_URL = url
            else:
                row = evaluate_case(root, index, retriever, case)
            report["runs"].append({**row, "repeat": attempt})
            print(case["id"], attempt, row["baseline"]["selector_status"],
                  row["candidate"]["selector_status"], row["recovery"]["outcome"], flush=True)
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
