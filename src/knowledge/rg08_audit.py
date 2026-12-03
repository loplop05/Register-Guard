"""Read-only RG-08 corpus audit and gating policy.

No metadata is modified; an approval requires separate human review.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
from pathlib import Path

COURSE_ID = re.compile(r"^\d{7}$")
SHA256 = re.compile(r"^[a-f0-9]{64}$")
ALLOWED_SECTIONS = {"02", "03", "04", "06", "07"}
PROTECTED_SECTIONS = {"01", "05", "08"}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _valid_hash(value: object) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def _source_is_generated(source: dict) -> bool:
    t = str(source.get("source_type") or "").lower()
    return any(k in t for k in (
        "generated", "no_official", "instructor_defined", "no_university",
        "no_source", "no_syllabus", "project_authored", "student_user_only",
    )) or not _valid_hash(source.get("sha256"))


def validate_one(meta: dict, pdf: Path, catalog: dict, prerequisites: dict, rules: dict) -> dict:
    """Return detailed audit row. Fail closed for any uncertain condition."""
    # Read legacy course_id for reporting, but never approve legacy metadata implicitly.
    cid = str(meta.get("canonical_course_id") or meta.get("course_id") or "")
    problems = []
    def require(ok: bool, code: str) -> None:
        if not ok:
            problems.append(code)
    row = catalog.get(cid)
    require(bool(COURSE_ID.fullmatch(cid)), "bad_course_id")
    require(not (meta.get("canonical_course_id") and meta.get("course_id")
                 and meta["canonical_course_id"] != meta["course_id"]),
            "conflicting_metadata_course_ids")
    # Old schemas contain course_id or canonical_course_name_ar / active_document
    # instead of the current normalized keys. Do not silently migrate them into
    # an indexable approval. Display sensible diagnostics and preserve their data.
    legacy_schema = any(k not in meta for k in (
        "canonical_course_id", "course_name_ar", "catalog_category",
        "credit_hours", "canonical_plan", "project_adaptation",
        "rag_sections", "prerequisite_alignment", "core_rules_only",
    )) or any(not isinstance(s, dict)
             or "section_id" not in s or "retrieval_allowed" not in s
             for s in (meta.get("rag_sections") or []))
    if legacy_schema:
        problems.append("legacy_metadata_schema_needs_review")
    require(row is not None, "not_in_canonical_catalog")
    if row:
        require((meta.get("course_name_ar") or meta.get("canonical_course_name_ar"))
                == row.get("name_ar"), "catalog_name_mismatch")
        require((meta.get("catalog_category") or meta.get("canonical_course_category")
                 or meta.get("course_category")) == row.get("category"),
                "catalog_category_mismatch")
        credits = meta.get("credit_hours") if "credit_hours" in meta else meta.get("credits")
        require(str(credits) == row.get("credits"), "catalog_credits_mismatch")
        require(row.get("prerequisite_coverage_complete", "false").lower() == "true", "prerequisite_coverage_incomplete")
    require((meta.get("canonical_plan") or meta.get("canonical_study_plan"))
            == "2023/2024", "plan_mismatch")
    actual_edges = sorted(prerequisites.get(cid, []))
    pa = meta.get("prerequisite_alignment") or {}
    core = meta.get("core_rules_only") or {}
    require(sorted(pa.get("canonical_required_course_ids") or []) == actual_edges, "prerequisite_mismatch")
    require(sorted(core.get("direct_prerequisite_course_ids") or []) == actual_edges, "core_only_prerequisite_mismatch")
    cconditions = rules.get("credit_and_approval_conditions") or {}
    if cid in cconditions.get("course_ids", []):
        require(core.get("minimum_completed_passed_credit_hours") == cconditions.get("minimum_completed_passed_credit_hours"), "credit_gate_mismatch")
        require(core.get("department_approval_required") is cconditions.get("department_approval_required"), "approval_gate_mismatch")
    special = (rules.get("course_specific_registration_conditions") or {}).get(cid)
    if special and special.get("condition") == "last_semester_only":
        require("last_semester_only" in core.get("course_specific_special_rules", []), "last_semester_gate_mismatch")

    adaptation = meta.get("project_adaptation") or {}
    requested_hash = adaptation.get("active_pdf_sha256")
    actual_hash = hashlib.sha256(pdf.read_bytes()).hexdigest() if pdf.is_file() else None
    if not pdf.is_file():
        pdf_hash_status = "missing_pdf"
        problems.append("active_pdf_missing")
    elif not _valid_hash(requested_hash):
        pdf_hash_status = "unrecorded_legacy_or_missing"
        problems.append("active_pdf_hash_not_recorded")
    elif actual_hash != requested_hash:
        pdf_hash_status = "recorded_mismatch"
        problems.append("active_pdf_hash_mismatch")
    else:
        pdf_hash_status = "match"
    pdf_hash_match = pdf_hash_status == "match"
    root_hash = meta.get("pdf_sha256")
    if root_hash is None:
        problems.append("root_pdf_hash_not_recorded")
    elif root_hash != actual_hash:
        problems.append("root_pdf_hash_mismatch")
    require(adaptation.get("not_official_syllabus") is True, "missing_unofficial_label")
    source = meta.get("source") or meta.get("original_source") or {}
    original = meta.get("original_source") or {}
    generated = _source_is_generated(source)
    require(bool(str(source.get("original_filename") or "").strip()) or generated, "missing_source_filename")
    if original.get("sha256") and source.get("sha256"):
        require(original.get("sha256") == source.get("sha256"), "source_hash_mismatch")
    original_code = source.get("original_course_id")
    source_alignment = meta.get("source_alignment") or {}
    is_different_id = bool(original_code and original_code != cid)
    if is_different_id:
        require(source_alignment.get("source_to_catalog_equivalence_established") is True, "source_course_identity_unverified")
    elif not original_code:
        # Human must explicitly approve source -> canonical mapping, even when code is unprinted.
        require(source_alignment.get("source_to_catalog_equivalence_established") is True, "source_course_identity_unverified")

    sections = meta.get("rag_sections") or []
    ids = [str(s.get("section_id")) for s in sections]
    if not sections or ids != [f"{i:02d}" for i in range(1, 9)]:
        problems.append("invalid_section_manifest")
    allowed = [s for s in sections if s.get("retrieval_allowed") is True]
    require(not any(str(s.get("section_id")) in PROTECTED_SECTIONS for s in allowed), "protected_section_retrieval_enabled")
    require(not any(str(s.get("section_id")) not in ALLOWED_SECTIONS for s in allowed), "unexpected_section_retrieval_enabled")
    for s in allowed:
        require((s.get("original_source_sha256") or source.get("sha256")) == source.get("sha256"), "section_source_hash_inconsistent")
        require(bool(s.get("source_pages") or s.get("source_line_ranges")), "missing_original_source_locator")
    approval = meta.get("review_approval") or {}
    has_human_signoff = (approval.get("approved") is True and bool(str(approval.get("reviewer") or "").strip()) and bool(str(approval.get("approved_at") or "").strip()) and bool(str(approval.get("note") or "").strip()))
    review_reasons = list(dict.fromkeys(problems))
    approval_state = adaptation.get("ingestion_approved") is True and meta.get("ingestion_approved") is True
    eligible = (not review_reasons and not generated and has_human_signoff and approval_state and bool(allowed))
    if generated:
        review_reasons.append("no_verified_original_syllabus")
    if not has_human_signoff:
        review_reasons.append("human_approval_missing")
    if not approval_state:
        review_reasons.append("ingestion_disabled")
    if not allowed:
        review_reasons.append("no_retrieval_sections_allowed")
    return {
        "course_id": cid, "source_type": source.get("source_type"),
        "original_course_id": original_code,
        "source_year": source.get("source_study_plan_as_printed"),
        "generated_or_missing_source": generated, "active_pdf_sha256": requested_hash,
        "actual_pdf_sha256": actual_hash,
        "pdf_hash_status": pdf_hash_status,
        "legacy_metadata_schema": legacy_schema,
        "active_pdf_hash_match": bool(pdf_hash_match),
        "section_flags_enabled": [str(s.get("section_id")) for s in allowed],
        "original_source_sha256": source.get("sha256"),
        "original_filename": source.get("original_filename"),
        "review_status": meta.get("review_status"),
        "reviewer": approval.get("reviewer"),
        "review_approved_at": approval.get("approved_at"),
        "license_review": approval.get("license_review", "not_documented"),
        "active_pdf_pages": adaptation.get("active_pdf_page_count"),
        "prerequisites_from_core": actual_edges,
        "approved_for_index": eligible,
        "problems": list(dict.fromkeys(review_reasons)),
    }


def audit_corpus(root: Path) -> dict:
    """Audit all canonical courses against branch-local data/plan/ without writes."""
    root = Path(root)
    catalog_rows = _read_csv(root / "data/plan/courses.csv")
    catalog = {r["course_id"]: r for r in catalog_rows}
    if len(catalog) != len(catalog_rows):
        raise ValueError("Duplicate course IDs in catalog")
    prerequisites: dict[str, list[str]] = {}
    for r in _read_csv(root / "data/plan/prerequisites.csv"):
        prerequisites.setdefault(r["course_id"], []).append(r["required_course_id"])
    rules = json.loads((root / "data/plan/academic_rules.json").read_text(encoding="utf-8-sig"))
    rows = []
    for cid in sorted(catalog):
        meta_path = root / "data/knowledge/metadata" / (cid + ".json")
        if not meta_path.is_file():
            rows.append({"course_id":cid,"approved_for_index": False, "problems":["metadata_missing"]})
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
            if (meta.get("canonical_course_id") or meta.get("course_id")) != cid:
                raise ValueError("metadata_id_filename_mismatch")
            rows.append(validate_one(meta, root / "data/knowledge/raw" / (cid + ".pdf"), catalog, prerequisites, rules))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            rows.append({"course_id":cid,"approved_for_index":False,"problems":[f"invalid_metadata:{exc}"]})
    return {
        "catalog_total":len(catalog),
        "metadata_records":sum("metadata_missing" not in r["problems"] for r in rows),
        "active_pdf_hashes_match":sum(bool(r.get("active_pdf_hash_match")) for r in rows),
        "approved_for_index":sum(r["approved_for_index"] for r in rows),
        "blocked":sum(not r["approved_for_index"] for r in rows),
        "courses":rows
    }


def write_audit_files(report:dict,*,json_out:Path|None=None,manifest_out:Path|None=None,discrepancies_out:Path|None=None) -> None:
    """Emit the project manifest/discrepancy tables from read-only audit results.

    Audit outputs are not approvals. Caller chooses paths; no implicit Git writes.
    """
    if json_out:
        json_out.parent.mkdir(parents=True,exist_ok=True)
        json_out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    manifest=[{
        'course_id':r.get('course_id'),
        'source_type':r.get('source_type'),
        'original_filename':r.get('original_filename'),
        'original_course_id':r.get('original_course_id'),
        'review_status':r.get('review_status'),
        'reviewer':r.get('reviewer'),
        'review_approved_at':r.get('review_approved_at'),
        'license_review':r.get('license_review'),
        'active_pdf_pages':r.get('active_pdf_pages'),
        'prerequisites_from_core':';'.join(r.get('prerequisites_from_core') or []),
        'source_year':r.get('source_year'),
        'original_source_sha256':r.get('original_source_sha256'),
        'active_pdf_sha256':r.get('active_pdf_sha256'),
        'actual_pdf_sha256':r.get('actual_pdf_sha256'),
        'pdf_hash_status':r.get('pdf_hash_status'),
        'legacy_metadata_schema':r.get('legacy_metadata_schema'),
        'active_pdf_hash_match':r.get('active_pdf_hash_match'),
        'source_missing_or_generated':r.get('generated_or_missing_source'),
        'allowed_section_ids':';'.join(r.get('section_flags_enabled') or []),
        'approved_for_index':r.get('approved_for_index',False),
        'blocked_reasons':';'.join(r.get('problems') or []),
    } for r in report['courses']]
    def write_csv(path:Path,rows:list[dict],headers:list[str]):
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',encoding='utf-8-sig',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
    if manifest_out:
        write_csv(manifest_out,manifest,list(manifest[0]) if manifest else [])
    if discrepancies_out:
        disparities=[{'course_id':r['course_id'],'issue':issue,'needs_human_review':True}
                    for r in report['courses'] for issue in r.get('problems',[])
                    if issue not in {'ingestion_disabled','no_retrieval_sections_allowed','human_approval_missing'}]
        write_csv(discrepancies_out,disparities,['course_id','issue','needs_human_review'])
