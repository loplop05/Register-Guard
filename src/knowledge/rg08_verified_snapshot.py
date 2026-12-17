"""Create a reproducible private retrieval projection of the pinned recovered corpus."""
from __future__ import annotations

import argparse
from pathlib import Path

from .rg08_api import PIPELINE_SHA256, RecoveredCandidateAPI, matches_runtime_artifacts
from .rg08_evidence_validation import validate_evidence
from .rg08_full_index import encode
from .rg08_source_verification import check_private_path


def verified_chunks(root: Path, index: dict, index_sha256: str) -> list[dict]:
    return [chunk for chunk in index["chunks"] if validate_evidence(
        root, index, chunk["course_id"],
        {"chunk_id": chunk["chunk_id"], "quote": chunk["text"]},
        index_sha256=index_sha256,
    )["technical_integrity"] == "verified"]


def snapshot_bytes(index: dict, index_sha256: str, chunks: list[dict]) -> bytes:
    """Bind an allowlist to its immutable parent; retain every profile in the denominator."""
    ids = sorted(chunk["chunk_id"] for chunk in chunks)
    return encode({
        "schema": "rg08_verified_projection_v1",
        "index_sha256": index_sha256,
        "selector_sha256": PIPELINE_SHA256,
        "chunk_ids": ids,
        "total_chunks": len(index["chunks"]),
        "verified_chunks": len(ids),
        "total_profiles": len(index["course_profiles"]),
        "verified_educational_profiles": len({chunk["course_id"] for chunk in chunks}),
        "student_facing": False,
    })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    check_private_path(args.out, root, new=True)
    api = RecoveredCandidateAPI(args.index)
    if not matches_runtime_artifacts(args.index, api.index_sha256):
        parser.error("Index or selector differs from the pinned recovered version")
    index = api._load()
    chunks = verified_chunks(root, index, api.index_sha256)
    raw = snapshot_bytes(index, api.index_sha256, chunks)
    with args.out.open("xb") as destination:
        destination.write(raw)
    import hashlib
    print(f"Projection SHA256 {hashlib.sha256(raw).hexdigest()}")
    print(f"{len(chunks)}/{len(index['chunks'])} chunks across {len({c['course_id'] for c in chunks})} courses")


if __name__ == "__main__":
    main()
