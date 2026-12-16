"""Restricted engineering review of exact RG08 answer candidates.

Outputs are for authorized project reviewers and cannot be used as approved
claim bundles. This command never runs in the public API.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from time import perf_counter

from .rg08_api import INDEX_SHA256, PIPELINE_SHA256, KnowledgeAPI
from .rg08_evidence_validation import validate_evidence
from .rg08_semantic_validation import assess_claim


def review_candidate(root, index, course_id, question, response, *, scope_claim=None, sections=None):
    if (
        response.get("api_version") != "rg08_internal_v1"
        or response.get("status") != "evidence_review_pending"
        or response.get("course_id") != course_id
        or response.get("student_facing") is not False
        or response.get("answer") != ""
    ):
        return []
    results = []
    seen = set()
    for evidence in response["evidence"]:
        started = perf_counter()
        technical = validate_evidence(root, index, course_id, evidence, index_sha256=INDEX_SHA256)
        validation_seconds = perf_counter() - started
        semantic = None
        quote = evidence["quote"]
        in_scope = sections is None or technical.get("section_id") in sections
        if technical["technical_integrity"] == "verified" and in_scope and quote not in seen:
            assessment = dict(
                evidence_id=evidence["chunk_id"], course_id=course_id, quote=quote,
                technical_integrity="verified", source_context=evidence["source_context"],
            )
            semantic = assess_claim(question, quote, [assessment])
        selected = semantic is not None and semantic["semantic_support"] == "supported_candidate"
        scope_assessment = None
        if selected and scope_claim is not None:
            scope_assessment = assess_claim(question, scope_claim, [assessment])
            selected = scope_assessment["semantic_support"] == "supported_candidate"
        if selected:
            seen.add(quote)
        results.append(dict(evidence=evidence, technical=technical, semantic=semantic,
                            scope_assessment=scope_assessment, in_section_scope=in_scope, selected=selected,
                            validation_seconds=round(validation_seconds, 4)))
    return results


def _has_anchor(text, anchors):
    normalized = " ".join(text.casefold().split())
    return any(anchor.casefold() in normalized for anchor in anchors)


def _case_rating(case, status, baseline_count, verified_count, supported_anchor, selected_count, off_topic):
    if case.get("expected_status"):
        return "PASS" if status == case["expected_status"] and not baseline_count else "FAIL"
    if baseline_count and not verified_count:
        return "BLOCKED"
    if not supported_anchor:
        return "PARTIAL" if selected_count else "FAIL"
    return "PARTIAL" if off_topic else "PASS"


def evaluate(root, index_path, cases, out):
    root, out = root.resolve(), out.resolve()
    if out.is_relative_to(root):
        raise ValueError("Private answer candidates must be written outside the repository")
    raw = index_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INDEX_SHA256:
        raise ValueError("Index differs from the evaluated pin")
    index = json.loads(raw)
    api = KnowledgeAPI(index_path)
    start = perf_counter()
    api.prepare()
    result = dict(student_facing=False, human_review="pending", index_sha256=INDEX_SHA256,
                  pipeline_sha256=PIPELINE_SHA256, prepare_seconds=round(perf_counter()-start, 3), rows=[])
    by_id = {item["chunk_id"]: item for item in index["chunks"]}
    with out.open("x", encoding="utf-8") as stream:
        for case in cases:
            cid, question, lang = (case[name] for name in ("course_id", "question", "language"))
            start = perf_counter()
            response = api.query(cid, question, lang)
            api_seconds = round(perf_counter()-start, 3)
            start = perf_counter()
            audit = review_candidate(root, index, cid, question, response,
                                     scope_claim=case.get("scope_claim"), sections=case.get("sections"))
            review_seconds = round(perf_counter()-start, 3)
            baseline = response["evidence"]
            verified = [item for item in audit if item["technical"]["technical_integrity"] == "verified"]
            curated = [item["evidence"] for item in audit if item["selected"]]
            anchors = case.get("anchors", [])
            scope = index["course_profiles"][cid]["status"]
            retrieval = {}
            if anchors:
                for method in ("bm25", "dense", "hybrid"):
                    started = perf_counter()
                    hits = api._retriever.retrieve(cid, question, top_k=3, method=method)
                    if any(hit.course_id != cid for hit in hits):
                        raise ValueError("Course isolation failed")
                    retrieval[method] = dict(
                        hits=[hit.chunk_id for hit in hits],
                        anchor_hit=any(_has_anchor(by_id[hit.chunk_id]["text"], anchors) for hit in hits),
                        seconds=round(perf_counter()-started, 4),
                    )
            baseline_direct = sum(_has_anchor(item["quote"], anchors) for item in baseline)
            curated_direct = sum(_has_anchor(item["quote"], anchors) for item in curated)
            rating = _case_rating(case, response["status"], len(baseline), len(verified), curated_direct,
                                  len(curated), len(curated)-curated_direct)
            profile = dict(case=case, route=response["status"], scope=scope, rating=rating,
                           api_seconds=api_seconds, review_seconds=review_seconds,
                           retrieved=retrieval, baseline_evidence=len(baseline),
                           verified_evidence=len(verified), baseline_anchor_spans=baseline_direct,
                           retained_evidence=len(curated), retained_anchor_spans=curated_direct,
                           audit=audit, answer_candidate=[
                               dict(text=item["quote"], active_project_page=item["active_pdf_page"],
                                    section=item["section_id"], source_class=item["source_class"],
                                    content_scope=item["content_scope"], active_pdf_sha256=item["active_pdf_sha256"])
                               for item in curated])
            result["rows"].append(profile)
            # Save incremental results in case a later model call is interrupted.
            stream.seek(0)
            json.dump(result, stream, ensure_ascii=False, indent=2)
            stream.truncate()
            stream.flush()
            print(case["id"], response["status"], rating, api_seconds, review_seconds,
                  f"baseline {baseline_direct}/{len(baseline)}", f"retained {curated_direct}/{len(curated)}",
                  f"technical {len(verified)}/{len(baseline)}",
                  {method: value["anchor_hit"] for method, value in retrieval.items()}, flush=True)
        result["counts"] = dict(Counter(row["rating"] for row in result["rows"]))
        stream.seek(0)
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.truncate()
    print(result["counts"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, type=Path)
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--private-output", required=True, type=Path)
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8-sig"))
    evaluate(Path(__file__).resolve().parents[2], args.index, cases, args.private_output)


if __name__ == "__main__":
    main()
