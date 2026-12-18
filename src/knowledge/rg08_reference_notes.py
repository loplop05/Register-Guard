"""Version-bound RegisterGuard study notes derived from publisher references."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import urlsplit

import pymupdf

from .academic_request import academic_text
from .rg08_project_kb import POLICY, read_json
from .rg08_semantic_validation import _INSTRUCTION_LIKE

MANIFEST = Path("data/knowledge/metadata/rg08_reference_notes.json")
MANIFEST_V2 = MANIFEST.with_name("rg08_reference_notes_v2.json")
MANIFEST_V3 = MANIFEST.with_name("rg08_reference_notes_v3.json")
_SECTIONS = {"description": "02", "topics": "04", "outcomes": "03", "skills": "03", "activities": "06"}
_PRIVATE = re.compile(r"https?://|file://|[a-f0-9]{64}|(?:^|\s)[a-z]:[\\/]|\S+@\S+", re.I)


def _normalized(text):
    return " ".join(academic_text(text).split())


def permitted(metadata):
    rights = metadata.get("source_use_authorization") or {}
    return all(rights.get(key) is not False for key in ("local_display", "student_facing", "informational_display"))


def matches_file(reference_dir, course_id, digest):
    if not re.fullmatch(r"[0-9]{7}", course_id):
        return False
    path = (reference_dir / f"{course_id}.pdf").resolve()
    if path.parent != reference_dir or path.stat().st_size > 3_000_000:
        return False
    return hashlib.sha256(path.read_bytes()).hexdigest() == digest


def _identity_entry(pages, identity_page, course_id, title):
    if not 1 <= identity_page <= len(pages):
        return None
    title = re.escape(_normalized(title))
    code = rf"(?<!\d){course_id}(?!\d)"
    return re.search(rf"(?:{code}.{{0,60}}{title}|{title}.{{0,60}}{code})", pages[identity_page - 1])


def manifest_path(version):
    return {1: MANIFEST, 2: MANIFEST_V2, 3: MANIFEST_V3}[version]


def _reviewed_visual_region(pdf, entry):
    """Recheck the exact rendered row whose printed identity was visually inspected."""
    visual = entry["visual_identity"]
    if not 1 <= entry["identity_page"] <= len(pdf):
        raise ValueError("Reviewed identity page is outside its document.")
    page = pdf[entry["identity_page"] - 1]
    rect = pymupdf.Rect(visual["rect"])
    if rect.is_empty or not page.rect.contains(rect):
        raise ValueError("Reviewed identity region is outside its source page.")
    rendered = page.get_pixmap(clip=rect, matrix=pymupdf.Matrix(2, 2), alpha=False)
    if hashlib.sha256(rendered.samples).hexdigest() != visual["render_sha256"]:
        raise ValueError("Reviewed identity region does not match.")
    region = _normalized(page.get_text(clip=rect))
    if not _identity_entry([region], 1, visual["extracted_code"], visual["extracted_title"]):
        raise ValueError("Reviewed identity text anchor does not match.")
    return region


def build(root, reference_dir, profiles, metadata, *, version=1):
    """Verify the exact publisher version and compile only the project-authored notes."""
    reference_dir = reference_dir.resolve()
    if reference_dir.is_relative_to(root.resolve()):
        raise ValueError("Publisher reference files must be outside the worktree.")
    manifest = read_json(root / manifest_path(version))
    if (manifest.get("schema") != "rg08_reference_notes_v1"
            or manifest.get("scope") != "local_informational_project_authored"):
        raise ValueError("Invalid informational reference manifest.")
    rows = []
    bindings = {}
    for cid, entry in sorted(manifest["courses"].items()):
        if cid not in profiles or profiles[cid]["status"] != "candidate_content" or not permitted(metadata[cid]):
            raise ValueError(f"Course outside the permitted reference scope: {cid}")
        url = urlsplit(entry.get("url", ""))
        digest = entry["sha256"]
        local_original = entry.get("source_kind") == "owner_supplied_original"
        if local_original:
            original = metadata[cid].get("source") or {}
            if (version < 2 or original.get("sha256") != digest
                    or original.get("original_course_id") != cid):
                raise ValueError(f"Owner-supplied reference lacks its original binding for {cid}")
        elif url.scheme != "https" or url.netloc != "www.zuj.edu.jo" or not url.path.endswith(".pdf"):
            raise ValueError(f"Invalid publisher URL for {cid}")
        if (not re.fullmatch(r"[a-f0-9]{64}", digest)
                or not re.fullmatch(r"20[0-9]{2}/20[0-9]{2}", entry["version"])
                or not matches_file(reference_dir, cid, digest)):
            raise ValueError(f"Unverified publisher reference for {cid}")
        region = None
        with pymupdf.open(reference_dir / f"{cid}.pdf") as pdf:
            pages = [_normalized(page.get_text()) for page in pdf]
            if "visual_identity" in entry:
                if version != 3 or local_original or entry.get("printed_course_id") != cid:
                    raise ValueError(f"Invalid reviewed visual reference for {cid}")
                region = _reviewed_visual_region(pdf, entry)
        identity_page = entry["identity_page"]
        printed_id = entry.get("printed_course_id", cid)
        if printed_id != cid and (version < 2 or len(printed_id) != 6 or printed_id.zfill(7) != cid):
            raise ValueError(f"Unresolved printed course identity for {cid}")
        identity = _identity_entry(pages, identity_page, printed_id, entry["identity_title"]) if region is None else None
        if identity is None and region is None:
            raise ValueError(f"Publisher identity could not be checked for {cid}")
        kinds = {note["kind"] for note in entry["notes"]}
        if len(kinds) != len(entry["notes"]) or not kinds & {"description", "topics"}:
            raise ValueError(f"Missing or duplicate educational note for {cid}")
        for note in entry["notes"]:
            page = note["page"]
            section = pages[page - 1] if 1 <= page <= len(pages) else ""
            if region is not None:
                section = region if page == identity_page else ""
            elif identity_page > 1:
                # A collection page does not confer scope to neighbouring entries.
                section = (re.split(r"\bprerequisite\s*-\s*co\s*-\s*requisite\b",
                                    section[identity.end():], maxsplit=1)[0] if page == identity_page else "")
            if not note["anchors"] or not all(_normalized(anchor) in section for anchor in note["anchors"]):
                raise ValueError(f"Reference section anchor mismatch for {cid}")
            for language in ("en", "ar"):
                text = note[language].strip()
                if (not 20 <= len(text) <= 1000 or bool(re.search(r"[\u0621-\u064a]", text)) != (language == "ar")
                        or _PRIVATE.search(text) or POLICY.search(text)
                        or any(pattern.search(text) for pattern in _INSTRUCTION_LIKE)):
                    raise ValueError(f"Unsafe or malformed reference note for {cid}")
                row = {
                    "course_id": cid, "section_id": _SECTIONS[note["kind"]], "text": text,
                    "language": language, "note_kind": note["kind"],
                    "reference_page": page, "reference_version": entry["version"],
                    "official_university_document": False, "content_scope": "project_authored_reference_note",
                    "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
                }
                if local_original:
                    row["reference_origin"] = "owner_supplied_original"
                rows.append(row)
        bindings[cid] = digest
    return rows, bindings
