"""Build per-course next actions without approving source identity or display."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

from .rg08_source_verification import check_private_path


ACTIONS = {
    "metadata_active_pdf_hash_mismatch": "Provide the adaptation matching the recorded fingerprint or approve the exact replacement with provenance.",
    "metadata_root_pdf_hash_mismatch": "Reconcile the metadata root digest with the authoritative original or adaptation.",
    "source_course_identity_unverified": "Provide the original's printed course identity and an authoritative mapping to this catalog ID.",
    "recorded_original_course_mismatch": "Reconcile the recorded historical ID against the original and authoritative course mapping.",
    "original_source_course_conflict": "Resolve conflicting original course IDs with an authoritative mapping.",
    "content_scope_not_independently_mappable": "Provide authoritative section-level correspondence and original page ranges.",
    "metadata_section_not_allowed": "Obtain a source-owner section decision and locator evidence before changing retrieval eligibility.",
    "metadata_section_ambiguous": "Provide one unambiguous section binding with its verified locator.",
}


def source_actions(audit: dict, metadata_dir: Path, local_pilots: set[str]) -> tuple[list[dict], list[dict]]:
    entries = audit["chunks"]
    reports = []
    review = []
    for course_id, profile in sorted(audit["courses"].items()):
        metadata = json.loads((metadata_dir / f"{course_id}.json").read_bytes())
        source = metadata.get("source") or {}
        original = metadata.get("original_source") or {}
        adaptation = metadata.get("project_adaptation") or {}
        verified = [row for row in entries if row["course_id"] == course_id
                    and row["technical_integrity"] == "verified"]
        original_available = any(row["course_id"] == course_id and
                                 row["original_observation"] == "matches_inventory_pin" for row in entries)
        original_id = source.get("original_course_id") or original.get("original_course_id") or ""
        original_pin = source.get("sha256") or original.get("sha256") or ""
        actions = [ACTIONS.get(reason, f"Resolve technical failure {reason} against the authoritative source.")
                   for reason in sorted(profile["reasons"])]
        if profile["profile"] == "profile_only":
            actions = ["Preserve limited-profile behavior; supply a complete authoritative syllabus before adding content."]
        else:
            if not original_available:
                requirement = (
                    "Supply the original document matching the recorded fingerprint or a reviewed replacement."
                    if original_pin else
                    "Supply the authoritative original with printed identity, version, and a recorded fingerprint."
                )
                actions.insert(0, requirement)
            if course_id not in local_pilots:
                actions.append("Obtain a genuine local-display decision bound to the evaluated index, source, sections, pages and audience.")
        reports.append({
            "course_id": course_id, "profile": profile["profile"], "recorded_original_id": original_id,
            "recorded_original_sha256": original_pin, "recorded_adaptation_sha256": adaptation.get("active_pdf_sha256", ""),
            "original_available_in_inventory": original_available, "verified_chunks": len(verified),
            "technical_rejections": "|".join(sorted(profile["reasons"])),
            "owner_next_action": " ".join(actions) or "Preserve the existing local-only decision.",
        })
        if verified and course_id not in local_pilots:
            review.append({
                "course_id": course_id, "status": "decision_required", "index_sha256": audit["index_sha256"],
                "original_sha256": original_pin, "active_pdf_sha256": adaptation.get("active_pdf_sha256"),
                "technical_candidate_locators": [
                    {key: row[key] for key in ("chunk_id", "section_id", "active_pdf_page")} for row in verified
                ],
                "required_decision": ["authorized reviewer and decision reference", "valid dates and audience",
                                      "permitted section IDs and verified original pages",
                                      "exact original and adaptation fingerprints", "evaluated index and selector pins"],
            })
    return reports, review


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--private-review", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--verified-local-pilot", action="append", default=[])
    args = parser.parse_args()
    check_private_path(args.private_review, args.root, new=True)
    audit = json.loads(args.audit.read_bytes())
    if len(audit["courses"]) != 61 or len(audit["chunks"]) != audit["structure"]["chunks"]:
        parser.error("Use the complete bound audit")
    rows, review = source_actions(audit, args.root / "data/knowledge/metadata", set(args.verified_local_pilot))
    with args.private_review.open("x", encoding="utf-8") as out:
        json.dump({"purpose": "review_only", "entries": review}, out, indent=2)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
