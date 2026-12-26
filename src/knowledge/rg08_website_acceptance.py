"""Build a 61-course acceptance matrix from technical and browser observations."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from src.knowledge.rg08_api import INDEX_SHA256

OPERATIONS = (
    "descriptions", "objectives", "topics", "outcomes", "knowledge_and_skills",
    "documented_concepts", "focused", "compound", "follow_up", "prerequisites", "credits",
)
LANGUAGES = ("en", "ar", "ar-JO")


def observed_status(course_id: str, observation: dict | None) -> str:
    if observation is None:
        return "NOT_RUN"
    if observation.get("error") or observation.get("reply") is not True:
        return "BROWSER_OR_TRANSPORT_FAILURE"
    if observation.get("academic") or set(observation.get("ids", [])) - {course_id}:
        return "REVIEW_UNEXPECTED_DISPLAY_OR_ID"
    if observation.get("starting"):
        return "RETRY_STARTUP"
    if observation.get("limited"):
        return "LIMITED_PROFILE_ABSTENTION"
    if observation.get("safety"):
        return "CONTENT_WITHHELD_OR_ABSTAINED"
    return "REVIEW_UNCLASSIFIED_REPLY"


def build_matrix(audit: dict, observations: list[dict]) -> list[dict]:
    courses = audit["courses"]
    if len(courses) != 61 or audit["index_sha256"] != INDEX_SHA256:
        raise ValueError("Expected an audit of all 61 evaluated profiles")
    probes = {}
    for row in observations:
        cid, operation, language = (row[key] for key in ("course_id", "operation", "language"))
        if cid not in courses or operation not in OPERATIONS or language not in LANGUAGES:
            raise ValueError("Unexpected course or operation in website observations")
        key = cid, operation, language
        if key in probes:
            raise ValueError("Record retries separately before building the matrix")
        probes[key] = row

    result = []
    for cid, record in sorted(courses.items()):
        chunks = record["verified_sections"]
        result.append({
            "course_id": cid, "profile": record["profile"],
            "verified_chunks": sum(chunks.values()), "total_chunks": record["chunks"],
            "verified_sections": "|".join(sorted(chunks)), "technical_rejections": "|".join(sorted(record["reasons"])),
            **{f"{operation}_{lang}": observed_status(cid, probes.get((cid, operation, lang)))
               for operation in OPERATIONS for lang in LANGUAGES},
        })
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--browser-observations", required=True, type=Path)
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text(encoding="utf-8-sig"))
    probes = [json.loads(line) for line in args.browser_observations.read_text(encoding="utf-8-sig").splitlines() if line]
    rows = build_matrix(audit, probes)
    import sys
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
