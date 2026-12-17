"""Check a pinned RG08 artifact offline and report source binding diagnostics.

Output contains only course IDs, counts and validation reasons.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from . import rg08_retrieval_first_probe as selector
from .rg08_evidence_validation import EVIDENCE_FIELDS, _load_metadata, validate_evidence
from .rg08_full_index import check
from .rg08_source_verification import check_private_path

SELECTOR_PATH = Path(selector.__file__)

_REASON_GROUPS = {
    "metadata_section_not_allowed": "retrieval_eligibility",
    "metadata_section_course_mismatch": "section_association",
    "metadata_section_ambiguous": "section_association",
    "source_course_identity_unverified": "identity_or_equivalence",
    "recorded_original_course_mismatch": "identity_or_equivalence",
    "original_source_course_conflict": "identity_or_equivalence",
    "original_source_hash_conflict": "original_fingerprint",
    "chunk_original_source_hash_mismatch": "original_fingerprint",
    "content_scope_not_independently_mappable": "unverified_content_scope",
    "active_source_missing": "missing_active_pdf",
    "metadata_root_pdf_hash_mismatch": "metadata_root_fingerprint",
    "metadata_root_pdf_hash_invalid": "metadata_root_fingerprint",
}


def reason_group(reason: str) -> str:
    if reason in _REASON_GROUPS:
        return _REASON_GROUPS[reason]
    if "hash" in reason and ("active" in reason or "pdf" in reason):
        return "active_fingerprint"
    if "page" in reason or "locator" in reason:
        return "page_or_locator"
    if reason.startswith("metadata_"):
        return "metadata"
    return "other_validation"


def observed_originals(manifests: list[Path]) -> dict[str, dict[str, str]]:
    """Use supplied file locations as observations, separate from decisions."""
    inventory: dict[str, dict[str, str]] = defaultdict(dict)
    for manifest in manifests:
        entries = json.loads(manifest.read_text(encoding="utf-8-sig"))["entries"]
        for entry in entries:
            path = Path(entry["original_path"])
            if not path.is_absolute():
                raise ValueError("Original inventory uses absolute paths")
            try:
                with path.open("rb") as source:
                    actual = hashlib.file_digest(source, "sha256").hexdigest()
                status = "observed"
            except FileNotFoundError:
                actual, status = "", "missing"
            except OSError:
                actual, status = "", "unreadable"
            digest = entry["original_sha256"]
            observed = "matches_inventory_pin" if actual == digest else (
                "differs_from_inventory_pin" if status == "observed" else status
            )
            key = entry["course_id"]
            # A valid copy remains available when a second recorded path is missing.
            if inventory[key].get(digest) != "matches_inventory_pin":
                inventory[key][digest] = observed
    return inventory


def load_verified_index(path: Path, expected_sha256: str) -> dict:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("Index fingerprint mismatch")
    index = json.loads(raw)
    check(index)
    return index


def metadata_status(directory: Path, course_id: str, expected: str) -> str:
    path = directory / f"{course_id}.json"
    if not path.is_file():
        return "missing"
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() == expected:
        return "exact"
    if any(hashlib.sha256(data).hexdigest() == expected
           for data in (lf, lf.replace(b"\n", b"\r\n"))):
        return "line_endings_only"
    return "mismatch"


def inspect_index(root: Path, index: dict, index_sha256: str,
                  comparison_metadata: Path | None = None, *,
                  details: list[dict] | None = None,
                  originals: dict[str, dict[str, str]] | None = None) -> dict:
    chunks = defaultdict(list)
    for chunk in index["chunks"]:
        chunks[chunk["course_id"]].append(chunk)
    courses = {}
    root_causes = Counter()
    rejected = 0
    for cid, profile in sorted(index["course_profiles"].items()):
        digest = profile.get("metadata_sha256", "")
        problems = Counter()
        sections = Counter()
        current = root / "data/knowledge/metadata"
        metadata, metadata_problems = _load_metadata(root, cid, digest)
        recorded_original = None
        if metadata is not None and not metadata_problems:
            for field in ("source", "original_source"):
                binding = metadata.get(field)
                if isinstance(binding, dict) and binding.get("sha256"):
                    recorded_original = binding["sha256"]
                    break
        for chunk in chunks[cid]:
            evidence = {key: value for key, value in chunk.items() if key in EVIDENCE_FIELDS}
            evidence["quote"] = chunk["text"]
            result = validate_evidence(root, index, cid, evidence, index_sha256=index_sha256)
            if result["technical_integrity"] == "verified":
                sections[chunk["section_id"]] += 1
            else:
                rejected += 1
                problems.update(result["reasons"])
            groups = sorted({reason_group(reason) for reason in result["reasons"]})
            root_causes.update(groups)
            if details is not None:
                original_state = (originals or {}).get(cid, {}).get(
                    chunk.get("original_source_sha256") or recorded_original,
                    "no_matching_inventory_binding",
                )
                details.append({key: result[key] for key in (
                    "chunk_id", "course_id", "section_id", "active_pdf_page",
                    "technical_integrity", "reasons", "source_use_authorization",
                    "human_approval", "release_eligible",
                )} | {"root_causes": groups, "original_observation": original_state})
        row = dict(profile=profile["status"], chunks=len(chunks[cid]),
                   metadata=metadata_status(current, cid, digest),
                   metadata_problems=metadata_problems, verified_sections=dict(sections),
                   reasons=dict(problems))
        if comparison_metadata is not None:
            row["comparison_metadata"] = metadata_status(comparison_metadata, cid, digest)
        courses[cid] = row
    return {"structure": check(index), "index_sha256": index_sha256,
            "verified_chunks": len(index["chunks"]) - rejected, "rejected_chunks": rejected,
            "root_cause_chunk_counts": dict(root_causes), "courses": courses}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--selector-sha256", required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--comparison-metadata", type=Path)
    parser.add_argument("--details-out", type=Path, help="Write the per-chunk report outside all worktrees.")
    parser.add_argument("--original-inventory", action="append", default=[], type=Path)
    args = parser.parse_args()
    details = [] if args.details_out else None
    if args.details_out:
        check_private_path(args.details_out, args.root, new=True)
    if hashlib.sha256(SELECTOR_PATH.read_bytes()).hexdigest() != args.selector_sha256:
        parser.error("Selector fingerprint mismatch")
    index = load_verified_index(args.index, args.index_sha256)
    result = inspect_index(args.root, index, args.index_sha256, args.comparison_metadata,
                           details=details, originals=observed_originals(args.original_inventory))
    if args.details_out:
        with args.details_out.open("x", encoding="utf-8") as output:
            json.dump({**result, "chunks": details}, output, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
