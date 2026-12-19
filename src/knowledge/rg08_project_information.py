"""Versioned local informational excerpts from independently pinned project PDFs."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import zip_longest
import json
import os
from pathlib import Path
import re

from . import rg08_project_kb as kb
from . import rg08_reference_notes as reference_notes
from .academic_request import AcademicOperation, academic_text, broad_sections, resources_request, weekly_request
from .rg08_academic_answer import _broad_quotes, _EXPLANATION, _focus_phrase, _outcome_kinds
from .rg08_full_index import encode
from .rg08_pilot_translation import arabic_rendering
from .rg08_semantic_validation import _INSTRUCTION_LIKE
from .rg08_source_verification import check_private_path

POLICY = Path("data/knowledge/metadata/rg08_project_information_scope.json")
SECTIONS = {"02", "03", "04", "06"}
_PRIVATE = re.compile(r"[a-f0-9]{64}|file://|(?:^|\s)[a-z]:[\\/]", re.I)
ELIGIBLE_SCOPES = {"project_adapted_content", "project_authored_supplementary"}
_PRACTICAL = re.compile(r"\b(?:labs?|practical activities|hands-on|projects|assignments)\b|مختبر|انشطة (?:ال)?عملي|تطبيقات (?:ال)?عملي|مشاريع")
_DESCRIPTION = re.compile(r"course description|وصف (?:المقرر|المادة|المساق)|نبذة")
_SENTENCE_END = re.compile(r"(?<=[.!؟؛;])\s+(?=[^\d])")
_ARABIC_COVERAGE = re.compile(r"(?:يغطي|بتغطي|يتناول|بتتناول|يشمل|بتشمل)\s+(.+?)\s*[؟?]?$")
_WEEKLY_MARK = re.compile(r"\b(?:week(?:ly)?(?:\s+(?:[0-9]|topic|number|schedule|outline|progression))|\d+-week)\b|(?<![a-z])w(?:0?[1-9]|1[0-6])(?!\d)|الاسبوع")
_NON_WEEKLY = re.compile(r"\b(?:not weekly|no weekly|no week.by.week|weekly meeting topics: not provided)\b|لا يحتوي على جدول اسبوعي")
_WEEK_ROW = re.compile(r"^\s*(?:0?[1-9]|1[0-6])(?:\s|[.)])|(?<![a-z])w(?:0?[1-9]|1[0-6])(?!\d)", re.I)
# Reviewed query terminology. Matches still require an exact phrase in a
# bound excerpt. These pairs are query aliases, not translations of claims.
_TOPIC_ALIASES = (
    ("linked lists", "القوائم المترابطة", "القوائم المرتبطة"),
    ("binary search trees", "اشجار البحث الثنائية"),
    ("graph traversal", "اجتياز الرسوم البيانية"),
    ("gradient descent", "الانحدار التدرجي"),
    ("search engines", "محركات البحث"),
    ("relational databases", "قواعد البيانات العلائقية"),
    ("object-oriented programming", "البرمجة الكينونية", "البرمجة كائنية التوجه"),
    ("logistic regression", "الانحدار اللوجستي"),
    ("eigenvalues", "القيم الذاتية"),
    ("polymorphism", "تعدد الاشكال"),
)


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


def build(root: Path, reference_dir: Path | None = None, *, reference_version=1) -> dict:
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
    index = {"schema": "rg08_project_information_v1", "decision": policy["decision"],
            "policy_sha256": sha256((root / POLICY).read_bytes()).hexdigest(),
            "anchors_sha256": sha256((root / kb.MAP_PATH).read_bytes()).hexdigest(),
            "profiles": profiles, "chunks": accepted, "candidate_count": len(candidates),
            "exclusions": dict(counts), "course_exclusions": {k: sorted(v) for k,v in exclusions.items()}}
    if reference_dir is not None:
        notes, bindings = reference_notes.build(root, reference_dir, profiles, metadata,
                                                version=reference_version, project_chunks=candidates)
        index["schema"] = "rg08_project_information_v2"
        if reference_version != 1:
            index["reference_manifest_version"] = reference_version
        index["reference_notes_sha256"] = sha256((root / reference_notes.manifest_path(reference_version)).read_bytes()).hexdigest()
        index["reference_bindings"] = bindings
        if reference_version == 4:
            manifest = kb.read_json(root / reference_notes.manifest_path(reference_version))
            index["reference_associations"] = {
                cid: {"extension": entry["extension"], "historical_course_id": entry["printed_course_id"]}
                for cid, entry in manifest["courses"].items()
                if entry.get("source_kind") == "owner_associated_project"
            }
        index["chunks"] += notes
    return index


@lru_cache(maxsize=1)
def _verified_projection(root: Path, raw: bytes, reference_dir: Path | None) -> dict:
    header = json.loads(raw)
    has_notes = header.get("schema") == "rg08_project_information_v2"
    if has_notes and reference_dir is None:
        raise ValueError("Missing publisher reference directory")
    index = build(root, reference_dir if has_notes else None,
                  reference_version=header.get("reference_manifest_version", 1))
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
        references = os.getenv("RG08_PROJECT_REFERENCE_DIR")
        reference_dir = Path(references).resolve() if references and Path(references).is_absolute() else None
        index = _verified_projection(root, raw, reference_dir)
        for file, key in ((POLICY, "policy_sha256"), (kb.MAP_PATH, "anchors_sha256")):
            if sha256((root / file).read_bytes()).hexdigest() != index[key]:
                return None
        if "reference_notes_sha256" in index and (
            sha256((root / reference_notes.manifest_path(index.get("reference_manifest_version", 1))).read_bytes()).hexdigest()
            != index["reference_notes_sha256"]
        ):
            return None
        return index
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RuntimeError):
        return None


def course_chunks(root, index, course_id, *, reference_dir=None):
    if not re.fullmatch(r"[0-9]{7}", course_id) or course_id not in index["profiles"]:
        return []
    if course_id in index.get("reference_bindings", {}):
        references = reference_dir or os.getenv("RG08_PROJECT_REFERENCE_DIR")
        association = index.get("reference_associations", {}).get(course_id)
        try:
            metadata = root / "data/knowledge/metadata" / f"{course_id}.json"
            if (not references or not Path(references).is_absolute()
                    or not metadata.resolve().is_relative_to(root.resolve())
                    or sha256(metadata.read_bytes()).hexdigest() != index["profiles"][course_id]["metadata_sha256"]
                    or not reference_notes.matches_file(Path(references).resolve(), course_id,
                                                        index["reference_bindings"][course_id],
                                                        association["extension"] if association else ".pdf")):
                return []
            if association:
                binding = index["profiles"][course_id]
                pdf = root / "data/knowledge/raw" / f"{course_id}.pdf"
                review = root / "data/knowledge/metadata/alignment_reviews" / f"{course_id}.md"
                if (not pdf.resolve().is_relative_to(root.resolve())
                        or not review.resolve().is_relative_to(root.resolve())
                        or sha256(pdf.read_bytes()).hexdigest() != binding["pdf_sha256"]
                        or sha256(review.read_bytes()).hexdigest() != binding["review_sha256"]):
                    return []
        except OSError:
            return []
        return [chunk for chunk in index["chunks"] if chunk["course_id"] == course_id
                and "reference_page" in chunk]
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


def requested_sections(question, operation):
    text = academic_text(question)
    if resources_request(question):
        return (("07", operation),)
    if weekly_request(question):
        return (("04", AcademicOperation.TOPICS),)
    if operation == AcademicOperation.OUTCOMES:
        return tuple(("04", scope) if section == "02" else (section, scope)
                     for section, scope in broad_sections(question, operation))
    if _PRACTICAL.search(text):
        return (("06", operation),)
    if _DESCRIPTION.search(text):
        return (("02", operation),)
    return ((("04" if operation == AcademicOperation.TOPICS else "02"), operation),)


def _answer_rows(chunks, question, operation, arabic):
    language = "ar" if arabic else "en"
    if operation == AcademicOperation.FOCUSED:
        # A concept mention does not establish how to perform a procedure.
        if _EXPLANATION.search(question):
            return []
        phrase = _focus_phrase(question, language) or _focus_phrase(question, "en")
        if not phrase and arabic:
            match = _ARABIC_COVERAGE.search(academic_text(question))
            phrase = match[1] if match else ""
        wanted = academic_text(phrase).strip(" .؟?").removeprefix("the ")
        if len(wanted) < 5 and not re.fullmatch(r"[a-z]{3,4}", wanted):
            return []
        aliases = next((group for group in _TOPIC_ALIASES if wanted in group), (wanted,))
        forms = [r"(?:[وفبل])?" + re.escape(alias) if re.search(r"[\u0621-\u064a]", alias)
                 else re.escape(alias) for alias in aliases]
        focus = re.compile(r"(?<!\w)(?:" + "|".join(forms) + r")(?!\w)")
        candidates = [(c, line) for c in chunks if "reference_page" not in c or c["language"] == language
                      for line in _SENTENCE_END.split(c["text"])]
        direct = [(c, line) for c, line in candidates if focus.search(academic_text(line))]
        if direct:
            return direct
        # A source summary may enumerate related subject terms between the
        # words of a compound concept. Preserve the actual sentence as evidence.
        words = wanted.split()
        if 2 <= len(words) <= 4 and all(re.fullmatch(r"[a-z]{4,}", word) for word in words):
            nearby = re.compile(r"(?<!\w)" + r"\b.{0,45}?\b".join(re.escape(word) + "s?" for word in words) + r"(?!\w)")
            return [(c, line) for c, line in candidates if nearby.search(academic_text(line))]
        return []
    groups = []
    for section, scoped in requested_sections(question, operation):
        selected = [c for c in chunks if c["section_id"] == section]
        weekly = weekly_request(question)
        if weekly:
            raw_rows = [c for c in selected if "reference_page" not in c]
            documented_schedule = any(_WEEKLY_MARK.search(academic_text(c["text"])) for c in raw_rows)
            selected = [c for c in selected if c.get("note_kind") == "weekly" or (
                "reference_page" not in c and documented_schedule
                and not _NON_WEEKLY.search(academic_text(c["text"]))
                and (_WEEKLY_MARK.search(academic_text(c["text"])) or _WEEK_ROW.search(c["text"])))]
        elif section == "04" and any(c.get("note_kind") == "topics" for c in selected):
            selected = [c for c in selected if c.get("note_kind") != "weekly"]
        # A broad topics/overview question can use the other academic summary
        # section when the requested section is absent in the admitted material.
        if not selected and section in {"02", "04"} and not weekly and not _DESCRIPTION.search(academic_text(question)):
            selected = [c for c in chunks if c["section_id"] == ("04" if section == "02" else "02")]
        quotes = []
        has_skills = any(chunk.get("note_kind") == "skills" for chunk in selected)
        for chunk in selected:
            if "reference_page" in chunk:
                if chunk["language"] != language:
                    continue
                if scoped == AcademicOperation.OUTCOMES:
                    requested = _outcome_kinds(question)
                    kind = chunk["note_kind"]
                    if (requested == {"objective"} and kind != "objective"
                            or kind == "objective" and "objective" not in requested
                            or requested == {"s"} and has_skills and kind != "skills"):
                        continue
                quotes.append((chunk, chunk["text"]))
            else:
                if weekly:
                    quotes.append((chunk, chunk["text"]))
                else:
                    quotes.extend((chunk, quote) for quote in _broad_quotes(chunk, scoped, question, language))
        if arabic:
            quotes.sort(key=lambda row: -len(re.findall(r"[\u0621-\u064a]", row[1])))
        groups.append(iter(quotes))
    return [row for turn in zip_longest(*groups) for row in turn if row is not None]


def answer(chunks, question, operation, arabic, *, limit=12, excerpt_pattern=None):
    seen = set()
    lines = []
    length = 0
    for chunk, quote in _answer_rows(chunks, question, operation, arabic):
        excerpt = " ".join(quote.split())
        if not 10 <= len(excerpt) <= 1200 or excerpt in seen:
            continue
        if excerpt_pattern and not excerpt_pattern.search(academic_text(excerpt)):
            continue
        seen.add(excerpt)
        cid, section = chunk["course_id"], chunk["section_id"]
        if "reference_page" in chunk:
            year, page = chunk["reference_version"], chunk["reference_page"]
            local = chunk.get("reference_origin") == "owner_supplied_original"
            reference = ("مرجع المشروع المقدم من المالك" if local else "مرجع جامعة الزيتونة") if arabic else (
                "owner-supplied project source" if local else "ZUJ")
            source = (f"ملخص المشروع، مقرر {cid}، قسم {section}، {reference} {year}، الصفحة {page}"
                      if arabic else f"RegisterGuard study note, course {cid}, section {section}, {reference} {year} reference PDF p. {page}")
            if chunk.get("reference_origin") == "owner_associated_project":
                locator = chunk.get("reference_locator", "project")
                source_section = chunk.get("source_section_id", section)
                if locator == "native_pdf":
                    where = f"صفحة المصدر التاريخي {page}" if arabic else f"historical source PDF p. {page}"
                elif locator == "native_docx_objectives":
                    where = "قسم الأهداف في المستند الأصلي" if arabic else "original DOCX, educational objectives"
                else:
                    where = f"صفحة المشروع {page}" if arabic else f"project PDF p. {page}"
                source = (f"ملخص المشروع، مقرر {cid}، قسم {source_section}، {where}، مصدر مرتبط بالمشروع"
                          if arabic else f"RegisterGuard study note, course {cid}, section {source_section}, {where}, owner-associated source")
        else:
            page = chunk["active_pdf_page"]
            rendering = arabic_rendering({**chunk, "quote": quote}) if arabic else None
            if rendering and (not isinstance(rendering, str) or not 10 <= len(rendering) <= 1200
                              or _PRIVATE.search(rendering) or any(p.search(rendering) for p in _INSTRUCTION_LIKE)):
                rendering = None
            if rendering:
                excerpt = rendering
            source = (f"معرفة المشروع، مقرر {cid}، قسم {section}، صفحة المشروع {page}"
                      if arabic else f"Project KB, course {cid}, section {section}, project page {page}")
            if rendering:
                source += "، ترجمة المشروع"
        line = f"- {excerpt} [{source}]"
        if length + len(line) > 4200:
            continue
        lines.append(line)
        length += len(line)
        if len(lines) == limit:
            break
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--publisher-references", type=Path)
    parser.add_argument("--reference-version", type=int, choices=(1, 2, 3, 4), default=1)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    check_private_path(args.out, root, new=True)
    index = build(root, args.publisher_references, reference_version=args.reference_version)
    raw = encode(index)
    with args.out.open("xb") as output:
        output.write(raw)
    print(json.dumps({"sha256": sha256(raw).hexdigest(), "candidates": index["candidate_count"],
                      "admitted": len(index["chunks"]), "courses": len({c["course_id"] for c in index["chunks"]}),
                      "excluded": index["exclusions"]}))


if __name__ == "__main__":
    main()
