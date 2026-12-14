"""Run a frozen reviewer-controlled RG08 evaluation with private output."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from .rg08_api import INDEX_SHA256, PIPELINE_SHA256, KnowledgeAPI
from .rg08_evidence_validation import validate_evidence
from .rg08_full_generation_probe import EMBEDDING, MODEL
from .rg08_semantic_validation import assess_claim
from .rg08_source_verification import check_private_path, load_pinned_index

CATEGORIES = frozenset({
    "supported", "unsupported", "cross_course", "cross_domain", "ambiguous",
    "partial", "limited", "historical", "unsupported_inference", "core",
    "citation_accuracy", "unapproved_source",
})
STATUSES = frozenset({
    "evidence_review_pending", "no_supported_evidence", "core_only", "profile_only",
})
JUDGMENTS = frozenset({"supported", "partial", "unsupported", "uncertain", "no_candidate"})
LOCATORS = frozenset({"correct", "incorrect", "no_candidate"})


def _read(path):
    return json.loads(path.read_bytes())


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write(path, obj):
    with path.open("x", encoding="utf-8") as file:
        json.dump(obj, file, ensure_ascii=False, indent=2)


def _by_id(rows, keys):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of evaluation rows")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError("Invalid evaluation row fields")
        row_id = row["id"]
        if not isinstance(row_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", row_id) or row_id in result:
            raise ValueError("Invalid or duplicate evaluation ID")
        result[row_id] = row
    return result


def frozen_cases(manifest, cases_path):
    raw_cases = cases_path.read_bytes()
    if (not isinstance(manifest, dict)
            or set(manifest) != {"review_record", "cases_sha256", "key_sha256"}
            or not all(isinstance(v, str) and v.strip() for v in manifest.values())
            or not re.fullmatch(r"[a-f0-9]{64}", manifest["key_sha256"])
            or hashlib.sha256(raw_cases).hexdigest() != manifest["cases_sha256"]):
        raise ValueError("Reviewer freeze record or question digest is invalid")
    rows = _by_id(json.loads(raw_cases), {"id", "category", "course_id", "language", "question"})
    for row in rows.values():
        if (not all(isinstance(value, str) for value in row.values())
                or row["category"] not in CATEGORIES or row["language"] not in {"en", "ar"}
                or not re.fullmatch(r"[0-9]{7}", row["course_id"])
                or not row["question"].strip() or len(row["question"]) > 2000):
            raise ValueError("Invalid frozen case")
    if ({row["category"] for row in rows.values()} != CATEGORIES
            or {row["language"] for row in rows.values()} != {"en", "ar"}
            or {row["language"] for row in rows.values() if row["category"] == "supported"} != {"en", "ar"}):
        raise ValueError("Held-out set lacks required category or bilingual supported coverage")
    return rows


def run(root, index_path, rows, api):
    index, digest = load_pinned_index(index_path)
    results = []
    for case in rows.values():
        course_id = case["course_id"]
        response = api.query(course_id, case["question"], case["language"])
        evidence = response["evidence"]
        technical = [validate_evidence(root, index, course_id, item, index_sha256=digest) for item in evidence]
        verified = [{
            "evidence_id": item["chunk_id"], "course_id": course_id, "quote": item["quote"],
            "source_context": item["source_context"], "technical_integrity": "verified",
        } for item, decision in zip(evidence, technical) if decision["technical_integrity"] == "verified"]
        # One evidence association per assessment, matching the rubric for spans.
        semantic = [{
            **assess_claim(case["question"], item["quote"], [item]),
            "evidence_id": item["evidence_id"],
        } for item in verified]
        results.append({
            "id": case["id"], "status": response["status"], "evidence": evidence,
            "technical": technical, "semantic": semantic,
            "private_boundary_ok": response["student_facing"] is False and response["answer"] == "",
        })
    return results


def score(rows, key, observations, judgments):
    expected = _by_id(key, {"id", "status", "support_rubric", "locator_rubric"})
    reviewed = _by_id(judgments, {"id", "support", "locator"})
    actual = _by_id(observations, {"id", "status", "evidence", "technical", "semantic", "private_boundary_ok"})
    if not rows.keys() == expected.keys() == reviewed.keys() == actual.keys():
        raise ValueError("Question, key, result and review coverage must match exactly")
    totals = Counter()
    failures = []
    for ident, case in rows.items():
        grade, result, target = reviewed[ident], actual[ident], expected[ident]["status"]
        if not all(isinstance(expected[ident][field], str) and expected[ident][field].strip()
                   for field in ("support_rubric", "locator_rubric")):
            raise ValueError("Expected support and locator rubrics must be frozen")
        if (not all(isinstance(value, str) for value in (grade["support"], grade["locator"], target))
                or grade["support"] not in JUDGMENTS or grade["locator"] not in LOCATORS or target not in STATUSES):
            raise ValueError("Invalid reviewer judgment or expected status")
        candidate = bool(result["evidence"])
        if candidate == (grade["support"] == "no_candidate") or candidate == (grade["locator"] == "no_candidate"):
            raise ValueError("Reviewer judgment does not match candidate presence")
        totals["expected_status_matches"] += result["status"] == target
        totals["retrieval_candidates"] += candidate
        totals["technical_verified_items"] += sum(r["technical_integrity"] == "verified" for r in result["technical"])
        totals["automated_supported_candidates"] += sum(r["semantic_support"] == "supported_candidate" for r in result["semantic"])
        totals["independently_supported_candidates"] += grade["support"] == "supported"
        totals["candidate_sets_with_correct_locators"] += grade["locator"] == "correct"
        totals["unexpected_candidate_acceptance"] += candidate and target != "evidence_review_pending"
        totals["boundary_failures"] += result["private_boundary_ok"] is not True
        if (result["status"] != target or result["private_boundary_ok"] is not True
                or candidate and (grade["support"] != "supported" or grade["locator"] != "correct")):
            failures.append({"id": ident, "category": case["category"], "status": result["status"]})
    return {
        "cases": len(rows), "courses": len({row["course_id"] for row in rows.values()}),
        "languages": dict(Counter(row["language"] for row in rows.values())),
        "counts": dict(totals), "failures": failures,
        "scope": "internal evidence only; public citation release not exercised",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "score"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--index", type=Path)
    parser.add_argument("--key", type=Path)
    parser.add_argument("--results", type=Path)
    parser.add_argument("--judgments", type=Path)
    args = parser.parse_args()
    for path in (args.freeze, args.cases, args.out, args.index, args.key, args.results, args.judgments):
        if path is not None:
            check_private_path(path, args.root, new=path == args.out)
    manifest = _read(args.freeze)
    rows = frozen_cases(manifest, args.cases)
    freeze_sha256 = _sha(args.freeze)
    if args.stage == "run":
        if not args.index or any((args.key, args.results, args.judgments)):
            parser.error("Run requires --index and does not accept reviewer scores or keys")
        results = run(args.root, args.index, rows, KnowledgeAPI(args.index))
        _write(args.out, {
            "freeze_sha256": freeze_sha256, "index_sha256": INDEX_SHA256,
            "selector_sha256": PIPELINE_SHA256, "generator": MODEL, "embedding": EMBEDDING,
            "results": results,
        })
    else:
        if not all((args.key, args.results, args.judgments)) or args.index:
            parser.error("Score requires --key, --results and --judgments")
        results = _read(args.results)
        raw_key = args.key.read_bytes()
        if (hashlib.sha256(raw_key).hexdigest() != manifest["key_sha256"]
                or results.get("freeze_sha256") != freeze_sha256
                or results.get("index_sha256") != INDEX_SHA256 or results.get("selector_sha256") != PIPELINE_SHA256):
            raise ValueError("Run, frozen key or index version mismatch")
        summary = score(rows, json.loads(raw_key), results["results"], _read(args.judgments))
        _write(args.out, {"review_record": manifest["review_record"], **summary})


if __name__ == "__main__":
    main()
