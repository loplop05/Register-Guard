"""Report source dispositions or preflight a versioned project PDF for review."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

import pymupdf

from src.knowledge import rg08_project_information as project
from src.knowledge import rg08_project_kb as kb
from src.knowledge.academic_request import AcademicOperation


_OPERATIONS = (
    ("descriptions", AcademicOperation.OVERVIEW, "Course description", "وصف المقرر", "احكيلي نبذة عن المادة"),
    ("topics", AcademicOperation.TOPICS, "Course topics", "ما مواضيع المقرر؟", "شو المواضيع اللي بتغطيها المادة؟"),
    ("objectives", AcademicOperation.OUTCOMES, "Course objectives", "ما أهداف المقرر؟", "شو أهداف المادة؟"),
    ("outcomes", AcademicOperation.OUTCOMES, "Learning outcomes", "ما مخرجات التعلم؟", "شو مخرجات التعلم للمادة؟"),
    ("skills", AcademicOperation.OUTCOMES, "What skills will I gain?", "ما المهارات التي أكتسبها في المقرر؟",
     "شو المهارات اللي بكتسبها؟"),
    ("practical", AcademicOperation.OVERVIEW, "Practical activities", "ما الأنشطة العملية؟", "شو الأنشطة العملية بالمادة؟"),
    ("weekly", AcademicOperation.TOPICS, "Weekly topics", "ما الموضوعات الأسبوعية؟", "شو مواضيع كل أسبوع؟"),
    ("resources", AcademicOperation.OVERVIEW, "Course textbooks", "ما كتاب المقرر؟", "شو كتاب المادة؟"),
)


def inventory(root: Path, reference_dir: Path | None = None, *, reference_version=1) -> list[dict]:
    policy = kb.read_json(root / project.POLICY)
    baseline = kb.read_json(root / kb.BASELINE)
    report, rows = kb.scan(root, baseline)
    reference_index = project.build(root, reference_dir, reference_version=reference_version) if reference_dir else {}
    reference_manifest = kb.read_json(root / project.reference_notes.manifest_path(reference_version))["courses"] if reference_dir else {}
    historical = root / "data/knowledge/evaluation/rg08_source_owner_actions.csv"
    with historical.open(encoding="utf-8-sig", newline="") as source:
        originals = {row["course_id"]: row["original_available_in_inventory"] for row in csv.DictReader(source)}
    results = []
    for profile in report["courses"]:
        course = profile["course_id"]
        metadata = kb.read_json(root / "data/knowledge/metadata" / f"{course}.json")
        chunks = [chunk for chunk in rows if chunk["course_id"] == course]
        reasons = Counter(project._admission(chunk, metadata, policy["course_holds"]) for chunk in chunks)
        historical_id = profile.get("recorded_original_course_id") or ""
        review = f"data/knowledge/metadata/alignment_reviews/{course}.md"
        if profile["status"] != "candidate_content":
            status = "LIMITED_CONTENT" if profile["status"].startswith(("profile_only", "limited")) else "SOURCE_MISSING"
            owner = "Curriculum source owner"
            action = "Supply course-specific educational content and a reviewed provenance record."
        elif course == "0114150":
            status, owner, action = "EXISTING_LOCAL_PILOT", "Pilot decision custodian", "Preserve its separate original-bound decision."
        elif reasons[None]:
            status, owner, action = "PROJECT_INFORMATION_ELIGIBLE", "Knowledge", "Retain the current fingerprint and its educational section anchors."
        elif course in policy["course_holds"]:
            status, owner = "AUTHORIZATION_BLOCKED", "Source owner and academic reviewer"
            action = policy["course_holds"][course] + ". Record a source-bound disposition covering identity, sections and local informational use, or provide an independently authorized replacement."
        elif historical_id and historical_id.zfill(7) == course:
            status, owner = "AUTHORIZATION_BLOCKED", "Academic reviewer"
            action = "The leading-zero normalization is documented. Complete the alignment record's pending source review and record the allowed informational sections."
        else:
            status, owner = "SOURCE_IDENTITY_BLOCKED", "Curriculum records owner and academic reviewer"
            if historical_id:
                action = f"Provide authoritative evidence that {historical_id} maps to {course}, or supply a current independent source. Record its version and permitted sections."
            else:
                action = f"Supply an authoritative source identifying {course} and resolve the provenance or classification conflict in the alignment record."
        original_status = status
        reference = reference_manifest.get(course, {})
        notes = [chunk for chunk in reference_index.get("chunks", [])
                 if chunk["course_id"] == course and "reference_page" in chunk]
        if notes:
            local_original = reference.get("source_kind") in {"owner_supplied_original", "owner_associated_project"}
            status = "OWNER_BOUND_PROJECT_NOTES" if local_original else "PUBLISHER_BOUND_PROJECT_NOTES"
            action = ("Use the exact bound edition through the project study notes. "
                      "Historical adaptation and official-publication conditions remain open. " + action)
        results.append({
            "course_id": course,
            "name_en": profile.get("course_name_en", ""),
            "name_ar": profile.get("course_name_ar", ""),
            "historical_id": historical_id,
            "historical_original_in_previous_inventory": originals.get(course, ""),
            "project_pdf_sha256": profile.get("actual_active_pdf_sha256", ""),
            "candidate_sections": "|".join(sorted({chunk["section_id"] for chunk in chunks})),
            "admitted_chunks": reasons[None],
            "status": status,
            "historical_adaptation_status": original_status,
            "publisher_reference_url": reference.get("url", ""),
            "publisher_reference_sha256": reference.get("sha256", ""),
            "publisher_reference_version": reference.get("version", ""),
            "reference_source_kind": reference.get("source_kind", "publisher") if reference else "",
            "printed_reference_id": reference.get("printed_course_id", course) if reference else "",
            "local_disposition": reference.get("decision") or reference.get("visual_identity", {}).get("decision", ""),
            "verified_note_chunks": len(notes),
            "record": review if (root / review).is_file() else f"data/knowledge/metadata/{course}.json",
            "responsible_role": owner,
            "required_action": action,
        })
    return results


def preflight(pdf: Path, metadata: dict, anchors: dict, canonical: dict, holds: dict) -> dict:
    """Check a supplied version without activating or granting rights to it."""
    raw = pdf.read_bytes()
    fingerprint = hashlib.sha256(raw).hexdigest()
    record, failures = kb.normalize_metadata(metadata, canonical, fingerprint)
    if failures:
        raise ValueError(", ".join(failures))
    with pymupdf.open(stream=raw, filetype="pdf") as document:
        if document.needs_pass or not len(document):
            raise ValueError("The project PDF must be readable without a password.")
        blocks = [[block[4] for block in page.get_text("blocks", sort=False) if block[6] == 0]
                  for page in document]
    pages = ["".join(page) for page in blocks]
    course = canonical["course_id"]
    if not re.search(rf"(?<!\d){course}(?!\d)", pages[0]):
        raise ValueError("The canonical course ID is absent from the first page.")
    rows, details = kb.extract_candidates(record, pages, section_map=anchors, page_blocks=blocks)
    reasons = Counter(project._admission(chunk, metadata, holds) or "structurally_admissible" for chunk in rows)
    return {"course_id": course, "project_pdf_sha256": fingerprint,
            "sections": sorted({row["section_id"] for row in rows}),
            "bytes_and_anchors_checked": True, "authority_verified": False,
            "candidate_chunks": len(rows), "admission_checks": dict(reasons),
            "encoding_issue_lines": details["encoding_issue_lines"]}


def operation_inventory(root: Path, reference_dir: Path | None = None, *, reference_version=1) -> list[dict]:
    """Count extractive availability, independently of website and quality judgments."""
    index = project.build(root, reference_dir, reference_version=reference_version)
    results = []
    for course, profile in sorted(index["profiles"].items()):
        chunks = project.course_chunks(root, index, course, reference_dir=reference_dir)
        exclusions = "|".join(index["course_exclusions"].get(course, []))
        if course == "0114150":
            status = "EXISTING_LOCAL_PILOT"
        elif course in index.get("reference_bindings", {}):
            status = ("OWNER_BOUND_PROJECT_NOTES" if any(c.get("reference_origin") in {"owner_supplied_original", "owner_associated_project"} for c in chunks)
                      else "PUBLISHER_BOUND_PROJECT_NOTES")
        elif chunks:
            status = "PROJECT_INFORMATION_ELIGIBLE"
        elif profile["status"] == "candidate_content":
            status = "PROJECT_CONTENT_HELD"
        else:
            status = "LIMITED" if profile["status"] in {"profile_only", "limited_no_content"} else "SOURCE_MISSING"
        counts = {}
        for name, operation, *questions in _OPERATIONS:
            for language, question in zip(("en", "ar", "ar_JO"), questions):
                lines = project.answer(chunks, question, operation, language != "en")
                counts[f"{name}_{language}_extracts"] = len(lines)
        results.append({"course_id": course, "status": status, "verified_project_chunks": len(chunks),
                        "reason": exclusions, **counts})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--course")
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--metadata", type=Path)
    parser.add_argument("--anchors", type=Path)
    parser.add_argument("--operations", action="store_true", help="Count verified extracts by course, operation and prompt language.")
    parser.add_argument("--publisher-references", type=Path)
    parser.add_argument("--reference-version", type=int, choices=(1, 2, 3, 4), default=1)
    args = parser.parse_args()
    root = args.root.resolve()
    inputs = (args.course, args.pdf, args.metadata, args.anchors)
    if any(inputs):
        if not all(inputs):
            parser.error("Pass --course, --pdf, --metadata and --anchors together.")
        with (root / "data/plan/courses.csv").open(encoding="utf-8-sig", newline="") as source:
            canonical = next((row for row in csv.DictReader(source) if row["course_id"] == args.course), None)
        if not canonical:
            parser.error("Select an exact canonical Catalog course ID.")
        holds = kb.read_json(root / project.POLICY)["course_holds"]
        print(json.dumps(preflight(args.pdf, kb.read_json(args.metadata), kb.read_json(args.anchors),
                                   canonical, holds), indent=2))
        return
    reference_dir = args.publisher_references.resolve() if args.publisher_references else None
    rows = (operation_inventory if args.operations else inventory)(
        root, reference_dir, reference_version=args.reference_version)
    sys.stdout.reconfigure(encoding="utf-8")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
