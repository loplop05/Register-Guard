"""Score a frozen student-facing engineering matrix through the actual Advisor service.

The rubric checks the independent source projection and public response schema.
HTTP session access and browser rendering are covered by the separate live sweep.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from time import perf_counter

from src.api.advisor_runtime import ask_with_presentation, conversations
from src.api.schemas import AdvisorMessageResponse
from src.core.catalog import load_catalog
from src.knowledge import rg08_project_information as project
from src.knowledge.academic_request import AcademicOperation, academic_text
from src.knowledge.rg08_academic_answer import _broad_quotes
from src.knowledge.rg08_pilot_translation import arabic_rendering
from src.knowledge.rg08_source_verification import check_private_path


CASE_FILE = Path("data/knowledge/evaluation/rg08_integrated_engineering_cases.json")
FOCUS = {"description": {"02"}, "topics": {"02", "04"}, "outcomes": {"03"},
         "skills": {"03"}, "objective": {"03", "02"}, "weekly": {"04"},
         "activities": {"06"}, "resources": {"07"}}
_CITATION = re.compile(r"\[(?:Project KB|RegisterGuard study note|معرفة المشروع|ملخص المشروع),?.*?\]$")


def normalized(text):
    return " ".join(academic_text(text).split())


def native_language(text, language):
    arabic = len(re.findall(r"[\u0621-\u064a]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    total = max(1, arabic + latin)
    return arabic / total >= .55 if language != "en" else latin / total >= .55


def source_rows(response, chunks, case):
    """Check each displayed excerpt against the bound course, locator and source text."""
    verified, invalid = [], 0
    for line in response.text.splitlines():
        match = _CITATION.search(line)
        if not match:
            continue
        citation = match[0]
        quote = line[:match.start()].removeprefix("- ").strip()
        cid = re.search(r"(?:course|مقرر) (\d{7})", citation)
        section = re.search(r"(?:section|قسم) (\d{2})", citation)
        page = re.search(r"(?:page|p\.|الصفحة|صفحة المشروع|صفحة المصدر التاريخي) (\d+)", citation)
        matches = []
        for chunk in chunks:
            if not cid or not section or cid[1] != case["course_id"] or cid[1] != chunk["course_id"]:
                continue
            if section[1] != chunk.get("source_section_id", chunk["section_id"]):
                continue
            expected_page = chunk.get("reference_page", chunk.get("active_pdf_page"))
            if chunk.get("reference_locator") == "native_docx_objectives":
                if not re.search(r"original DOCX|المستند الأصلي", citation):
                    continue
            elif not page or int(page[1]) != expected_page:
                continue
            if normalized(quote) in normalized(chunk["text"]):
                matches.append(chunk)
                continue
            if case["language"] != "en" and "reference_page" not in chunk:
                for operation in (AcademicOperation.OVERVIEW, AcademicOperation.OUTCOMES):
                    for original in _broad_quotes(chunk, operation, case["question"], "ar"):
                        rendering = arabic_rendering({**chunk, "quote": original})
                        if rendering and normalized(rendering) == normalized(quote):
                            matches.append(chunk)
                            break
        if matches:
            verified.append((quote, matches[0]))
        else:
            invalid += 1
    return verified, invalid


def appropriate_section(chunk, operation, quote):
    if operation == "focused":
        return True
    if chunk["section_id"] not in FOCUS[operation]:
        return False
    kind = chunk.get("note_kind")
    if kind:
        if operation == "objective":
            return kind == "objective"
        if operation == "outcomes":
            return kind in {"outcomes", "skills"}
        if operation == "skills":
            return kind == "skills"
        if operation == "weekly":
            return kind == "weekly"
        return True
    if operation == "objective":
        return bool(re.search(r"\bCEO\d+|الأهداف|أهداف المقرر", quote, re.I))
    if operation == "skills":
        return bool(re.search(r"\b(?:S\d+|ILO\d+-s|skills)\b|مهارات", quote, re.I))
    if operation == "weekly":
        return bool(re.search(r"\bweek\b|أسبوع|الأسبوع", quote, re.I))
    return True


def score(response, case, chunks):
    operation = case["operation"]
    items, invalid = source_rows(response, chunks, case)
    if response.approved_sources is not None or invalid:
        return "FAIL", "invalid_locator_or_release", len(items), invalid
    academic = response.academic
    if academic and (academic.course_id != case["course_id"] or academic.scope != "local_pilot"):
        return "FAIL", "wrong_pilot_scope", len(items), invalid
    if operation in {"limited", "control"}:
        good = response.kind in {"review", "unsupported", "clarification"} and not items and academic is None
        return ("PASS" if good else "FAIL"), "abstention", len(items), invalid
    if academic:
        section = {"description": "Course description", "topics": "Course description",
                   "outcomes": "Learning outcomes", "skills": "Learning outcomes",
                   "objective": "Learning outcomes"}.get(operation)
        section_ok = operation == "focused" or (section is not None and all(
            ref.section in (section, "وصف المقرر" if section == "Course description" else "مخرجات التعلم")
            for ref in academic.pilot_references))
        quote_texts = [s.text for s in academic.sections]
        terms = case.get("terms", [])
        term_ok = not terms or any(normalized(term) in normalized(" ".join(quote_texts)) for term in terms)
        full = section_ok and term_ok and academic.coverage == "full" and all(
            native_language(text, case["language"]) for text in quote_texts)
        return ("PASS" if full else "PARTIAL"), "pilot_coverage_or_language", len(quote_texts), 0
    if not items:
        return ("UNAVAILABLE" if response.kind in {"review", "unsupported", "clarification"} else "FAIL",
                "no_verified_content", 0, 0)
    section_ok = all(appropriate_section(chunk, operation, quote) for quote, chunk in items)
    language_ok = all(native_language(quote, case["language"]) for quote, _ in items)
    term_ok = not case.get("terms") or any(normalized(term) in normalized(" ".join(q for q, _ in items))
                                          for term in case["terms"])
    explanation_ok = not case.get("explanation") or ("General educational background" in response.text or
                                                     "شرح تعليمي عام" in response.text)
    substantive = any(len(quote) >= 20 for quote, _ in items) or sum(len(quote) for quote, _ in items) >= 35
    full = section_ok and language_ok and term_ok and explanation_ok and substantive and response.kind == "answer"
    return ("PASS" if full else "PARTIAL"), (
        "complete" if full else "scope_or_language_or_explanation"), len(items), 0


def cases(spec):
    for cid in spec["course_ids"]:
        limited = cid in spec["limited"]
        for operation, prompts in spec["prompts"].items():
            if limited and operation != "topics":
                continue
            for language, prompt in prompts.items():
                yield {"id": f"{cid}-{operation}-{language}", "course_id": cid,
                       "operation": "limited" if limited else operation,
                       "language": language, "question": prompt.format(cid=cid)}
    for operation, rows in (("focused", spec["focused"]), ("control", spec["controls"])):
        for case in rows:
            yield {**case, "operation": operation}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projection", required=True, type=Path)
    parser.add_argument("--references", required=True, type=Path)
    parser.add_argument("--evaluated-index", required=True, type=Path)
    parser.add_argument("--display-manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    check_private_path(args.output, root, new=True)
    raw = (root / CASE_FILE).read_bytes()
    spec = json.loads(raw)
    catalog, _ = load_catalog()
    if spec["course_ids"] != sorted(catalog):
        raise ValueError("Frozen case catalog is different.")
    os.environ.update(RG_ADVISOR_MESSAGING="local", RG08_INDEX_VERSION="evaluated",
                      RG08_INDEX=str(args.evaluated_index.resolve()),
                      RG08_LOCAL_DISPLAY_MANIFEST=str(args.display_manifest.resolve()),
                      RG08_PROJECT_INFORMATION_INDEX=str(args.projection.resolve()),
                      RG08_PROJECT_REFERENCE_DIR=str(args.references.resolve()))
    projection = project.configured_projection(root)
    if projection is None:
        raise ValueError("Unverified projection")
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps({"case_sha256": hashlib.sha256(raw).hexdigest(),
                                 "projection_sha256": hashlib.sha256(args.projection.read_bytes()).hexdigest(),
                                 "layer": "actual Advisor service + response schema", "independent": False}) + "\n")
        for case in cases(spec):
            cid = case["course_id"]
            start = perf_counter()
            identifier = None
            try:
                identifier, reply = ask_with_presentation(case["question"], None, owner="frozen-integrated",
                                                           presentation_mode="local_pilot")
                response = AdvisorMessageResponse(
                    conversation_id=identifier, kind=reply.kind, text=reply.text,
                    academic=reply.presentation.academic if reply.presentation else None,
                    approved_sources=reply.presentation.approved_sources if reply.presentation else None,
                )
                result = score(response, case, project.course_chunks(root, projection, cid))
            except Exception as exc:
                result = ("FAIL", type(exc).__name__, 0, 0)
            finally:
                if identifier:
                    conversations.reset(identifier, "frozen-integrated")
            status, reason, count, invalid = result
            output.write(json.dumps({"id": case["id"], "course_id": cid, "operation": case["operation"],
                                     "language": case["language"], "status": status, "reason": reason,
                                     "verified_extracts": count, "invalid_locators": invalid,
                                     "seconds": round(perf_counter() - start, 4)}) + "\n")
            output.flush()


if __name__ == "__main__":
    main()
