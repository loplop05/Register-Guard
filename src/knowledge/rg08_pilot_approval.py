"""RG-08: explicit, narrowly scoped HUMAN approval of course 0114150 for a LOCAL content-only pilot.

Usage, from repository root:
    python -m src.knowledge.rg08_pilot_approval check
    python -m src.knowledge.rg08_pilot_approval approve --reviewer "Khaled (RG-08 owner)" --confirm
    python -m src.knowledge.rg08_pilot_approval build
    python -m src.knowledge.rg08_pilot_approval verify

Never updates plan/Core/Agent; never performs git add/commit/push; fails closed on mismatches.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .rg08_audit import audit_corpus

COURSE_ID = "0114150"
BRANCH = "feat/khaled-syllabus-rag"
ACTIVE_SHA256 = "fdc8b0d3b97e74fc8a7df18b8ca57d6b1ed57311539a8a0871bb09f449f3ccb9"
ORIGINAL_SHA256 = "2befce79dbd0073c8f29448634c75467d1ccf1dd1fa66ca727ce89b0572e3aba"
ORIGINAL_FILENAME = "0114150_مهارات االتصال وأخلاقيات المهنة.pdf"
ALLOWED = {"02", "03", "04", "06", "07"}
BLOCKED = {"01", "05", "08"}
META_REL = Path("data/knowledge/metadata/0114150.json")
REVIEW_REL = Path("data/knowledge/metadata/alignment_reviews/0114150_pilot_approval.md")
PDF_REL = Path("data/knowledge/raw/0114150.pdf")
REVIEW_SOURCE_REL = Path("data/knowledge/metadata/alignment_reviews/0114150.md")
INDEX_NAME = "rg08_pilot_0114150_index.json"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _run_git(root: Path, *args: str) -> bytes:
    cp = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)
    if cp.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed: {cp.stderr.decode(errors='replace').strip()}")
    return cp.stdout


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False) as f:
            tmp_path = Path(f.name)
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink()


def _catalog_and_rules_ok(root: Path, meta: dict) -> None:
    with (root / "data/plan/courses.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("course_id") == COURSE_ID]
    if len(rows) != 1:
        raise ValueError("Course must appear exactly once in the canonical catalog")
    row = rows[0]
    if (row.get("name_ar") != "مهارات الاتصال وأخلاقيات المهنة" or row.get("credits") != "3"
            or row.get("category") != "college_required" or row.get("prerequisite_coverage_complete") != "true"):
        raise ValueError("Catalog identity/credits/category/coverage differ from reviewed pilot")
    with (root / "data/plan/prerequisites.csv").open(encoding="utf-8-sig", newline="") as f:
        prereqs = sorted(r["required_course_id"] for r in csv.DictReader(f) if r.get("course_id") == COURSE_ID)
    if prereqs != ["0125130"]:
        raise ValueError("Canonical prerequisite changed: do NOT derive registration rules from the PDF")
    rules = json.loads((root / "data/plan/academic_rules.json").read_text(encoding="utf-8-sig"))
    if COURSE_ID in (rules.get("credit_and_approval_conditions") or {}).get("course_ids", []):
        raise ValueError("Special academic rule changed; review with Core owner")
    if (meta.get("canonical_course_id"), meta.get("course_id")) != (COURSE_ID, COURSE_ID):
        raise ValueError("Metadata course ID mismatch")
    if (meta.get("course_name_ar") != row["name_ar"] or str(meta.get("credit_hours")) != "3"
            or meta.get("catalog_category") != "college_required" or meta.get("canonical_plan") != "2023/2024"):
        raise ValueError("Metadata does not match canonical catalog")
    if sorted((meta.get("prerequisite_alignment") or {}).get("canonical_required_course_ids") or []) != prereqs:
        raise ValueError("Metadata prerequisite_alignment differs from Core")
    if sorted((meta.get("core_rules_only") or {}).get("direct_prerequisite_course_ids") or []) != prereqs:
        raise ValueError("Metadata core_rules_only differs from Core")


def _preconditions(root: Path, *, need_unapproved: bool, original_path: Path | None = None) -> dict:
    if not (root / ".git").exists():
        raise ValueError("Expected repository root containing .git")
    branch = _run_git(root, "branch", "--show-current").decode().strip()
    if branch != BRANCH:
        raise ValueError(f"Expected branch {BRANCH!r}, got {branch!r}")
    metadata_path, pdf_path = root / META_REL, root / PDF_REL
    if not metadata_path.is_file() or not pdf_path.is_file():
        raise FileNotFoundError("Pilot metadata or active PDF missing")
    if _sha(pdf_path.read_bytes()) != ACTIVE_SHA256:
        raise ValueError("Active PDF hash differs from reviewed artifact; no approval")
    # A pre-existing local edit to tracked metadata is a stop, not a reason to overwrite it.
    # Git-aware comparison handles Windows autocrlf / checkout filters correctly;
    # comparing the byte representation of a tracked JSON file to git show can
    # incorrectly report a change on Windows even with a clean working tree.
    if need_unapproved and _run_git(root, "diff", "--name-only", "HEAD", "--", META_REL.as_posix()).strip():
        raise ValueError("Metadata has uncommitted changes vs HEAD; stop and inspect")
    if need_unapproved and pdf_path.read_bytes() != _run_git(root, "show", f"HEAD:{PDF_REL.as_posix()}"):
        raise ValueError("Active PDF differs from HEAD; stop and inspect")
    if not (root / REVIEW_SOURCE_REL).is_file():
        raise FileNotFoundError("Existing RG08 alignment review is missing")
    meta = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
    source = meta.get("source") or {}
    adaptation = meta.get("project_adaptation") or {}
    original = meta.get("original_source") or {}
    if (source.get("original_filename") != ORIGINAL_FILENAME or source.get("sha256") != ORIGINAL_SHA256
            or original.get("sha256") != ORIGINAL_SHA256 or source.get("original_course_id") != COURSE_ID):
        raise ValueError("Original source provenance differs from reviewed original")
    if not source.get("source_type") or "generated" in source["source_type"].lower():
        raise ValueError("AI-generated/missing original is not allowed")
    if adaptation.get("active_pdf_sha256") != ACTIVE_SHA256 or meta.get("pdf_sha256") != ACTIVE_SHA256:
        raise ValueError("Metadata active PDF hashes differ from pinned original review")
    if adaptation.get("not_official_syllabus") is not True:
        raise ValueError("Unofficial label missing")
    if (meta.get("source_alignment") or {}).get("source_original_program") != "Software Engineering":
        raise ValueError("Expected Software Engineering source program caveat absent")
    if source.get("source_study_plan_as_printed") not in (None, ""):
        raise ValueError("Original source year must remain unknown / unprinted")
    if original_path is not None:
        if not original_path.is_file() or _sha(original_path.read_bytes()) != ORIGINAL_SHA256:
            raise ValueError("Supplied original PDF does not match original source SHA-256")
    sections = meta.get("rag_sections") or []
    if [str(x.get("section_id")) for x in sections] != [f"{i:02d}" for i in range(1, 9)]:
        raise ValueError("Expected exactly 8 verified numbered source sections")
    for sec in sections:
        sid = sec["section_id"]
        if sec.get("retrieval_allowed") is not (sid in ALLOWED):
            raise ValueError(f"Section {sid} has unexpected retrieval flag")
        if sid in ALLOWED:
            if sec.get("source_file") != ORIGINAL_FILENAME or sec.get("original_source_sha256") != ORIGINAL_SHA256:
                raise ValueError(f"Section {sid} has incorrect original source reference")
            if not sec.get("source_pages") or any(not isinstance(p, int) or not 1 <= p <= 5 for p in sec["source_pages"]):
                raise ValueError(f"Section {sid} has invalid original source pages")
    _catalog_and_rules_ok(root, meta)
    if need_unapproved:
        if (root / REVIEW_REL).exists():
            raise ValueError("Pilot review record already exists; refusing to overwrite")
        if adaptation.get("ingestion_approved") is True or meta.get("ingestion_approved") is True or (meta.get("review_approval") or {}).get("approved") is True:
            raise ValueError("Pilot is already approved, or flags are inconsistent; inspect manually")
        row = next(r for r in audit_corpus(root)["courses"] if r["course_id"] == COURSE_ID)
        blocking = set(row["problems"]) - {"human_approval_missing", "ingestion_disabled"}
        if blocking:
            raise ValueError(f"Additional audit issues block approval: {sorted(blocking)}")
    return meta


def _approval_note(reviewer: str, approved_at: str) -> str:
    return f"""# RG-08 local pilot approval — {COURSE_ID}

**Decision:** APPROVED FOR LOCAL, INTERNAL, COURSE-CONTENT PILOT ONLY (not institutional approval).
**Human reviewer:** {reviewer}
**Recorded at (UTC):** {approved_at}
**Consent:** Explicit user approval in RegisterGuard RG-08 conversation on 2026-11-26.
**Review evidence:** Existing `alignment_reviews/0114150.md` and source comparison in `RG08_Pilot_0114150_Review.md` (not an automatic source certification).

## Verified files and source limits

- Canonical catalog `0114150` / مهارات الاتصال وأخلاقيات المهنة, 3 credits, `college_required`, plan 2023/2024.
- Original, user-provided, university-branded **Software Engineering** source: `{ORIGINAL_FILENAME}`; 5 physical pages; source SHA-256 `{ORIGINAL_SHA256}`.
- Original academic/study-plan year is **not printed**. It is **not** a certified AI-2023/2024 syllabus. No independent university authentication or redistribution license is asserted.
- Adapted RegisterGuard PDF: `data/knowledge/raw/0114150.pdf` (3 pages); SHA-256 `{ACTIVE_SHA256}`; explicitly unofficial.
- Source/canonical course IDs match; source prerequisite is *Introduction to Information Technology* (original p.1), matching Core edge `0114150 -> 0125130` by reviewed catalog title. All registration questions go to Deterministic Core, not RAG.

## Approved retrieval scope (local pilot only)

- `02` description — original p.1
- `03` learning outcomes — original p.2
- `04` weekly course topics — original pp.3–5; exam weeks are source-specific, never present as current rules
- `06` learning activities — original pp.2–4
- `07` historical learning resources — original p.1
- `01` identity, `05` historical assessment, and `08` Core alignment are **not indexed**.
- Instructor-specific, generated-only or unverified source contents are **not approved** by this decision.

## Operational and licensing conditions

- Allowed: local proof-of-concept retrieval of reviewed **course-content** with traceable citations; keep index under `../RG08_Backups/`, not in Git.
- Not allowed: presenting adapted text as a university syllabus for AI 2023/2024, claiming current grading rules, using RAG for eligibility, distributing the original licensed PDF or sharing embeddings/index publicly.
- Institutional/content equivalence across programs and copyright/licensing remain unverified; this is a project-level pilot approval, not a source license.
- Every indexed citation must resolve to original filename, physical page(s), original SHA, section ID and canonical course ID. Multi-page section citations are ranges, not a claim that every sentence is on each page.
- Approval applies ONLY to `0114150`. No Core/Agent/plan edits, commits or pushes were made by the approval script.

**Reviewer note:** Approved solely for source-backed educational content and local experiment, retaining all version/permission caveats above.
"""


def check(root: Path, original_path: Path | None) -> None:
    meta = _preconditions(root, need_unapproved=False, original_path=original_path)
    row = next(r for r in audit_corpus(root)["courses"] if r["course_id"] == COURSE_ID)
    print(json.dumps({"course_id": COURSE_ID, "reviewed_pdf_hash": ACTIVE_SHA256,
                      "reviewed_original_source_hash": ORIGINAL_SHA256,
                      "original_source_year": None, "source_program": "Software Engineering",
                      "allowed_sections": sorted(ALLOWED), "blocked_sections": sorted(BLOCKED),
                      "root_ingestion_approved": meta.get("ingestion_approved", False),
                      "currently_approved_for_index": row["approved_for_index"],
                      "audit_problems": row["problems"]}, ensure_ascii=False, indent=2))


def approve(root: Path, reviewer: str, original_path: Path | None) -> None:
    if not reviewer.strip() or len(reviewer) > 120 or "\n" in reviewer or "\r" in reviewer:
        raise ValueError("Reviewer must be a single nonempty line up to 120 characters")
    meta = _preconditions(root, need_unapproved=True, original_path=original_path)
    metadata_path, review_path = root / META_REL, root / REVIEW_REL
    old = metadata_path.read_bytes()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    backup = root.parent / "RG08_Backups" / f"pilot_0114150_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}"
    backup.mkdir(parents=True, exist_ok=False)
    (backup / "0114150.json.before-approval").write_bytes(old)
    updated = json.loads(old.decode("utf-8-sig"))
    previous_status = updated.get("review_status")
    updated["review_approval"] = {
        "approved": True, "reviewer": reviewer, "approved_at": now,
        "note": "Explicit human-reviewed local course-content pilot; Software Engineering source year unprinted; no AI 2023/2024 official status; no Core eligibility or historical grading guidance.",
        "scope": "0114150_local_only_source_grounded_educational_sections_02_03_04_06_07",
        "license_review": "internal_pilot_only_redistribution_permission_unverified",
        "source_original_sha256": ORIGINAL_SHA256,
        "active_pdf_sha256": ACTIVE_SHA256,
        "approval_record": REVIEW_REL.as_posix(),
        "source_program": "Software Engineering",
        "source_year": None,
        "previous_review_status": previous_status,
        "not_university_certification": True,
    }
    updated["ingestion_approved"] = True
    updated["project_adaptation"]["ingestion_approved"] = True
    updated["project_adaptation"]["adaptation_status"] = "local_content_pilot_approved_with_program_year_caveats"
    updated["review_status"] = "local_content_pilot_approved_with_program_year_caveats"
    # Never alter content, original source records, source alignment, or section mappings.
    new_bytes = (json.dumps(updated, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    review_bytes = _approval_note(reviewer, now).encode("utf-8")
    review_created = False
    try:
        _atomic_write(metadata_path, new_bytes)
        review_created = True
        _atomic_write(review_path, review_bytes)
        row = next(r for r in audit_corpus(root)["courses"] if r["course_id"] == COURSE_ID)
        if not row["approved_for_index"]:
            raise RuntimeError(f"Post-approval audit refused course: {row['problems']}")
    except BaseException:
        _atomic_write(metadata_path, old)
        if review_created and review_path.exists():
            review_path.unlink()
        raise
    print(f"PASS: {COURSE_ID} approved for LOCAL CONTENT PILOT ONLY")
    print(f"Metadata: {metadata_path}")
    print(f"Approval record: {review_path}")
    print(f"Original metadata backup (outside repo): {backup}")
    print("No Core / Agent / data/plan change; no Git commit or push")


def build(root: Path, original_path: Path | None) -> None:
    _preconditions(root, need_unapproved=False, original_path=original_path)
    row = next(r for r in audit_corpus(root)["courses"] if r["course_id"] == COURSE_ID)
    if not row["approved_for_index"] or not (root / REVIEW_REL).is_file():
        raise ValueError(f"Pilot is not fully approved: {row['problems']}")
    from .rg08_corpus import build_corpus
    index = build_corpus(root, limit_ids=[COURSE_ID])
    if index.get("approved_courses") != [COURSE_ID] or not index.get("chunks"):
        raise ValueError("Pilot index must have exactly course 0114150 and nonempty chunks")
    for item in index["chunks"]:
        if (item.get("course_id") != COURSE_ID or item.get("section_id") not in ALLOWED
                or item.get("source_file") != ORIGINAL_FILENAME or item.get("original_source_sha256") != ORIGINAL_SHA256
                or item.get("active_pdf_sha256") != ACTIVE_SHA256 or not item.get("source_pages")):
            raise ValueError("Unreviewed or untraceable evidence encountered, index NOT saved")
        if any(not isinstance(p, int) or p < 1 or p > 5 for p in item["source_pages"]):
            raise ValueError("Citation points outside original 5-page source")
    out = root.parent / "RG08_Backups" / INDEX_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write(out, (json.dumps(index, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"PASS: local pilot index built — {len(index['chunks'])} chunks, {index['approved_courses']}")
    print(f"Index location OUTSIDE Git: {out}")
    print("No vector embedding or LLM was used; retrieval baseline is BM25")


def verify(root: Path, original_path: Path | None) -> None:
    _preconditions(root, need_unapproved=False, original_path=original_path)
    row = next(r for r in audit_corpus(root)["courses"] if r["course_id"] == COURSE_ID)
    if not row["approved_for_index"]:
        raise ValueError(f"Pilot approval is not currently valid: {row['problems']}")
    path = root.parent / "RG08_Backups" / INDEX_NAME
    from .rg08_service import retrieve_syllabus
    from .rg08_retriever import Retriever
    if not path.exists():
        raise FileNotFoundError(f"Pilot index not found: {path}; run build first")
    index = json.loads(path.read_text(encoding="utf-8"))
    if index.get("approved_courses") != [COURSE_ID] or not index.get("chunks"):
        raise ValueError("Unreviewed course/index encountered")
    if any(c["course_id"] != COURSE_ID or c["section_id"] not in ALLOWED or c.get("active_pdf_sha256") != ACTIVE_SHA256
           or c.get("original_source_sha256") != ORIGINAL_SHA256 for c in index["chunks"]):
        raise ValueError("Index content or provenance unexpectedly changed")
    index_ids = {c["chunk_id"] for c in index["chunks"]}
    positive = retrieve_syllabus(COURSE_ID, "professional ethics privacy codes", index_path=path, method="bm25")
    policy = retrieve_syllabus(COURSE_ID, "What are the prerequisites to register?", index_path=path)
    absent = retrieve_syllabus("0142453", "Which topics are covered?", index_path=path)
    if positive["status"] != "evidence_only" or not positive["evidence"]:
        raise ValueError(f"Pilot content question did not retrieve evidence: {positive['status']}")
    if policy["status"] != "core_only" or absent["status"] != "no_approved_source":
        raise ValueError("Registration or nonpilot course gating failed")
    if any(e["chunk_id"] not in index_ids for e in positive["evidence"]):
        raise ValueError("Cited evidence does not resolve to an index chunk")
    print(json.dumps({"status":"PASS", "pilot_course":COURSE_ID,
        "approved_sections":sorted(ALLOWED), "chunks":len(index["chunks"]),
        "bm25_test_question":"professional ethics privacy codes",
        "retrieval_status":positive["status"],
        "evidence_ids":[e["chunk_id"] for e in positive["evidence"]],
        "evidence_original_source_pages":[e["source_pages"] for e in positive["evidence"]],
        "registration_question":policy["status"],
        "other_course":absent["status"], "index_outside_repo":str(path)}, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Approve and test RG-08 0114150 content-only LOCAL pilot")
    parser.add_argument("cmd", choices=["check", "approve", "build", "verify"])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--original", type=Path, default=None, help="Optional unchanged source PDF; its SHA must match the recorded original")
    parser.add_argument("--reviewer", default=None)
    parser.add_argument("--confirm", action="store_true", help="Explicitly confirm documented LOCAL CONTENT PILOT review scope")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.cmd == "check":
            check(root, args.original)
        elif args.cmd == "approve":
            if not args.confirm or not args.reviewer:
                parser.error("approve requires --reviewer TEXT and --confirm")
            approve(root, args.reviewer, args.original)
        elif args.cmd == "build":
            build(root, args.original)
        else:
            verify(root, args.original)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
