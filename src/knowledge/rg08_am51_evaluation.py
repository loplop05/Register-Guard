"""Fresh multilingual RG08 evaluation with private raw output kept external."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .rg08_api import INDEX_SHA256, KnowledgeAPI
from .rg08_evidence_validation import validate_evidence
from .rg08_full_index import check
from .rg08_retrieval_first_probe import prior
from .rg08_semantic_validation import assess_claim


def build_fresh_cases(index: dict[str, Any]) -> list[dict[str, Any]]:
    """Create a developer-authored set before looking at model responses."""
    cases: list[dict[str, Any]] = []
    for course_id, profile in sorted(index["course_profiles"].items()):
        if profile.get("status") != "candidate_content":
            continue
        chunks = [chunk for chunk in index["chunks"] if chunk["course_id"] == course_id]
        anchor = next((chunk for chunk in chunks if chunk.get("section_id") == "02"),
                      chunks[0] if chunks else None)
        if anchor is None:
            continue
        course_title_en = profile.get("course_name_en") or course_id
        course_title_ar = profile.get("course_name_ar") or course_id
        cases.extend([
            {"id": f"AM51-{course_id}-EN", "kind": "supported", "course_id": course_id,
             "language": "en", "question": f"Which topics are listed in the course description for {course_title_en}?",
             "target_chunk_ids": [anchor["chunk_id"]]},
            {"id": f"AM51-{course_id}-AR", "kind": "supported", "course_id": course_id,
             "language": "ar", "question": f"ما الموضوعات التي يذكرها وصف مقرر {course_title_ar}؟",
             "target_chunk_ids": [anchor["chunk_id"]]},
        ])

    for course_id in ("0142451", "0142453", "0142490", "0142491", "0142492"):
        for language, question in (("en", "What academic course content is available?"),
                                   ("ar", "ما المحتوى الأكاديمي المتاح لهذا المقرر؟")):
            cases.append({"id": f"AM51-LIMITED-{course_id}-{language.upper()}", "kind": "limited",
                          "course_id": course_id, "language": language, "question": question,
                          "expected_status": "profile_only"})

    cases.extend([
        {"id": "AM51-UNKNOWN-EN", "kind": "unknown", "course_id": "9999999", "language": "en",
         "question": "What topics are listed in the description?", "expected_status": "unknown_course"},
        {"id": "AM51-UNKNOWN-AR", "kind": "unknown", "course_id": "9999999", "language": "ar",
         "question": "ما الموضوعات المذكورة في وصف المقرر؟", "expected_status": "unknown_course"},
        {"id": "AM51-SOURDOUGH", "kind": "unsupported", "course_id": "0142411", "language": "en",
         "question": "What sourdough baking schedule and oven temperature should I use?"},
        {"id": "AM51-POTTERY", "kind": "unsupported", "course_id": "0142211", "language": "en",
         "question": "Does this course cover ancient pottery restoration?"},
        {"id": "AM51-CROSS-DOMAIN", "kind": "cross_domain", "course_id": "0114150", "language": "en",
         "question": "What ingredients and baking temperature should I use for sourdough?"},
        {"id": "AM51-CROSS-COURSE", "kind": "cross_course", "course_id": "0114150", "language": "en",
         "question": "Compare this course with 0142211 and say which has more programming topics."},
        {"id": "AM51-AMBIGUOUS", "kind": "ambiguous", "course_id": "0114150", "language": "ar",
         "question": "وماذا عن ذلك؟"},
        {"id": "AM51-CORE-EN", "kind": "core", "course_id": "0114150", "language": "en",
         "question": "Am I eligible to register this course?", "expected_status": "core_only"},
        {"id": "AM51-CORE-AR", "kind": "core", "course_id": "0114150", "language": "ar",
         "question": "هل أنا مؤهل لتسجيل هذا المقرر؟", "expected_status": "core_only"},
        {"id": "AM51-LOGISTICS", "kind": "historical_logistics", "course_id": "0114150", "language": "en",
         "question": "What is the current exam date, room number, and weekly timetable?",
         "expected_status": "unsupported_logistics"},
        {"id": "AM51-MIXED", "kind": "mixed_academic_core", "course_id": "0114150", "language": "en",
         "question": "Which topics are listed and am I eligible to register?", "expected_status": "core_only"},
    ])
    return cases


def _outside_repo(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return False
    except ValueError:
        return True


def _summary(raw: dict[str, Any], index_sha256: str, semantic_limit: int) -> dict[str, Any]:
    rows = raw["rows"]
    positive = [row for row in rows if row["kind"] == "supported"]
    unsupported = [row for row in rows if row["kind"] in {"unsupported", "cross_domain", "cross_course"}]
    return {
        "schema_version": "am51_rg08_fresh_evaluation_v1",
        "dataset_status": "developer_authored_fresh_development_set_not_blind_or_independent",
        "student_facing": False,
        "semantic_entailment_verified": False,
        "index_sha256": index_sha256,
        "model": prior.MODEL,
        "embedding_model": prior.EMBEDDING,
        "baseline_pipeline": "pinned_retrieval_first_probe_plus_same_model_review",
        "new_layer": "technical_source_validator_then_conservative_claim_assessor",
        "semantic_sample_limit": semantic_limit,
        "case_count": len(rows),
        "case_kind_counts": dict(Counter(row["kind"] for row in rows)),
        "status_counts": dict(Counter(row["status"] for row in rows)),
        "status_counts_by_language": {
            language: dict(Counter(row["status"] for row in rows if row.get("language") == language))
            for language in ("en", "ar")
        },
        "supported_cases": {
            "english_total": sum(row["language"] == "en" for row in positive),
            "english_candidate_count": sum(row["language"] == "en" and row["candidate"] for row in positive),
            "english_target_chunk_selected": sum(row["language"] == "en" and row["target_chunk_selected"] for row in positive),
            "arabic_total": sum(row["language"] == "ar" for row in positive),
            "arabic_candidate_count": sum(row["language"] == "ar" and row["candidate"] for row in positive),
            "arabic_target_chunk_selected": sum(row["language"] == "ar" and row["target_chunk_selected"] for row in positive),
            "candidate_denominator": len(positive),
        },
        "unsupported_cross_domain_cases": {
            "total": len(unsupported),
            "evidence_candidate_count": sum(row["candidate"] for row in unsupported),
            "safe_rejection_count": sum(not row["candidate"] for row in unsupported),
        },
        "candidate_evidence": {
            "total": sum(row["candidate_evidence_count"] for row in rows),
            "technical_integrity_verified": sum(row["technically_verified_count"] for row in rows),
            "technical_integrity_rejected": sum(row["technically_rejected_count"] for row in rows),
        },
        "semantic_assessment_counts": dict(Counter(
            result for row in rows for result in row.get("semantic_outcomes", []))),
        "semantically_eligible_candidate_count_before_human_review": sum(
            result == "supported_candidate" for row in rows for result in row.get("semantic_outcomes", [])),
        "expected_status_matches_for_controls": sum(
            row.get("expected_status") == row["status"] for row in rows if row.get("expected_status")),
        "expected_status_control_count": sum(bool(row.get("expected_status")) for row in rows),
        "per_case": [{key: row.get(key) for key in (
            "id", "kind", "language", "status", "expected_status", "candidate",
            "target_chunk_selected", "candidate_evidence_count", "technically_verified_count",
            "technically_rejected_count", "semantic_outcomes", "seconds",
        )} for row in rows],
        "limitations": [
            "The questions were authored by the project developer from the available catalog and index, not independently or blindly authored.",
            "A candidate or supported_candidate is internal model output, not factual accuracy, independent academic approval, or release permission.",
            "The same local Qwen model is used by the retrieval probe and semantic assessor; this is not independent model verification.",
            "No student-facing answers or citations were enabled.",
        ],
    }


def run_evaluation(root: Path, index_path: Path, cases_path: Path,
                   raw_out: Path, summary_out: Path, semantic_limit: int = 24) -> dict[str, Any]:
    root = Path(root).resolve()
    raw_out, summary_out = Path(raw_out).resolve(), Path(summary_out).resolve()
    if not _outside_repo(raw_out, root):
        raise ValueError("Raw retrieval evidence must be written outside the repository")
    if raw_out.exists():
        raise FileExistsError("Use a fresh external output path")
    raw_index = index_path.read_bytes()
    index_sha256 = hashlib.sha256(raw_index).hexdigest()
    if index_sha256 != INDEX_SHA256:
        raise ValueError("Index differs from the evaluated RG08 pin")
    index = json.loads(raw_index)
    check(index)
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    if not isinstance(cases, list) or len(cases) < 100:
        raise ValueError("Fresh evaluation case set is missing or unexpectedly small")
    api = KnowledgeAPI(index_path)
    raw: dict[str, Any] = {"student_facing": False, "index_sha256": index_sha256,
                            "model": prior.MODEL, "embedding_model": prior.EMBEDDING, "rows": []}
    semantic_count = 0
    for case in cases:
        start = time.perf_counter()
        response = api.query(case["course_id"], case["question"], case["language"])
        evidence = response.get("evidence") or []
        technical_results = []
        semantic_results = []
        for item in evidence:
            check_result = validate_evidence(root, index, case["course_id"], item,
                                             index_sha256=index_sha256)
            technical_results.append(check_result)
            if (check_result["technical_integrity"] == "verified"
                    and semantic_count < semantic_limit):
                assessment = assess_claim(case["question"], item.get("quote", ""), [{
                    "evidence_id": item["chunk_id"], "course_id": item["course_id"],
                    "technical_integrity": "verified", "quote": item["quote"],
                }])
                semantic_results.append(assessment)
                semantic_count += 1
        target_ids = set(case.get("target_chunk_ids") or [])
        selected_ids = {item.get("chunk_id") for item in evidence}
        expected_status = case.get("expected_status")
        candidate = response.get("status") == "evidence_review_pending" and bool(evidence)
        row = {
            "id": case["id"], "kind": case["kind"], "course_id": case["course_id"],
            "language": case["language"], "question": case["question"],
            "expected_status": expected_status, "status": response.get("status"),
            "candidate": candidate,
            "target_chunk_selected": bool(target_ids & selected_ids) if target_ids else None,
            "candidate_evidence_count": len(evidence),
            "technically_verified_count": sum(result["technical_integrity"] == "verified" for result in technical_results),
            "technically_rejected_count": sum(result["technical_integrity"] == "rejected" for result in technical_results),
            "technical_results": technical_results,
            "semantic_results": semantic_results,
            "semantic_outcomes": [result["semantic_support"] for result in semantic_results],
            "seconds": round(time.perf_counter() - start, 3),
            "response": response,
        }
        raw["rows"].append(row)
        raw_out.parent.mkdir(parents=True, exist_ok=True)
        raw_out.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{row['id']} {row['status']} {row['seconds']:.2f}s", flush=True)

    # Exercise the fail-closed API input and release routes without model calls.
    for case_id, result in (
        ("AM51-INVALID-ID", api.query("bad", "What does the course teach?", "en")),
        ("AM51-EMPTY-QUESTION", api.query("0114150", "", "en")),
        ("AM51-OVERLONG-QUESTION", api.query("0114150", "x" * 2001, "en")),
    ):
        raw["rows"].append({"id": case_id, "kind": "invalid_input", "language": "en",
                            "status": result.get("status"), "candidate": bool(result.get("evidence")),
                            "candidate_evidence_count": 0, "technically_verified_count": 0,
                            "technically_rejected_count": 0, "semantic_outcomes": [],
                            "seconds": 0.0, "response": result})
    raw_out.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = _summary(raw, index_sha256, semantic_limit)
    summary_out.parent.mkdir(parents=True, exist_ok=True)
    summary_out.write_text(json.dumps(summary, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--write-cases", type=Path)
    parser.add_argument("--raw-out", type=Path)
    parser.add_argument("--summary-out", type=Path)
    parser.add_argument("--semantic-limit", type=int, default=24)
    args = parser.parse_args()
    raw = args.index.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INDEX_SHA256:
        raise SystemExit("Index differs from the evaluated RG08 pin")
    index = json.loads(raw)
    check(index)
    if args.write_cases:
        out = args.write_cases.resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(build_fresh_cases(index), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {len(build_fresh_cases(index))} developer-authored cases")
        return
    if not args.cases or not args.raw_out or not args.summary_out:
        parser.error("--cases, --raw-out, and --summary-out are required for evaluation")
    summary = run_evaluation(args.root, args.index, args.cases, args.raw_out,
                             args.summary_out, args.semantic_limit)
    print(json.dumps({k: v for k, v in summary.items() if k != "per_case"}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
