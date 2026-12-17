"""Versioned local informational excerpts from independently pinned project PDFs."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import re

from . import rg08_project_kb as kb
from .academic_request import AcademicOperation, academic_text, broad_sections
from .rg08_academic_answer import _broad_quotes, _EXPLANATION
from .rg08_full_index import encode
from .rg08_semantic_validation import _INSTRUCTION_LIKE
from .rg08_source_verification import check_private_path

POLICY = Path("data/knowledge/metadata/rg08_project_information_scope.json")
SECTIONS = {"02", "03", "04", "06"}
_PRIVATE = re.compile(r"[a-f0-9]{64}|file://|(?:^|\s)[a-z]:[\\/]", re.I)
ELIGIBLE_SCOPES = {"project_adapted_content", "project_authored_supplementary"}


def _admission(chunk, meta, holds):
    cid = chunk["course_id"]
    if cid in holds:
        return "recorded_scope_hold"
    if chunk["section_id"] not in SECTIONS:
        return "outside_informational_sections"
    if chunk["official_university_document"] is not False or chunk["content_scope"] not in ELIGIBLE_SCOPES:
        return "unresolved_identity_or_provenance"
    source, original = meta.get("source") or {}, meta.get("original_source") or {}
    if any(record.get(key) not in (None, "", cid) for record in (source, original)
           for key in ("original_course_id", "source_course_id")):
        return "unresolved_identity_or_provenance"
    rights = meta.get("source_use_authorization") or {}
    if any(rights.get(k) is False for k in ("local_display", "student_facing", "informational_display")):
        return "explicit_display_exclusion"
    if _PRIVATE.search(chunk["text"]) or any(p.search(chunk["text"]) for p in _INSTRUCTION_LIKE):
        return "instruction_like_text"
    return None


def build(root: Path) -> dict:
    policy = json.loads((root / POLICY).read_bytes())
    report, candidates = kb.scan(root, kb.read_json(root / kb.BASELINE))
    metadata = {row["course_id"]: json.loads((root / "data/knowledge/metadata" /
                (row["course_id"] + ".json")).read_bytes()) for row in report["courses"]}
    profiles = {row["course_id"]: {"status": row["status"], "pdf_sha256": row.get("actual_active_pdf_sha256"),
                "metadata_sha256": row.get("metadata_sha256")} for row in report["courses"]}
    for cid, profile in profiles.items():
        review = root / "data/knowledge/metadata/alignment_reviews" / f"{cid}.md"
        profile["review_sha256"] = sha256(review.read_bytes()).hexdigest() if review.is_file() else None
    counts = Counter()
    exclusions = {}
    accepted = []
    for chunk in candidates:
        cid = chunk["course_id"]
        reason = _admission(chunk, metadata[cid], policy["course_holds"])
        if reason:
            counts[reason] += 1
            exclusions.setdefault(cid, set()).add(reason)
            continue
        text = chunk["text"]
        accepted.append({**chunk, "text_sha256": sha256(text.encode()).hexdigest(),
                         "language": "ar" if len(re.findall(r"[\u0621-\u064a]", text)) >
                         len(re.findall(r"[A-Za-z]", text)) else "en"})
    return {"schema": "rg08_project_information_v1", "decision": policy["decision"],
            "policy_sha256": sha256((root / POLICY).read_bytes()).hexdigest(),
            "anchors_sha256": sha256((root / kb.MAP_PATH).read_bytes()).hexdigest(),
            "profiles": profiles, "chunks": accepted, "candidate_count": len(candidates),
            "exclusions": dict(counts), "course_exclusions": {k: sorted(v) for k,v in exclusions.items()}}


@lru_cache(maxsize=1)
def _verified_projection(root: Path, raw: bytes) -> dict:
    index = build(root)
    if raw != encode(index):
        raise ValueError("Project information projection differs from current source admission")
    return index


def configured_projection(root: Path) -> dict | None:
    """Load the local-only projection. The HTTP caller must also verify its session."""
    setting = os.getenv("RG08_PROJECT_INFORMATION_INDEX")
    if not setting or os.getenv("RG_ADVISOR_MESSAGING") != "local":
        return None
    try:
        path = Path(setting)
        if not path.is_absolute() or path.resolve().is_relative_to(root.resolve()):
            return None
        with path.open("rb") as source:
            raw = source.read(4_000_001)
        if len(raw) > 4_000_000:
            return None
        index = _verified_projection(root, raw)
        for file, key in ((POLICY, "policy_sha256"), (kb.MAP_PATH, "anchors_sha256")):
            if sha256((root / file).read_bytes()).hexdigest() != index[key]:
                return None
        return index
    except (OSError, ValueError, KeyError, RuntimeError):
        return None


def course_chunks(root, index, course_id):
    if not re.fullmatch(r"[0-9]{7}", course_id) or course_id not in index["profiles"]:
        return []
    binding = index["profiles"][course_id]
    try:
        pdf = root / "data/knowledge/raw" / f"{course_id}.pdf"
        meta = root / "data/knowledge/metadata" / f"{course_id}.json"
        review = root / "data/knowledge/metadata/alignment_reviews" / f"{course_id}.md"
        if (sha256(review.read_bytes()).hexdigest() if review.is_file() else None) != binding["review_sha256"]:
            return []
        for file, key in ((pdf, "pdf_sha256"), (meta, "metadata_sha256")):
            if not file.resolve().is_relative_to(root.resolve()):
                return []
            if sha256(file.read_bytes()).hexdigest() != binding[key]:
                return []
    except OSError:
        return []
    return [chunk for chunk in index["chunks"] if chunk["course_id"] == course_id]


def answer(chunks, question, operation, arabic, *, limit=12):
    if operation == AcademicOperation.FOCUSED:
        # A mere concept mention cannot answer requests for explanation or steps.
        if _EXPLANATION.search(question):
            return []
        focus = re.search(r"(?:\b(?:cover|teach|include)\s+|(?:عن|بخصوص|موضوع)\s+)([^؟?]+)", academic_text(question))
        if not focus:
            return []
        wanted = focus[1].strip()
        if len(wanted) < 5:
            return []
        rows = [(c, c["text"]) for c in chunks if re.search(
            r"(?<!\w)" + re.escape(wanted) + r"(?!\w)", academic_text(c["text"])
        )]
    else:
        rows = [
            (c, quote) for section, scoped in broad_sections(question, operation)
            for c in chunks if c["section_id"] == section
            for quote in _broad_quotes(c, scoped, question, "ar" if arabic else "en")
        ]
    if arabic:
        rows.sort(key=lambda row: -len(re.findall(r"[\u0621-\u064a]", row[1])))
    seen = set()
    lines = []
    length = 0
    for chunk, quote in rows:
        excerpt = " ".join(quote.split())
        if not 10 <= len(excerpt) <= 1200 or excerpt in seen:
            continue
        seen.add(excerpt)
        source = (f"معرفة المشروع، مقرر {chunk['course_id']}، قسم {chunk['section_id']}، صفحة المشروع {chunk['active_pdf_page']}"
                  if arabic else f"Project KB, course {chunk['course_id']}, section {chunk['section_id']}, project page {chunk['active_pdf_page']}")
        line = f"- {excerpt} [{source}]"
        if length + len(line) > 4200:
            break
        lines.append(line)
        length += len(line)
        if len(lines) == limit:
            break
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    check_private_path(args.out, root, new=True)
    index = build(root)
    raw = encode(index)
    with args.out.open("xb") as output:
        output.write(raw)
    print(json.dumps({"sha256": sha256(raw).hexdigest(), "candidates": index["candidate_count"],
                      "admitted": len(index["chunks"]), "courses": len({c["course_id"] for c in index["chunks"]}),
                      "excluded": index["exclusions"]}))


if __name__ == "__main__":
    main()
