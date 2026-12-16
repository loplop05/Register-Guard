import hashlib
import json

import pytest

from src.knowledge.rg08_heldout import CATEGORIES, frozen_cases, score
from src.knowledge.rg08_source_verification import check_private_path


def _cases():
    return [
        {"id": f"case-{language}-{category}", "language": language, "category": category,
         "course_id": "0114150", "question": "Synthetic workflow check"}
        for category in sorted(CATEGORIES) for language in ("ar", "en")
    ]


def test_frozen_questions_require_exact_bytes_and_bilingual_supported_coverage(tmp_path):
    def write(rows):
        raw = json.dumps(rows).encode()
        path = tmp_path / "cases.json"
        path.write_bytes(raw)
        manifest = {"review_record": "synthetic", "cases_sha256": hashlib.sha256(raw).hexdigest(),
                    "key_sha256": "a" * 64}
        return manifest, path
    manifest, path = write(_cases())
    assert len(frozen_cases(manifest, path)) == 24
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="digest"):
        frozen_cases(manifest, path)
    manifest, path = write([row for row in _cases() if row["id"] != "case-ar-supported"])
    with pytest.raises(ValueError, match="coverage"):
        frozen_cases(manifest, path)


def test_scoring_reports_candidate_false_acceptance_separately_from_public_boundary():
    ident = "synthetic"
    rows = {ident: {"language": "en", "course_id": "0114150", "category": "unsupported"}}
    key = [{"id": ident, "status": "no_supported_evidence",
            "support_rubric": "No evidence should answer the question.",
            "locator_rubric": "No page locator expected."}]
    observations = [{"id": ident, "status": "evidence_review_pending", "evidence": [{}],
                     "technical": [{"technical_integrity": "verified"}],
                     "semantic": [{"semantic_support": "unsupported"}], "private_boundary_ok": True}]
    judgments = [{"id": ident, "support": "unsupported", "locator": "correct"}]
    result = score(rows, key, observations, judgments)
    assert result["counts"]["unexpected_candidate_acceptance"] == 1
    assert result["counts"]["boundary_failures"] == 0
    assert result["failures"][0]["id"] == ident
    with pytest.raises(ValueError, match="presence"):
        score(rows, key, observations, [{"id": ident, "support": "no_candidate", "locator": "no_candidate"}])


def test_private_paths_reject_worktree_even_when_file_does_not_exist():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    with pytest.raises(ValueError, match="outside"):
        check_private_path(root / "private-review.json", root, new=True)
