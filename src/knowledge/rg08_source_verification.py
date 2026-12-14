"""Reproducible read-only RG08 source audit and academic review package."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import unicodedata
import pymupdf
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .rg08_audit import audit_corpus
from .rg08_evidence_validation import validate_evidence
from .rg08_full_index import check

PINNED_INDEX_SHA256 = "5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf"
TITLE_CLASSES = {
    "source_english_title_unverified",
    "project_translation",
    "project_descriptor",
    "project_reviewed_label",
}
OFFICIAL_ARABIC_2024_25 = {
    "0420101": "العلوم العسكرية",
    "0420115": "الاتصال والتواصل باللغة العربية",
    "0420123": "الاتصال والتواصل باللغة الإنجليزية",
    "0420151": "التربية الوطنية",
    "0420171": "مهارات حياتية",
    "0420241": "القيادة والمسؤولية المجتمعية",
    "0420261": "الريادة والابتكار",
    "0420112": "الثقافة الإسلامية",
    "0420134": "الرياضة والصحة",
    "0420142": "الحضارة الانسانية",
    "0420155": "القانون في حياتنا",
    "0420172": "الثقافة الرقمية",
    "0420201": "الإسعافات الأولية",
    "0420253": "التنمية والبيئة",
    "0420341": "أساسيات اللغة الألمانية",
    "0420392": "أساسيات علم النفس",
}


def load_pinned_index(path: Path) -> tuple[dict[str, Any], str]:
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != PINNED_INDEX_SHA256:
        raise ValueError("Index differs from the evaluated RG08 pin")
    index = json.loads(raw)
    summary = check(index)
    if summary.get("chunks") != 486:
        raise ValueError("Unexpected pinned index chunk count")
    return index, digest


def check_private_path(path: Path, root: Path, *, new: bool = False) -> None:
    """Keep reviewer files outside every worktree of this repository."""
    paths = subprocess.check_output(
        ["git", "-C", str(root), "worktree", "list", "--porcelain", "-z"],
    ).decode("utf-8").split("\0")
    roots = [Path(line.removeprefix("worktree ")).resolve()
             for line in paths if line.startswith("worktree ")]
    if any(path.resolve().is_relative_to(tree) for tree in roots):
        raise ValueError("Reviewer artifacts must be outside repository worktrees")
    if new and path.exists():
        raise FileExistsError("Use a new private output file")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def _metadata(root: Path, course_id: str) -> dict[str, Any]:
    path = root / "data" / "knowledge" / "metadata" / f"{course_id}.json"
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
        return value if isinstance(value, dict) else {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}


def _review_state(metadata: dict[str, Any], audit_row: dict[str, Any]) -> tuple[str, str]:
    source = metadata.get("source") or metadata.get("original_source") or {}
    original = metadata.get("original_source") or {}
    source_name = source.get("original_filename") or original.get("filename") or ""
    source_id = source.get("original_course_id") or original.get("original_course_id") or ""
    identity = "matched_course_id" if source_id == audit_row.get("course_id") else "unverified_or_missing"
    return identity, str(source_name)


def _official_plan_comparison(course_id: str, arabic_title: str) -> str:
    official = OFFICIAL_ARABIC_2024_25.get(course_id)
    if official is None:
        if course_id in {"0420001", "0420002"}:
            return "not_listed_in_official_2024_25_ai_plan"
        if course_id.startswith("014"):
            return "different_plan_version_and_technical_course_ids_changed"
        return "not_checked_against_official_2024_25_plan"
    normalize = lambda value: "".join(unicodedata.normalize("NFKC", value).split())
    if normalize(arabic_title) == normalize(official):
        return "exact_id_and_arabic_title_match_2024_25"
    if normalize(arabic_title).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا") == normalize(official).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا"):
        return "same_id_arabic_orthographic_variant_review"
    return "same_id_arabic_title_mismatch_review"


def build_package(root: Path, index: dict[str, Any], index_sha256: str, *,
                  evidence_rows: list[dict[str, Any]] | None = None
                  ) -> tuple[dict[str, Any], list[dict[str, str]]]:
    root = Path(root).resolve()
    source_audit = audit_corpus(root)
    audit_by_id = {row["course_id"]: row for row in source_audit["courses"]}
    discrepancies_by_id: dict[str, list[str]] = defaultdict(list)
    for discrepancy in _read_csv(root / "data" / "knowledge" / "metadata" / "source_discrepancies.csv"):
        if discrepancy.get("course_id") and discrepancy.get("issue"):
            discrepancies_by_id[discrepancy["course_id"]].append(discrepancy["issue"])
    catalog = {row["course_id"]: row for row in _read_csv(root / "data" / "plan" / "courses.csv")}
    names = {row["course_id"]: row for row in _read_csv(root / "data" / "plan" / "course_names_en.csv")}
    chunks_by_course: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for chunk in index["chunks"]:
        chunks_by_course[chunk["course_id"]].append(chunk)

    course_rows: list[dict[str, Any]] = []
    evidence_reasons: Counter[str] = Counter()
    original_hash_courses: dict[str, list[str]] = defaultdict(list)
    original_name_courses: dict[str, list[str]] = defaultdict(list)
    active_hash_courses: dict[str, list[str]] = defaultdict(list)
    total_verified = 0
    exact_page_quote_matches = 0
    valid_active_page_locators = 0
    index_active_pdf_matches = 0
    for course_id, profile in index["course_profiles"].items():
        active_path = (root / str(profile.get("active_pdf") or "")).resolve()
        try:
            active_path.relative_to(root)
            active_bytes = active_path.read_bytes()
            document = pymupdf.open(stream=active_bytes, filetype="pdf")
            if hashlib.sha256(active_bytes).hexdigest() == profile.get("actual_active_pdf_sha256") and document.page_count == profile.get("active_pdf_page_count"):
                index_active_pdf_matches += 1
            document.close()
        except (ValueError, OSError, RuntimeError):
            continue
    for course_id in sorted(catalog):
        catalog_row = catalog[course_id]
        title = names.get(course_id, {})
        metadata = _metadata(root, course_id)
        audit_row = audit_by_id.get(course_id, {})
        source_record = metadata.get("source") or metadata.get("original_source") or {}
        original_record = metadata.get("original_source") or {}
        recorded_source_hash = source_record.get("sha256") or original_record.get("sha256")
        recorded_source_name = source_record.get("original_filename") or source_record.get("filename") or original_record.get("filename")
        if recorded_source_hash:
            original_hash_courses[str(recorded_source_hash)].append(course_id)
        if recorded_source_name:
            original_name_courses[str(recorded_source_name)].append(course_id)
        profile = index["course_profiles"].get(course_id, {})
        active_file = root / str(profile.get("active_pdf") or "")
        if active_file.is_file():
            active_hash_courses[hashlib.sha256(active_file.read_bytes()).hexdigest()].append(course_id)
        verified = 0
        course_reasons: Counter[str] = Counter()
        for chunk in chunks_by_course.get(course_id, []):
            result = validate_evidence(root, index, course_id,
                                        {"chunk_id": chunk["chunk_id"], "quote": chunk.get("text", "")},
                                        index_sha256=index_sha256)
            if result["technical_integrity"] == "verified":
                verified += 1
            if result["active_page_read"]:
                valid_active_page_locators += 1
            if result["full_chunk_on_active_page"]:
                exact_page_quote_matches += 1
            if evidence_rows is not None:
                evidence_rows.append({
                    **result,
                    "evidence_id": chunk["chunk_id"],
                    "index_sha256": index_sha256,
                    "active_source": chunk["source_file"],
                    "active_pdf_sha256": chunk["active_pdf_sha256"],
                    "source_class": chunk["source_class"],
                    "section_allowed": "metadata_section_not_allowed" not in result["reasons"],
                    "content_scope": chunk["content_scope"],
                    "exact_candidate_excerpt": chunk["text"],
                    "publication": "excluded",
                })
            course_reasons.update(result["reasons"])
            evidence_reasons.update(result["reasons"])
        total_verified += verified
        adaptation = metadata.get("project_adaptation") or {}
        source, original = (metadata.get("source") or {}, metadata.get("original_source") or {})
        source_type = source.get("source_type") or original.get("source_type") or "not_recorded"
        source_hash = source.get("sha256") or original.get("sha256")
        auth = "unverified"
        authorization = metadata.get("source_use_authorization")
        if isinstance(authorization, dict) and authorization.get("approved") is True:
            auth = "record_present_requires_release_owner_check"
        class_name = title.get("name_en_classification") or "unclassified"
        title_source_state = {
            "source_english_title_unverified": "source_english_label_authorship_unverified",
            "project_translation": "project_translation_independent_review_pending",
            "project_descriptor": "project_descriptor_title_identity_review_pending",
            "project_reviewed_label": "project_label_provenance_review_pending",
        }.get(class_name, "classification_missing")
        translation_state = {
            "source_english_title_unverified": "source_title_authorship_and_wording_unverified",
            "project_translation": "independent_translation_review_pending",
            "project_descriptor": "title_identity_and_translation_review_pending",
            "project_reviewed_label": "label_provenance_and_translation_review_pending",
        }.get(class_name, "classification_missing")
        source_identity, source_filename = _review_state(metadata, audit_row)
        course_rows.append({
            "course_id": course_id,
            "course_name_ar": catalog_row.get("name_ar", ""),
            "name_en": title.get("name_en", ""),
            "name_en_classification": class_name,
            "project_plan_year": "2023/2024",
            "english_title_provenance_status": title_source_state,
            "translation_accuracy_status": translation_state,
            "english_title_independent_decision": "pending",
            "source_course_id": str(source.get("original_course_id") or original.get("original_course_id") or ""),
            "source_course_identity_status": source_identity,
            "source_document_type": str(source_type),
            "source_document_filename": str(source_filename),
            "source_plan_year": str(source.get("source_study_plan_as_printed") or original.get("year") or original.get("plan_year") or "not_recorded"),
            "source_document_version_status": "recorded_but_not_independently_authenticated" if (source.get("source_study_plan_as_printed") or original.get("year") or original.get("plan_year")) else "not_recorded",
            "source_document_hash_recorded": "yes" if source_hash else "no",
            "source_authentication": "unverified_university_authorship_or_original_not_independently_authenticated",
            "source_use_authorization": auth,
            "active_project_pdf": f"data/knowledge/raw/{course_id}.pdf" if (root / "data/knowledge/raw" / f"{course_id}.pdf").is_file() else "missing",
            "active_pdf_integrity": str(audit_row.get("pdf_hash_status") or "unknown"),
            "technical_evidence_chunks": str(len(chunks_by_course.get(course_id, []))),
            "technical_evidence_chunks_verified": str(verified),
            "technical_evidence_blockers": ";".join(sorted(course_reasons)) or "none",
            "retrieval_sections_allowed": ";".join(audit_row.get("section_flags_enabled") or []),
            "project_content_review": str(metadata.get("review_status") or "not_recorded"),
            "known_discrepancies": ";".join(sorted(set(discrepancies_by_id.get(course_id, [])))) or "none_recorded",
            "independent_academic_review": "pending",
            "official_2024_25_comparison": _official_plan_comparison(course_id, catalog_row.get("name_ar", "")),
            "reviewer_decision": "",
            "reviewer_name": "",
            "review_date": "",
            "review_notes": "",
        })

    summary = {
        "schema_version": "am51_rg08_source_review_v1",
        "scope": "internal technical source audit; no academic/source-use/release approval",
        "index_sha256": index_sha256,
        "index_course_count": len(index["course_profiles"]),
        "index_chunk_count": len(index["chunks"]),
        "catalog_course_count": len(catalog),
        "english_title_count": len(names),
        "english_title_classification_counts": dict(Counter(row["name_en_classification"] for row in names.values())),
        "official_2024_25_crosscheck_counts": dict(Counter(row["official_2024_25_comparison"] for row in course_rows)),
        "active_pdf_integrity_counts": dict(Counter(row["active_pdf_integrity"] for row in course_rows)),
        "source_course_identity_counts": dict(Counter(row["source_course_identity_status"] for row in course_rows)),
        "source_authorization": "unverified_for_public_release",
        "academic_release_approval": "none_claimed",
        "candidate_chunks": len(index["chunks"]),
        "chunk_source_class_counts": dict(Counter(chunk.get("source_class", "missing") for chunk in index["chunks"])),
        "chunks_claiming_official_university_document": sum(chunk.get("official_university_document") is True for chunk in index["chunks"]),
        "original_source_page_mapping_verified": sum(chunk.get("provenance_is_original_page_exact") is True for chunk in index["chunks"]),
        "original_source_page_mapping_unverified": sum(chunk.get("provenance_is_original_page_exact") is not True for chunk in index["chunks"]),
        "index_active_pdfs_hash_and_page_count_match": index_active_pdf_matches,
        "structural_index_check": check(index),
        "active_page_locators_in_range": valid_active_page_locators,
        "full_chunk_text_found_on_active_page": exact_page_quote_matches,
        "duplicate_original_source_hash_groups": [sorted(ids) for ids in original_hash_courses.values() if len(ids) > 1],
        "duplicate_original_source_filename_groups": [sorted(ids) for ids in original_name_courses.values() if len(ids) > 1],
        "duplicate_active_pdf_hash_groups": [sorted(ids) for ids in active_hash_courses.values() if len(ids) > 1],
        "candidate_chunks_technically_verified": total_verified,
        "candidate_chunks_blocked": len(index["chunks"]) - total_verified,
        "candidate_blocker_counts": dict(sorted(evidence_reasons.items())),
        "audit_corpus_counts": {k: source_audit[k] for k in ("catalog_total", "metadata_records", "active_pdf_hashes_match", "approved_for_index", "blocked")},
        "courses": [{
            "course_id": row["course_id"],
            "active_pdf_integrity": row["active_pdf_integrity"],
            "chunk_count": int(row["technical_evidence_chunks"]),
            "verified_chunk_count": int(row["technical_evidence_chunks_verified"]),
            "blockers": row["technical_evidence_blockers"].split(";") if row["technical_evidence_blockers"] != "none" else [],
            "source_authorization": row["source_use_authorization"],
            "english_title_classification": row["name_en_classification"],
            "english_title_review": row["english_title_independent_decision"],
            "independent_academic_review": "pending",
            "source_authentication": row["source_authentication"],
            "release_approval": "pending",
            "student_publication": "excluded",
        } for row in course_rows],
    }
    return summary, course_rows


def write_package(summary: dict[str, Any], rows: list[dict[str, str]], out_dir: Path) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "rg08_source_integrity_summary.json").write_text(
        json.dumps(summary, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    if rows:
        with (out_dir / "am51_english_title_review_matrix.csv").open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--private-inventory", type=Path,
                        help="New external JSON file for the restricted reviewer inventory")
    args = parser.parse_args()
    private = args.private_inventory.resolve() if args.private_inventory else None
    if private is not None:
        check_private_path(private, args.root, new=True)
        check_private_path(args.out, args.root)
    index, digest = load_pinned_index(args.index)
    evidence_rows = [] if private is not None else None
    summary, rows = build_package(args.root, index, digest, evidence_rows=evidence_rows)
    write_package(summary, rows, args.out)
    if private is not None:
        with private.open("x", encoding="utf-8") as target:
            json.dump({
                "schema_version": "am51_private_acceptance_v1",
                "index_sha256": digest,
                "courses": [{
                    **row,
                    "access_evidence": "local_project_copy_present",
                    "internal_processing_permission": "rights_scope_unverified",
                    "evaluation_permission": "rights_scope_unverified",
                    "excerpt_display_permission": "pending",
                    "public_redistribution_permission": "pending",
                    "public_link_permission": "pending",
                    "academic_year_applicability": "independent_review_pending",
                    "release_approval": "pending",
                    "student_publication": "excluded",
                } for row in rows],
                "evidence": evidence_rows,
                "source_id_by_chunk": {},
                "source_records": {},
                "approved_public_sources": 0,
                "student_facing": False,
            }, target, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "courses"}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
