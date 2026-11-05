# RG-07 — Course Matcher | Team Handoff

- **Project:** RegisterGuard
- **Owner:** Khaled
- **Date:** 2026-11-02
- **Status:** RG-07 merged into integration/Ammar; 69 project tests passed locally on 2026-11-04; further integration improvements tracked separately
- **Module:** `src/knowledge/`
- **Reviewers:** Ammar (Core / Contracts / integration) and Abdullah (Agent / Intake)

## 1. Delivery and Pull Request

- **Task:** RG-07 — deterministic course reference matching.
- **Source branch:** `feat/khaled-course-matcher-rag`
- **Baseline implementation commit:** `0f0d315` — `feat(knowledge): implement RG-07 course matcher and reviewed aliases`
- **PR #6:** https://github.com/loplop05/Register-Guard/pull/6
- **Dependency — Academic Data PR #5:** https://github.com/loplop05/Register-Guard/pull/5
- **PR #6 status:** RG-07 is incorporated into integration/Ammar (commit 0f0d315).
- **Integration validation:** 69 project tests passed locally on 2026-11-04; remaining follow-up items are tracked separately.

This handoff is **specific to RG-07**. The separate `data/plan/KHALED_REGISTERGUARD_HANDOFF.md` covers Academic Data / PR #5, not this module. RG-08 will receive its own independent handoff.

## 2. What RG-07 Delivers

A deterministic, non-LLM matcher that resolves **one complete** reviewed course reference to a canonical seven-digit course ID:

- Exact seven-digit course IDs, preserving leading zeros.
- Canonical Arabic names from the approved project catalog.
- Reviewed Arabic and English aliases (including common student abbreviations).
- Normalization of Arabic diacritics, common alef variants, Arabic/Persian digits, English letter case, punctuation, and repeated whitespace.
- Three explicit outcomes: `matched`, `ambiguous`, `not_found`.
- Source provenance via `source_ref` and a candidate list when references are ambiguous.
- Fail-closed data validation and regression tests.

**Catalog snapshot:** 61 courses; 194 normalized-unique alias rows covering all 61 courses; English full-name proposals for all 61 courses. Alias `verified` means **accepted for RegisterGuard's project matching**, *not* officially certified by the university. Provenance is recorded as `project_confirmed_student_aliases`, `project_suggested_english_translation`, or `project_suggested_aliases`. Consult `data/plan/RG07_ALIAS_REVIEW.md` before treating any English name as official.

**Not included:** Extracting course references from full conversational messages; fuzzy/semantic matching; checking prerequisites or registration eligibility; applying credit-hour, departmental approval, Military Science, exemption, or elective rules; syllabus ingestion or RAG. Those responsibilities stay in the Agent/Core or in the future RG-08 module.

## 3. Delivered Files

| Path | Responsibility |
|---|---|
| `src/knowledge/course_matcher.py` | Public matcher implementation and result types. |
| `src/knowledge/test_course_matcher.py` | 30 `unittest` regression test methods. |
| `src/knowledge/README.md` | Persistent module API documentation and integration examples. |
| `data/plan/course_aliases.csv` | Student-confirmed and project-proposed aliases with provenance. |
| `data/plan/RG07_ALIAS_REVIEW.md` | English-name review and alias terminology notes. |
| `src/knowledge/RG07_HANDOFF.md` | **This RG-07-only delivery and integration handoff.** |

**Inputs owned by Academic Data / PR #5:** `data/plan/courses.csv` is the canonical source for the 61 course IDs and Arabic names; `data/plan/prerequisites.csv` and `data/plan/academic_rules.json` belong to academic-rule checking, **not** matching. The separate `prerequisite_review_status` coverage field is not an eligibility verdict and is not part of the matcher result.

## 4. Stable Public API for Abdullah

Import directly from the repository root:

```python
from src.knowledge.course_matcher import match_course

result = match_course("ML 1")
assert result["status"] == "matched"
assert result["course_id"] == "0142232"

arabic_result = match_course("التعلم الالي")
assert arabic_result["course_id"] == "0142232"
```

**Signature:**

```python
match_course(
    reference: str,
    *,
    catalog_path: str | pathlib.Path | None = None,
    aliases_path: str | pathlib.Path | None = None,
) -> MatchResult
```

Both path overrides are optional and mainly intended for controlled validation. An explicitly provided custom catalog does **not** load the project's default aliases automatically; supply `aliases_path` explicitly when needed.

**Result contract:**

| Field | Behavior |
|---|---|
| `status` | `"matched"`, `"ambiguous"`, or `"not_found"`. |
| `course_id` | Canonical seven-digit **string** only for `matched`; otherwise `None`. |
| `course_name` | Canonical Arabic course name for `matched`; otherwise `None`. |
| `match_type` | `"course_id"`, `"exact_name"`, or `"alias"` for `matched`. |
| `source_ref` | Provenance of winning match for `matched`. |
| `candidates` | Records with `course_id`, `course_name`, `match_type`, `source_ref` when `ambiguous`; empty otherwise. |

**Important:** Pass a *single extracted complete course reference*, such as `"ML 1"`, `"التعلم الآلي"`, or `"0142232"`. Do **not** pass a whole message such as `"بدي أسجل التعلم الآلي"` and expect the matcher to extract it.

### Required Agent behavior

```python
from src.knowledge.course_matcher import match_course


def resolve_course_reference(extracted_reference: str) -> tuple[str | None, str]:
    result = match_course(extracted_reference)
    if result["status"] == "matched":
        return result["course_id"], "matched"
    if result["status"] == "ambiguous":
        # Ask the student to choose from result["candidates"].
        return None, "ambiguous"
    # Ask for an exact course ID, catalog name, or known alias.
    return None, "not_found"
```

- Keep **completed** and **desired** course lists distinct in the Agent state.
- Never silently discard unresolved requested courses or turn `None` into a course ID.
- Ask for clarification on `ambiguous` and `not_found`; never fabricate an ID.
- Send only resolved canonical IDs to the Core, after relevant clarification.
- Do not equate successful name matching with `eligible` enrollment status.
- Use the shared Core contracts for student-reported information such as completed/passed credits, department approval, final-semester status, and placement/exemptions; coordinate these fields with Ammar.

### Input/data errors

- Non-string `reference` raises `TypeError`.
- Invalid CSV schema/records, invalid or duplicate IDs, absent required source references, and invalid reviewed aliases raise `ValueError`.
- An explicitly requested missing `aliases_path` raises `FileNotFoundError`.
- An unrecognized or unreviewed course/alias resolves to `not_found`; a cross-course name/alias collision resolves to `ambiguous`.
- The Agent should log unexpected loading/configuration errors for developers, communicate a safe user-facing failure, and **never** treat an error as successful eligibility.

## 5. Validation Evidence and Limits

**Validated on Khaled's Windows project workspace on 2026-11-02:**

```powershell
python -m unittest src.knowledge.test_course_matcher -v
```

**Result:** `Ran 30 tests ... OK` — 30/30 passed. The checks cover catalog IDs, Arabic names, aliases, normalization, ambiguity, invalid inputs, source reference validation, and isolation of custom catalogs from default aliases. `git diff --cached --check` produced no whitespace errors before the baseline RG-07 commit. An additional 377 direct matching checks were performed during alias-bundle preparation; the 30-test local run is the confirmed repository-side test result.

**Integration update (2026-11-04):** RG-07 and Agent/Core changes are present in integration/Ammar. Local project test suite: 69 passed. Python compilation: PASS.

**Remaining verification:** Real LLM provider calls were not exercised by the synthetic integration tests; prerequisite coverage remains unconfirmed; placement-score intake and freshness edge cases need follow-up; RG-08 syllabus retrieval is not implemented.

## 6. Current Integration Follow-up

### Ammar - Core and Integration

- Verify prerequisite coverage against documented project sources.
- Confirm special academic rules and placement behavior remain safe.
- Review and merge approved follow-up fixes into integration/Ammar.

### Abdullah - Agent

- Verify freshness invalidation for placement and elective settings.
- Review placement-score intake and add regression tests where needed.
- Preserve deterministic Core decisions and RG-07 matcher behavior.
- Integrate RG-08 evidence only after its API is available.

### Khaled - Knowledge

- Maintain RG-07 matcher and alias provenance.
- Verify changes after team integration.
- Develop RG-08 in a separate branch after final validation.

## 7. Integration Checklist

- [x] RG-07 incorporated into integration/Ammar.
- [x] Agent integration code merged.
- [x] Local project suite: 69 tests passed.
- [x] Python compilation passed.
- [ ] Freshness and placement follow-ups verified.
- [ ] Prerequisite coverage reviewed against project sources.
- [ ] Final regression tests after approved fixes.
- [ ] Final team verification completed.

**Handoff principle:** RG-07 identifies courses; Abdullah's Agent manages conversation and clarification; Ammar's Core decides eligibility; RG-08 will separately supply sourced syllabus evidence. These responsibilities must not be conflated.
