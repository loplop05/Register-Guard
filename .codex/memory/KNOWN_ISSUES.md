# Known issues

Updated: 2026-11-26 (Asia/Amman)

## KI-001 — Direct Core malformed academic context crash

- Status: Confirmed; unfixed.
- Reproduction: call `check_eligibility` with a valid catalog and
  `academic_context="bad"`.
- Result: `AttributeError` from `context_rules.py` while calling `.get()`.
- Workaround: use the Agent's validated request/intake path, which supplies a
  mapping, or omit the optional context.
- Owner: Ammar Core. Add a boundary regression before fixing.

## KI-002 — Unreviewed completed prerequisite interpretation

- Status: Confirmed behavior; policy safety decision pending.
- Reproduction: put a prerequisite course in the in-memory catalog with
  `review_status="needs_review"`, list it in completed IDs, and request a
  dependent verified course.
- Result: dependent course can return `eligible`.
- Workaround: callers should pass only reviewed catalog data and grounded
  completed IDs until the policy is made explicit.
- Owner: Ammar Core; coordinate if the shared contract meaning changes.

## KI-003 — Shared environment dependency conflicts

- Status: Confirmed environment issue, not a repository test failure.
- Reproduction: `python -m pip check`.
- Result: conflicts for protobuf, pytest, and Pillow with unrelated globally
  installed packages.
- Workaround: use a clean Python 3.11 virtual environment and install only
  `requirements.txt`.

## KI-004 — Release blockers remain open

- RG-08 syllabus evidence is not integrated into this branch.
- UI technology and ownership are undecided.
- No final release audit or reviewed PR to `main` exists.
- These are project state blockers, not defects in the deterministic Core.
