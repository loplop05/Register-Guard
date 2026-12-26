"""Acquire fingerprint-bound references without replacing local originals."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from src.knowledge.rg08_project_information import build
from src.knowledge.rg08_reference_notes import manifest_path
from src.knowledge.rg08_project_kb import read_json


MAX_BYTES = 3_000_000


def publisher_url(url: str) -> bool:
    parsed = urlsplit(url)
    return parsed.scheme == "https" and parsed.netloc == "www.zuj.edu.jo" and parsed.path.endswith(".pdf")


def verify_bytes(raw: bytes, digest: str, extension=".pdf") -> None:
    signatures = {".pdf": b"%PDF-", ".docx": b"PK\x03\x04", ".jpeg": b"\xff\xd8"}
    if (extension not in signatures or not raw.startswith(signatures[extension])
            or len(raw) > MAX_BYTES or hashlib.sha256(raw).hexdigest() != digest):
        raise ValueError("Reference does not match its recorded document fingerprint.")


def acquire(root: Path, destination: Path, originals: Path | None, version: int) -> None:
    destination = destination.resolve()
    if destination.is_relative_to(root.resolve()):
        raise ValueError("Reference directory must be outside the worktree.")
    destination.mkdir(parents=True, exist_ok=True)
    manifest = read_json(root / manifest_path(version))
    for cid, entry in sorted(manifest["courses"].items()):
        extension = entry.get("extension", ".pdf")
        if extension not in {".pdf", ".docx", ".jpeg"}:
            raise ValueError(f"Invalid reference format for {cid}")
        path = destination / f"{cid}{extension}"
        if path.resolve().parent != destination:
            raise ValueError(f"Unexpected reference path for {cid}.")
        if path.exists():
            raw = path.read_bytes()
        elif entry.get("source_kind") in {"owner_supplied_original", "owner_associated_project"}:
            if originals is None:
                raise ValueError(f"Provide the authorized original {path.name} using --originals.")
            raw = (originals / path.name).read_bytes()
        else:
            url = entry["url"]
            if not publisher_url(url):
                raise ValueError(f"Unexpected publisher URL for {cid}.")
            with urlopen(Request(url, headers={"User-Agent": "RegisterGuard source verification"}), timeout=30) as response:
                if not publisher_url(response.geturl()):
                    raise ValueError(f"Unexpected publisher redirect for {cid}.")
                raw = response.read(MAX_BYTES + 1)
        verify_bytes(raw, entry["sha256"], extension)
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(raw)
    # Verify the complete source identity, permissions, anchors and note bindings.
    projection = build(root, destination, reference_version=version)
    print(f"Verified {len(projection['reference_bindings'])} references for manifest version {version}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--originals", type=Path)
    parser.add_argument("--reference-version", type=int, choices=(1, 2, 3, 4), default=4)
    args = parser.parse_args()
    acquire(Path(__file__).resolve().parents[1], args.destination, args.originals, args.reference_version)


if __name__ == "__main__":
    main()
