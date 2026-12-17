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

SELECTOR_PATH = Path(selector.__file__)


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
                  comparison_metadata: Path | None = None) -> dict:
    chunks = defaultdict(list)
    for chunk in index["chunks"]:
        chunks[chunk["course_id"]].append(chunk)
    courses = {}
    for cid, profile in sorted(index["course_profiles"].items()):
        digest = profile.get("metadata_sha256", "")
        problems = Counter()
        sections = Counter()
        for chunk in chunks[cid]:
            evidence = {key: value for key, value in chunk.items() if key in EVIDENCE_FIELDS}
            evidence["quote"] = chunk["text"]
            result = validate_evidence(root, index, cid, evidence, index_sha256=index_sha256)
            if result["technical_integrity"] == "verified":
                sections[chunk["section_id"]] += 1
            else:
                problems.update(result["reasons"])
        current = root / "data/knowledge/metadata"
        _, metadata_problems = _load_metadata(root, cid, digest)
        row = dict(profile=profile["status"], chunks=len(chunks[cid]),
                   metadata=metadata_status(current, cid, digest),
                   metadata_problems=metadata_problems, verified_sections=dict(sections),
                   reasons=dict(problems))
        if comparison_metadata is not None:
            row["comparison_metadata"] = metadata_status(comparison_metadata, cid, digest)
        courses[cid] = row
    return {"structure": check(index), "courses": courses}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--selector-sha256", required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--comparison-metadata", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(SELECTOR_PATH.read_bytes()).hexdigest() != args.selector_sha256:
        parser.error("Selector fingerprint mismatch")
    index = load_verified_index(args.index, args.index_sha256)
    print(json.dumps(inspect_index(args.root, index, args.index_sha256,
                                   args.comparison_metadata), indent=2))


if __name__ == "__main__":
    main()
