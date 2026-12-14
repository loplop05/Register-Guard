# Known issues

Updated: 2026-12-14 (Asia/Amman)

## KI-001 — Shared environment dependency conflicts

- Status: Confirmed environment issue, not a repository test failure.
- The isolated project `.venv` passes `pip check`; the global environment has
  unrelated protobuf, pytest, and Pillow conflicts.

## KI-002 — RG08 evidence is not student-facing

- Status: Open release gate.
- The exact evaluated index works locally, but source authorization,
  independent human relevance/coverage/factual review, and a blind benchmark
  remain incomplete. Candidate answers must stay empty and `student_facing` must
  remain false.

## KI-003 — RG08 rebuild hash depends on checkout line endings

- Status: Root cause confirmed; evaluated artifact remains authoritative.
- The local rebuild has identical chunks but different embedded provenance
  hashes under CRLF. Do not republish or change pins without Khaled's review.

## KI-004 — Planner and results screens are not integrated

- Status: Open AM-09 gate.
- The React frontend, local FastAPI API, and browser Advisor gateway are on
  `integration/Ammar`. S06/S07 remain placeholders, and the complete
  planner-to-results journey plus integrated desktop/tablet accessibility
  review have not passed. Do not treat the current branch as release-complete.

## KI-005 — Bilingual Agent-to-RG08 acceptance is incomplete

- Status: Open coordination item.
- The assembled English DeepSeek → Agent → KnowledgeAPI smoke safely returned
  a fixed blocked/review response without evidence or eligibility. The Arabic
  fixture stopped at `needs_clarification` before retrieval, so bilingual
  request understanding and live retrieval acceptance remain incomplete.

## KI-006 — Catalog provenance display and source acceptance gates remain open

- Status: PR #25 and PR #30 are integrated. The 61-row sidecar and backend
  name/classification pair are on Ammar integration. Frontend
  contract/display coordination remains pending. Until the UI can identify a
  label's classification, it must not imply that an unverified source title
  has project or university approval.
- Source-use rights, independent academic review, held-out reviewer evaluation,
  six PDF hash discrepancies, four incomplete legacy records, and release
  approval remain unresolved. PR #30 fixes the `0420134` line-ending-only
  metadata fingerprint mismatch; changed metadata content still fails closed.
- Student-facing answers and citations remain disabled until all source,
  academic, and release gates are approved.

## KI-007 — Advisor course-context caller and citation display are incomplete

- Status: Ammar's route-level readiness gate and course-context receiver are
  integrated at `c06d049`. The backend currently reports `review_pending`, so
  the Gateway is not mounted and students cannot send messages.
- Abdullah still needs to add the explicit S04 navigation state
  `{ course_context: { course_id } }`. Khaled still needs to coordinate S08
  rendering for the strict `approved_sources` response before any approved
  answer can be exposed without losing its citation.
