"""Validate operator-provisioned local display decisions against exact course sources."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re

import pymupdf

from .rg08_api import INDEX_SHA256, PIPELINE_SHA256

_COURSE = re.compile(r"[0-9]{7}")
_HASH = re.compile(r"[0-9a-f]{64}")
_SECTIONS = {"02", "03"}
_FIELDS = {
    "course_id", "approved", "scope", "reviewer", "decision_id", "approved_at", "expires_at",
    "original_path", "original_sha256", "active_sha256", "sections",
}


@dataclass(frozen=True)
class LocalDisplayScope:
    active_sha256: str
    original_sha256: str
    original_pages: dict[str, tuple[int, ...]]


def _external_file(root: Path, name: str) -> Path:
    path = Path(name)
    if not path.is_absolute():
        raise ValueError("Use an absolute local file path")
    path = path.resolve(strict=True)
    if path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("Use an operator file outside the checkout")
    return path


def _decision_active(entry: dict) -> bool:
    now = datetime.now(timezone.utc)
    return (
        entry["approved"] is True and entry["scope"] == "local_internal_display"
        and all(isinstance(entry[key], str) and 0 < len(entry[key].strip()) <= 160
                for key in ("reviewer", "decision_id"))
        and datetime.fromisoformat(entry["approved_at"]) <= now < datetime.fromisoformat(entry["expires_at"])
    )


def _matches_section(row: dict, cid: str, filename: str, source_hash: str, pages: list[int]) -> bool:
    expected = (pages, filename, source_hash)
    bindings = (
        (row.get("source_pages"), row.get("source_file"), row.get("original_source_sha256")),
        (row.get("citation_original_page_numbers"), row.get("citation_source_file"), row.get("citation_original_sha256")),
    )
    return (
        row.get("retrieval_allowed") is True
        and row.get("citation_course_id", cid) == cid and row.get("original_pages", pages) == pages
        and expected in bindings
        and all(all(value is None or value == wanted for value, wanted in zip(binding, expected))
                for binding in bindings)
    )


def _bound_scope(root: Path, entry: dict) -> LocalDisplayScope | None:
    course_id = entry["course_id"]
    original_sha, active_sha = entry["original_sha256"], entry["active_sha256"]
    sections = entry["sections"]
    if (not _COURSE.fullmatch(course_id) or not _HASH.fullmatch(original_sha) or not _HASH.fullmatch(active_sha)
            or not isinstance(sections, dict) or not sections or set(sections) - _SECTIONS
            or not _decision_active(entry)):
        return None
    kb = root / "data" / "knowledge"
    metadata = json.loads((kb / "metadata" / f"{course_id}.json").read_text(encoding="utf-8-sig"))
    source = metadata.get("source", {})
    original = metadata.get("original_source", {})
    if not isinstance(source, dict) or not isinstance(original, dict):
        return None
    adaptation = metadata["project_adaptation"]
    original_id = source.get("original_course_id") or original.get("original_course_id")
    filename = source.get("original_filename") or original.get("filename")
    equivalent = (metadata.get("source_alignment") or {}).get("source_to_catalog_equivalence_established") is True
    recorded_hash = source.get("sha256") or original.get("sha256")
    if (metadata["course_id"] != course_id or metadata.get("canonical_course_id", course_id) != course_id
            or (original_id != course_id and not equivalent)
            or original.get("original_course_id") not in (None, original_id)
            or not filename or recorded_hash != original_sha or original.get("sha256") not in (None, original_sha)
            or adaptation["active_pdf_sha256"] != active_sha or adaptation["not_official_syllabus"] is not True):
        return None
    original_file = _external_file(root, entry["original_path"])
    active_file = (kb / "raw" / f"{course_id}.pdf").resolve(strict=True)
    if not active_file.is_relative_to(root.resolve()) or sha256(active_file.read_bytes()).hexdigest() != active_sha:
        return None
    original_bytes = original_file.read_bytes()
    if sha256(original_bytes).hexdigest() != original_sha:
        return None
    if Path(filename).suffix.casefold() == ".pdf":
        with pymupdf.open(stream=original_bytes, filetype="pdf") as pdf:
            page_count = pdf.page_count
    else:
        # DOCX locators use the recorded page map of the rendered document.
        page_count = source.get("physical_docx_rendered_page_count") or original.get("page_count")
    if type(page_count) is not int or not 1 <= page_count <= 999:
        return None
    bindings = {}
    for section, pages in sections.items():
        if (not isinstance(pages, list) or not 1 <= len(pages) <= 10
                or any(type(page) is not int or not 1 <= page <= page_count for page in pages)
                or pages != sorted(set(pages))):
            return None
        matches = [row for row in metadata["rag_sections"] if row.get("section_id") == section]
        if len(matches) != 1:
            return None
        row = matches[0]
        if not _matches_section(row, course_id, filename, original_sha, pages):
            return None
        bindings[section] = tuple(pages)
    return LocalDisplayScope(active_sha, original_sha, bindings)


def configured_local_scopes(root: Path, course_id: str | None = None) -> dict[str, LocalDisplayScope]:
    setting = os.getenv("RG08_LOCAL_DISPLAY_MANIFEST")
    if not setting or os.getenv("RG_ADVISOR_MESSAGING") != "local":
        return {}
    try:
        with _external_file(root, setting).open("rb") as stream:
            raw = stream.read(256_001)
        if len(raw) > 256_000:
            return {}
        manifest = json.loads(raw)
        if (set(manifest) != {"version", "index_sha256", "pipeline_sha256", "entries"}
                or type(manifest["version"]) is not int or manifest["version"] != 1
                or manifest["index_sha256"] != INDEX_SHA256 or manifest["pipeline_sha256"] != PIPELINE_SHA256
                or not isinstance(manifest["entries"], list) or not 1 <= len(manifest["entries"]) <= 61):
            return {}
    except (KeyError, TypeError, ValueError, OSError, UnicodeError):
        return {}

    decisions = {}
    duplicate_courses = set()
    for entry in manifest["entries"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("course_id"), str):
            continue
        cid = entry["course_id"]
        if course_id is not None and cid != course_id:
            continue
        if cid in decisions:
            duplicate_courses.add(cid)
        decisions[cid] = entry
    scopes = {}
    for cid, entry in decisions.items():
        if cid not in duplicate_courses and set(entry) == _FIELDS:
            try:
                scope = _bound_scope(root, entry)
                if scope is not None:
                    scopes[cid] = scope
            except (AttributeError, KeyError, TypeError, ValueError, OSError, RuntimeError, UnicodeError):
                # A stale course entry must not disable another authorized course.
                continue
    return scopes
