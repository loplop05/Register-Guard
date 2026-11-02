# Knowledge Module — RegisterGuard

**Owner:** Khaled
**Module:** `src/knowledge/`
**Study plan:** Al-Zaytoonah University of Jordan, Artificial Intelligence, 2023/2024
**RG-07 status:** Implemented locally and validated; team integration pending.
**RG-08 status:** Syllabus collection, ingestion, retrieval, and agent integration pending.

## Responsibilities and safety boundary

This module resolves reviewed course references to canonical seven-digit course IDs and will later provide syllabus-grounded retrieval. It **never determines registration eligibility**. The deterministic Core owned by Ammar checks prerequisites, 90-completed-credit and department-approval requirements, Military Science's final-semester rule, exemptions, and other enrollment conditions.

RG-07 does not extract course names from whole student messages, guess an unknown ID, or perform fuzzy/semantic matching. Abdullah's Intake must extract a **complete course reference** and call the matcher, handling `ambiguous` and `not_found` with clarification rather than guessing.

## RG-07 files

| Path | Purpose |
|---|---|
| `src/knowledge/course_matcher.py` | Deterministic matcher and public Python API. |
| `src/knowledge/test_course_matcher.py` | Permanent `unittest` regression suite. |
| `data/plan/courses.csv` | Canonical 61-course catalog, including reviewed Arabic names and IDs. |
| `data/plan/course_aliases.csv` | Reviewed student terms and proposed English matching names. |
| `data/plan/RG07_ALIAS_REVIEW.md` | Alias provenance, proposed English translations, and review notes. |
| `data/plan/prerequisites.csv` | Course prerequisites used by the Core, **not** by the matcher. |

At the current snapshot, `course_aliases.csv` has 194 entries covering all 61 courses. English full-name translations are **project matching names, not necessarily official university titles**. `verified` for an alias means accepted for the RegisterGuard project. The `source_ref` values distinguish student-confirmed aliases and project-suggested translations/aliases. University-required and university-elective course names can be Arabic-only.

## Public Python API for Abdullah

```python
from src.knowledge.course_matcher import match_course

result = match_course("التعلم الالي")
# {
#   "status": "matched",
#   "course_id": "0142232",
#   "course_name": "التعلم الآلي",
#   "match_type": "exact_name",
#   "source_ref": "student_study_plan_p2",
#   "candidates": []
# }

alias_result = match_course("ML 1")
# alias_result["status"] == "matched"
# alias_result["course_id"] == "0142232"
```

The public signature is:

```python
match_course(
    reference: str,
    *,
    catalog_path: str | pathlib.Path | None = None,
    aliases_path: str | pathlib.Path | None = None,
) -> MatchResult
```

`reference` must be a **single complete** course ID, official Arabic name, or reviewed alias. It must not be a full student sentence. `catalog_path` and `aliases_path` are optional overrides intended mainly for controlled fixtures and validation; normal callers should omit both. A custom catalog will not silently load the project's default aliases unless an alias path is explicitly passed.

### Response contract

| Field | Meaning |
|---|---|
| `status` | `matched`, `ambiguous`, or `not_found`. |
| `course_id` | Canonical seven-character ID only when `matched`; otherwise `None`. |
| `course_name` | Official Arabic catalog name when `matched`. |
| `match_type` | `course_id`, `exact_name`, or `alias` when `matched`. |
| `source_ref` | Source identifier for the winning catalog record or alias when `matched`. |
| `candidates` | Candidate records (course ID, name, match type, source) when `ambiguous`; otherwise empty. |

A seven-digit ID is kept as a **string**, preserving leading zeros. Arabic and Persian digits, Arabic diacritics, certain alef variants, case, and repeated spacing are normalized. Matching remains exact after normalization; no unreviewed guess is made.

### Intake integration pattern (for Abdullah; not implemented here)

```python
from src.knowledge.course_matcher import match_course


def resolve_for_intake(extracted_reference: str) -> str | None:
    result = match_course(extracted_reference)
    if result["status"] == "matched":
        return result["course_id"]
    if result["status"] == "ambiguous":
        # Ask the student to choose among result["candidates"].
        return None
    # Ask for the complete ID or name when status == "not_found".
    return None
```

The Intake should preserve the distinction between completed and desired courses. It must not silently accept `None` as a completed/desired course; instead it should request clarification. Only **resolved course IDs** go into the Core request. Resolve relevant student-reported conditions (credits, department approval, final-semester status, placements) via the shared contracts agreed with Ammar; none are decided by the matcher.

### Fail-closed behavior and errors

- `matched`: one reviewed catalog course identified.
- `ambiguous`: two or more different course IDs share the same normalized reference; ask for clarification and display candidates.
- `not_found`: no reviewed match, or blank/unreviewed reference; do not fabricate a course ID.
- Invalid non-string input raises `TypeError`.
- Invalid CSV schema, IDs, duplicate IDs, missing source references, or broken verified alias references raise `ValueError`. An explicitly specified missing alias file raises `FileNotFoundError`.
- The Agent must catch unexpected data-loading errors, log technical detail for developers, and show a safe user-facing error; it must not turn an error into `eligible`.

## Tests and current validation

Run from the project root in the Python 3.11 virtual environment:

```powershell
python -m unittest src.knowledge.test_course_matcher -v
```

As of **2026-11-02**, the repository files copied to Khaled's local branch passed **30 automated test methods** (`OK`). An earlier corrected matcher also passed 139 scoped regression checks. The 30-method suite includes full catalog ID/name coverage, verified aliases, ambiguity, normalization, invalid inputs, source reference enforcement, and custom-catalog isolation.

These results **do not** prove complete Agent integration, university certification of aliases, course eligibility, or the future RAG service. Re-run tests after changing `course_matcher.py`, `courses.csv`, or `course_aliases.csv`.

## RG-08 — Planned syllabus retrieval

RG-08 will ingest reviewed syllabi, including **Arabic and English** documents, and return sourced course-content evidence. Source metadata should include canonical course ID, year/version, document reference, and page/section when available. Syllabus evidence may explain course subjects and objectives; it **must not override** the 2023/2024 academic plan or deterministic Core decisions. Integration with Abdullah's Evidence Agent remains pending.

## Team handoff

- **Khaled:** maintain catalog/alias provenance, RG-07 module and tests; develop RG-08 and publish stable interfaces.
- **Abdullah:** integrate the matcher into Intake only after agreeing the API; handle missing/ambiguous references without guesses; defer final RAG wiring until the RG-08 interface is delivered.
- **Ammar:** own shared contracts, academic-rule execution, and deterministic eligibility. RG-07 is not an eligibility checker.

Record any completed integration tests and outstanding tasks in `data/plan/KHALED_REGISTERGUARD_HANDOFF.md` before submitting the RG-07/RG-08 PR. Avoid adding RG-07 work to the earlier academic-data PR #5; use the feature branch `feat/khaled-course-matcher-rag`.
