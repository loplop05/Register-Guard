"""Local terminal interface for the experimental academic-answer workflow."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from time import perf_counter

from src.core.catalog import load_catalog

from .course_matcher import find_course_mentions, match_course
from .rg08_academic_answer import AcademicReviewer, Question


def resolve(text, selected, catalog):
    explicit, unknown, ambiguous = find_course_mentions(text, catalog)
    if unknown or ambiguous or len(explicit) > 1:
        raise ValueError("Use one reviewed course name or exact course ID in each request.")
    if explicit:
        return explicit[0]
    if selected:
        result = match_course(selected)
        if result["status"] == "matched":
            return result["course_id"]
    raise ValueError("Name a course in the question or enter /course followed by its name or ID.")


def render(result, catalog):
    course = catalog[result["course_id"]]
    title = course["name_ar"] if result["language"] == "ar" else course.get("name_en") or course["name_ar"]
    lines = [
        "\n" + title + " (" + result["course_id"] + ")",
        f"Private academic candidate | {result['operation']} | coverage: {result['coverage']} | {result['seconds']} s",
        f"Pinned Knowledge: {result['pinned_status'] or 'not invoked'} | assessment: {result['reason']}",
    ]
    used = set()
    for claim in result["claims"]:
        ids = " ".join(f"[{key}]" for key in claim["evidence"])
        lines.append(f"- {claim['text']} {ids}")
        used.update(claim["evidence"])
    if not used:
        lines.append("No synthesized claim passed validation. / لم تجتز أي عبارة مُولّدة التحقق.")
    if result.get("translation_proposals"):
        lines.append("Unverified translation proposals for comparison / مسودات ترجمة غير معتمدة للمقارنة:")
        for proposal in result["translation_proposals"]:
            ids = " ".join(f"[{key}]" for key in proposal["evidence"])
            lines.append(f"- {proposal['text']} {ids}")
    if result["coverage"] == "partial":
        lines.append("Some requested detail remains unverified. / لا تزال بعض التفاصيل المطلوبة غير موثقة.")
    if result["reason"] == "concept_reference_only":
        lines.append("The source can name the concept without supplying the requested explanation. / قد يذكر المصدر المفهوم دون شرح الإجراء المطلوب.")
    if used or result["evidence"]:
        lines.append("Verified active-project PDF excerpts for local review:")
    for key, item in enumerate(result["evidence"], 1):
        label = "cited" if key in used else "retrieved, not cited"
        lines.append(
            f"[{key}] {item['source_file']} · active page {item['active_pdf_page']} · section "
            f"{item['section_id']} · {item['content_scope']} · {label}\n    {item['quote']}"
        )
    return "\n".join(lines)


def run_batch(reviewer, cases, output, *, include_pinned):
    catalog, _ = load_catalog()
    started = perf_counter()
    reviewer.prepare()
    startup = round(perf_counter() - started, 3)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({"encoder_seconds": startup, "student_facing": False}) + "\n")
        for case in cases:
            cid = case.get("course_id") or resolve(case["question"], None, catalog)
            question = Question.parse(cid, case.get("query") or case["question"], case["language"])
            result = reviewer.review(question, include_pinned=include_pinned)
            stream.write(json.dumps({"case": case, "result": result}, ensure_ascii=False) + "\n")
            stream.flush()
            print(case["id"], cid, result["pinned_status"], result["coverage"], len(result["claims"]),
                  result["reason"], result["seconds"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--private-output", type=Path)
    parser.add_argument("--candidate-only", action="store_true", help="Reuse the pinned encoder without repeating baseline generation.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if bool(args.cases) != bool(args.private_output):
        parser.error("--cases and --private-output must be supplied together")
    if args.private_output and args.private_output.resolve().is_relative_to(root):
        parser.error("Private output must be outside the repository")
    reviewer = AcademicReviewer(args.index, root)
    if args.cases:
        cases = json.loads(args.cases.read_text(encoding="utf-8-sig"))
        run_batch(reviewer, cases, args.private_output, include_pinned=not args.candidate_only)
        return
    catalog, _ = load_catalog()
    current = None
    print("Restricted local academic review. /course <name or ID> sets scope. /clear clears it. /quit exits.")
    while True:
        try:
            question = input("\nCourse question > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            continue
        if question == "/quit":
            break
        if question == "/clear":
            current = None
            continue
        try:
            if question.startswith("/course "):
                current = resolve("", question[8:].strip(), catalog)
                print("Course scope:", current)
                continue
            if len(question) > 2000:
                raise ValueError("Use a question of 2000 characters or fewer.")
            course_id = resolve(question, current, catalog)
            language = "ar" if re.search(r"[\u0600-\u06ff]", question) else "en"
            result = reviewer.review(Question.parse(course_id, question, language), include_pinned=not args.candidate_only)
            print(render(result, catalog))
            current = course_id
        except (ValueError, OSError, RuntimeError) as error:
            print(str(error) if isinstance(error, ValueError) else "The local Knowledge runtime could not complete this request.")


if __name__ == "__main__":
    main()
