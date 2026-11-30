# Known issues

Updated: 2026-12-01 (Asia/Amman)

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
- Current local status: the ignored project `.venv` is configured and its
  `pip check` passes.

## KI-004 — Release blockers remain open

- RG-08 is integrated and the exact index works locally, but Agent adapter PR
  #12 is blocked by review findings. Independent semantic/source review and
  student-facing non-disclosure review also remain open.
- UI technology and ownership are undecided.
- No final release audit or reviewed PR to `main` exists.
- These are project state blockers, not defects in the deterministic Core.

## KI-005 — RG08 rebuild hash depends on checkout line endings

- Status: Root cause confirmed; evaluated artifact remains authoritative.
- Reproduction: build the full index with `core.autocrlf=true` on this Windows
  checkout.
- Result: all 486 chunks match, but eight provenance hashes and 60 profile
  metadata hashes differ because the builder hashes raw CRLF bytes.
- Workaround: use the exact evaluated index. Do not change API pins or silently
  republish a local rebuild. If rebuild reproducibility is later required,
  coordinate line-ending attributes with Khaled first.

## KI-006 — PR #12 can omit a second syllabus course

- Status: Confirmed on PR #12 head `96cb2ca`; not integrated.
- Reproduction: use a one-operation syllabus candidate for `أخلاقيات المهنة`
  with either `مقارنة بمعالجة اللغات الطبيعية` after it or the second course
  before the selected reference.
- Result: KnowledgeAPI is called for `0114150` and the second requested course
  is not clarified or represented in the outcome.
- Risk: requested work is silently omitted even though the fixed response does
  not leak evidence or alter Core status.
- Owner: Abdullah Agent. Keep PR #12 draft, add deterministic compound-course
  handling plus Arabic/English assembled-graph regressions, then re-review.

## KI-007 — PR #12 can replay a legacy checkpoint on an empty turn

- Status: Confirmed on PR #12 head `96cb2ca`; not integrated.
- Reproduction: seed a checkpoint with a prior HumanMessage but without the new
  private `last_student_message_id`, then invoke the graph with no new message.
- Result: Request Understanding and KnowledgeAPI run again for the old message.
- Risk: a pre-existing or reconstructed checkpoint can repeat work and incur a
  duplicate internal query after upgrade.
- Owner: Abdullah Agent. Handle or explicitly migrate/discard older checkpoint
  state and add a regression before integration.
