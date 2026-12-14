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

## KI-006 — Catalog provenance display and PR #25 synchronization remain open

- Status: Backend pair projection is implemented on Ammar integration; PR #25
  remains Draft and still drops `name_en_classification` in its own Core
  loader. After AM-51, its branch was 1 commit behind the integration target
  and GitHub reported `mergeable: false`; three shared files need Khaled to
  sync. The 61-row sidecar is not yet on integration.
- Frontend contract/display coordination is pending. Until the UI can identify
  a label's classification, it must not imply that an unverified source title
  has project or university approval.
- PR #25 also retains unresolved source rights, independent review, held-out
  evaluation, six hash conflicts, four incomplete legacy records, and stale
  `0420134` metadata fingerprint blockers.
