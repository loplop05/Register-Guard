"""Version-bound Advisor publication and the separate recorded local pilot."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re

from .academic_request import AcademicOperation, academic_text
from .rg08_academic_answer import AcademicReviewer, Question
from .rg08_api import INDEX_SHA256, PIPELINE_SHA256
from .rg08_pilot_approval import ACTIVE_SHA256, COURSE_ID, META_REL, ORIGINAL_FILENAME, ORIGINAL_SHA256, PDF_REL, REVIEW_REL
from .rg08_local_display import LocalDisplayScope, configured_local_scopes
from .rg08_release_preparation import project_citations, verify_source_binding
from .rg08_pilot_translation import arabic_rendering

_PILOT_DECISION = "26dd3431e5bb0f623bb4b63c0b04ea7e31d14253b79a538c57c1b9319bcfbc5a"
_PILOT_SCOPE = "0114150_local_only_source_grounded_educational_sections_02_03_04_06_07"
_PILOT_PAGES = {"02": 1, "03": 2}
_PILOT_SECTIONS = {
    "02": {"en": "Course description", "ar": "وصف المقرر"},
    "03": {"en": "Learning outcomes", "ar": "مخرجات التعلم"},
}
_PRIVATE = re.compile(r"[a-f0-9]{64}|file://|(?:^|\s)(?:[a-z]:[\\/]|/[^\s/]+/|\\\\)", re.I)
_SCOPE_FIELDS = ("course_id", "question", "operation", "language", "coverage")


@dataclass(frozen=True)
class Presentation:
    academic: dict
    approved_sources: dict | None = None


def pilot_enabled(root: Path) -> bool:
    """Bind opt-in to the actual historical decision and its exact adaptation."""
    if os.getenv("RG08_LOCAL_PILOT") != COURSE_ID or os.getenv("RG_ADVISOR_MESSAGING") != "local":
        return False
    original_path = os.getenv("RG08_LOCAL_PILOT_ORIGINAL")
    if not original_path:
        return False
    try:
        original_file = Path(original_path).resolve(strict=True)
        if original_file.is_relative_to(root.resolve()) or sha256(original_file.read_bytes()).hexdigest() != ORIGINAL_SHA256:
            return False
        if sha256((root / REVIEW_REL).read_text(encoding="utf-8").encode()).hexdigest() != _PILOT_DECISION:
            return False
        if sha256((root / PDF_REL).read_bytes()).hexdigest() != ACTIVE_SHA256:
            return False
        metadata = json.loads((root / META_REL).read_text(encoding="utf-8-sig"))
        record = metadata["review_approval"]
        source = metadata["source"]
        original = metadata["original_source"]
        return (
            metadata["course_id"] == COURSE_ID
            and record["approved"] is True
            and record["scope"] == _PILOT_SCOPE
            and record["approval_record"] == REVIEW_REL.as_posix()
            and record["license_review"] == "internal_pilot_only_redistribution_permission_unverified"
            and record["active_pdf_sha256"] == ACTIVE_SHA256
            and record["source_original_sha256"] == source["sha256"] == original["sha256"] == ORIGINAL_SHA256
            and source["original_course_id"] == COURSE_ID
            and source["original_filename"] == ORIGINAL_FILENAME
            and source["physical_pdf_page_count"] == 5
            and all(
                any(
                    row.get("section_id") == section
                    and row.get("source_pages") == [page]
                    and row.get("source_file") == ORIGINAL_FILENAME
                    and row.get("original_source_sha256") == ORIGINAL_SHA256
                    and row.get("retrieval_allowed") is True
                    for row in metadata["rag_sections"]
                )
                for section, page in _PILOT_PAGES.items()
            )
        )
    except (KeyError, TypeError, ValueError, OSError, UnicodeError):
        return False


def local_pilot_scopes(root: Path, course_id: str | None = None) -> dict[str, LocalDisplayScope]:
    scopes = configured_local_scopes(root, course_id)
    if course_id in (None, COURSE_ID) and pilot_enabled(root):
        scopes[COURSE_ID] = LocalDisplayScope(
            ACTIVE_SHA256, ORIGINAL_SHA256, {section: (page,) for section, page in _PILOT_PAGES.items()},
        )
    return scopes


def answer_language(text: str) -> str:
    return "ar" if re.search(r"[\u0621-\u064a]", text) else "en"


def _academic(question, title, scope, coverage, sections, references):
    return {
        "course_id": question.course_id, "course_title": title, "scope": scope,
        "operation": question.operation, "language": question.language,
        "coverage": coverage, "sections": sections, "pilot_references": references,
    }


def prepare_pilot_answer(root, api, question, title) -> Presentation | None:
    scope = local_pilot_scopes(root, question.course_id).get(question.course_id)
    if scope is None:
        return None
    candidate = AcademicReviewer.from_api(api, root).review(
        question, include_pinned=False, source_only=True, allowed_sections=scope.original_pages.keys(),
    )
    evidence = candidate["evidence"]
    # The reviewer can retain related excerpts privately after abstaining.
    if not evidence or candidate["coverage"] not in {"full", "partial"}:
        return None
    references = []
    sections = []
    for item in evidence:
        section = item["section_id"]
        original_pages = scope.original_pages.get(section)
        # The evaluated index binds the active project PDF. The original
        # may be absent on a chunk because its mapping is section-level;
        # pilot_enabled has verified that separately against both files.
        if (not original_pages or item["course_id"] != question.course_id
                or item["original_source_sha256"] not in (None, scope.original_sha256)
                or item["active_pdf_sha256"] != scope.active_sha256
                or item["official_university_document"] is not False
                or _PRIVATE.search(item["quote"])):
            return None
        citation = {"section": _PILOT_SECTIONS[section][question.language], "active_page": item["active_pdf_page"]}
        if len(original_pages) == 1:
            citation["recorded_original_page"] = original_pages[0]
        else:
            citation["recorded_original_pages"] = list(original_pages)
        if citation not in references:
            references.append(citation)
        translation = arabic_rendering(item) if question.language == "ar" else None
        text = translation or " ".join(item["quote"].split())
        if not text or len(text) > 1600:
            return None
        sections.append({"text": text, "language": answer_language(text), "references": [references.index(citation)+1]})
    if len(references) > 16:
        return None
    coverage = candidate["coverage"]
    if coverage != "full" or any(row["language"] != question.language for row in sections):
        coverage = "partial"
    return Presentation(_academic(question, title, "local_pilot", coverage, sections, references))


def scope_fingerprint(entry):
    scope = {key: entry[key] for key in _SCOPE_FIELDS}
    scope["question"] = academic_text(scope["question"]).strip()
    scope.update(index_sha256=INDEX_SHA256, pipeline_sha256=PIPELINE_SHA256)
    return sha256(json.dumps(scope, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _manifest_entries(root):
    configured = os.getenv("RG08_RELEASE_MANIFEST")
    if not configured:
        return []
    try:
        path = Path(configured).resolve(strict=True)
        if path.is_relative_to(root.resolve()) or not path.is_file():
            return []
        with path.open("rb") as stream:
            raw = stream.read(512_001)
        if len(raw) > 512_000:
            return []
        record = json.loads(raw)
        if not isinstance(record, dict) or set(record) != {"version", "entries"} or record["version"] != 1:
            return []
        entries = record["entries"]
        return entries if isinstance(entries, list) and 1 <= len(entries) <= 32 else []
    except (OSError, ValueError, UnicodeError):
        return []


def _approved_projection(root, raw_index, entry):
    course = entry["course_id"]
    if not re.fullmatch(r"[0-9]{7}", course) or entry["coverage"] not in {"full", "partial"}:
        return None
    if entry["language"] not in {"en", "ar"} or entry["operation"] not in set(AcademicOperation):
        return None
    if not isinstance(entry["question"], str) or not 1 <= len(entry["question"].strip()) <= 2000:
        return None
    claims, approvals, source_records = (entry[name] for name in ("claims", "approvals", "sources"))
    academic, release = approvals["academic_review"], approvals["release"]
    fingerprint = scope_fingerprint(entry)
    if (academic.get("question_scope_sha256") != fingerprint or release.get("question_scope_sha256") != fingerprint
            or release.get("student_facing") is not True or release.get("k3_status") != "accepted"
            or not isinstance(release.get("k3_decision_id"), str) or not release["k3_decision_id"].strip()
            or academic.get("reviewer_id") == release.get("reviewer_id")):
        return None
    projection = project_citations(course, claims, approvals, INDEX_SHA256, source_records, require_bound=True)
    if projection["status"] != "prepared_for_owner_integration" or not 1 <= len(projection["citations"]) <= 10:
        return None
    index = json.loads(raw_index)
    by_chunk = {chunk["chunk_id"]: chunk for chunk in index["chunks"]}
    sections = []
    citation_number = 0
    for claim in claims:
        text = claim["text"]
        if len(text) > 1600 or _PRIVATE.search(text) or answer_language(text) != entry["language"]:
            return None
        references = []
        for evidence in claim["evidence"]:
            citation_number += 1
            reviewed = entry["bindings"][evidence["evidence_id"]]
            chunk = by_chunk[reviewed["chunk_id"]]
            if (reviewed["course_id"] != course or reviewed["source_id"] != evidence["source_id"]
                    or reviewed["section_id"] != evidence["section_id"]
                    or reviewed["active_project_page"] != evidence["page"]
                    or reviewed["excerpt"] != evidence["quote"]):
                return None
            candidate = {key: chunk[key] for key in ("chunk_id", "course_id", "section_id", "active_pdf_page", "active_pdf_sha256", "source_class")}
            candidate["quote"] = evidence["quote"]
            if verify_source_binding(root, raw_index, INDEX_SHA256, candidate, reviewed) is None:
                return None
            references.append(citation_number)
        sections.append({"text": text, "language": entry["language"], "references": references})
    return sections, projection["citations"]


def _approved_entries(root, index_path, question=None):
    entries = _manifest_entries(root)
    if not entries or not index_path:
        return
    try:
        raw = Path(index_path).read_bytes()
        if sha256(raw).hexdigest() != INDEX_SHA256:
            return
    except OSError:
        return
    for entry in entries:
        try:
            if question is not None and (
                    entry["course_id"] != question.course_id or entry["operation"] != question.operation
                    or entry["language"] != question.language
                    or academic_text(entry["question"]).strip() != academic_text(question.text).strip()):
                continue
            result = _approved_projection(root, raw, entry)
            if result:
                yield entry, result
        except (AttributeError, KeyError, TypeError, ValueError, OSError, UnicodeError):
            continue


def has_approved_release(root, index_path):
    return next(_approved_entries(root, index_path), None) is not None


def prepare_released_answer(root, index_path, api, question, title):
    # Only a technically verified candidate for the exact, independently
    # reviewed claim set can become a student answer.
    records = _approved_entries(root, index_path, question)
    entry_with_output = next(records, None)
    if entry_with_output is None or next(records, None) is not None:
        return None
    entry, (sections, citations) = entry_with_output
    reviewer = AcademicReviewer.from_api(api, root)
    candidate = reviewer.review(question, include_pinned=False, source_only=False)
    supported = {
        " ".join(claim["text"].split()): {
            (candidate["evidence"][number-1]["chunk_id"], candidate["evidence"][number-1]["quote"])
            for number in claim["evidence"]
        }
        for claim in candidate["claims"]
    }
    for review_claim in entry["claims"]:
        claimed = supported.get(" ".join(review_claim["text"].split()), set())
        required = {
            (entry["bindings"][evidence["evidence_id"]]["chunk_id"], evidence["quote"])
            for evidence in review_claim["evidence"]
        }
        if not required <= claimed:
            return None
    coverage = "full" if entry["coverage"] == candidate["coverage"] == "full" else "partial"
    bundle = {
        "status": "approved", "course_id": question.course_id,
        "release_approved": True, "source_use_authorized": True, "independent_academic_review_approved": True,
        "citations": citations,
    }
    return Presentation(_academic(question, title, "released", coverage, sections, []), bundle)
