"""Check the real Advisor service and response schema against a verified local projection.

This is an in-process integration matrix. HTTP authorization, rate limits and
browser behavior are exercised separately against the running application.
"""
from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path
from time import perf_counter

from scripts.audit_rg08_project_sources import _OPERATIONS
from src.api.advisor_runtime import ask_with_presentation, conversations
from src.api.schemas import AdvisorMessageResponse
from src.knowledge import rg08_project_information as project
from src.knowledge.rg08_source_verification import check_private_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projection", required=True, type=Path)
    parser.add_argument("--references", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    check_private_path(args.output, root, new=True)
    os.environ["RG_ADVISOR_MESSAGING"] = "local"
    os.environ["RG08_INDEX_VERSION"] = "evaluated"
    os.environ["RG08_PROJECT_INFORMATION_INDEX"] = str(args.projection.resolve())
    os.environ["RG08_PROJECT_REFERENCE_DIR"] = str(args.references.resolve())
    projection = project.configured_projection(root)
    if projection is None:
        raise ValueError("Projection or reference fingerprints could not be verified.")
    with args.output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["course_id", "operation", "language", "expected_extracts", "status", "seconds"])
        for cid, profile in sorted(projection["profiles"].items()):
            chunks = project.course_chunks(root, projection, cid)
            for name, operation, *questions in _OPERATIONS:
                for language, question in zip(("en", "ar", "ar-JO"), questions):
                    prompt = f"{question} ({cid})"
                    expected = project.answer(chunks, prompt, operation, language != "en")
                    if cid == "0114150":
                        status = "SEPARATE_PILOT"
                    elif not chunks:
                        status = "LIMITED_PROFILE" if profile["status"] != "candidate_content" else "SOURCE_HOLD"
                    elif not expected:
                        status = "SECTION_NOT_AVAILABLE"
                    else:
                        started = perf_counter()
                        conversation = None
                        try:
                            conversation, reply = ask_with_presentation(
                                prompt, None, owner="operation-matrix", presentation_mode="local_pilot",
                            )
                            response = AdvisorMessageResponse(
                                conversation_id=conversation, kind=reply.kind, text=reply.text,
                                academic=reply.presentation.academic if reply.presentation else None,
                                approved_sources=reply.presentation.approved_sources if reply.presentation else None,
                            )
                            actual = [line for line in response.text.splitlines() if line.startswith("- ") and (
                                "[Project KB," in line or "[RegisterGuard study note," in line
                                or "[معرفة المشروع،" in line or "[ملخص المشروع،" in line)]
                            status = ("PASS" if actual == expected and response.kind == "answer"
                                      and response.academic is None and response.approved_sources is None else "FAIL")
                        except Exception:
                            status = "ERROR"
                        finally:
                            if conversation:
                                conversations.reset(conversation, "operation-matrix")
                        writer.writerow([cid, name, language, len(expected), status, round(perf_counter() - started, 4)])
                        continue
                    writer.writerow([cid, name, language, len(expected), status, ""])
            stream.flush()


if __name__ == "__main__":
    main()
