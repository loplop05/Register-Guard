# Known issues

Updated: 2026-12-16 (Asia/Amman)

## KI-001 — Shared environment dependency conflicts

- Status: Confirmed environment issue, not a repository test failure.
- The isolated project `.venv` passes `pip check`; the global environment has
  unrelated protobuf, pytest, and Pillow conflicts.

## KI-002 — RG08 evidence is not student-facing

- Status: Open release gate.
- Ammar confirmed on 2026-12-15 that the AI department and its head authorize
  use of course materials, identifiers, and related information within the
  project scope. Independent human relevance/coverage/factual review and a blind
  benchmark remain incomplete. Candidate answers must stay empty and
  `student_facing` must remain false until the separate evidence and release
  gates pass.

## KI-003 — RG08 rebuild hash depends on checkout line endings

- Status: Root cause confirmed; evaluated artifact remains authoritative.
- The local rebuild has identical chunks but different embedded provenance
  hashes under CRLF. Do not republish or change pins without Khaled's review.

## KI-004 - Planner and Results acceptance remains open

- Status: S06/S07 are implemented in Integration; AM-09 acceptance remains open.
- The complete Planner-to-Results-to-Advisor journey and integrated desktop/tablet
  accessibility review (keyboard, screen reader, contrast, native zoom/reflow,
  and Arabic RTL) have not all passed. Mobile remains AM-35 after desktop/tablet.
  Do not treat the current branch as release-complete.

## KI-005 - Bilingual Agent-to-RG08 HTTP acceptance is incomplete

- Status: The Knowledge runtime is now reported ready, but the shared API
  environment still reports `deepseek=missing`; full HTTP acceptance is blocked.
- Khaled's 2026-12-16 PR #32 report at `d380ef8` verified the pinned index and
  selector, dependencies/model, Catalog 61/61, and 159 focused tests. Local J02
  returned three verified private excerpts; local J18 returned zero evidence;
  local J23 safe projection and J12-J14 context checks passed. Eleven targeted
  HTTP requests returned 503 `detail`, so full HTTP/J23 correlation is not yet
  verified.
- The earlier nine-case HTTP run was 3 PASS / 0 FAIL / 6 BLOCKED in an
  environment missing the Knowledge dependencies. The last full 24-case result
  remains 5 PASS / 0 FAIL / 19 BLOCKED until a new coordinated run completes.
- Next: Ammar configures the already-authorized DeepSeek setting in the approved
  runtime; Abdullah reruns the blocked cases and full matrix; Khaled verifies
  Knowledge traces and locators. Keep `content_release: review_pending`.

## KI-006 — Catalog provenance display and source acceptance gates remain open

- Status: PR #25 and PR #30 are integrated. The 61-row sidecar and backend
  name/classification pair are on Ammar integration. Frontend
  contract/display coordination remains pending. Until the UI can identify a
  label's classification, it must not imply that an unverified source title
  has project or university approval.
- Project-scope source-use permission is confirmed by Ammar on 2026-12-15.
  Independent academic review, held-out reviewer evaluation, six PDF hash
  discrepancies, four incomplete legacy records, and release approval remain
  unresolved. PR #30 fixes the `0420134` line-ending-only
  metadata fingerprint mismatch; changed metadata content still fails closed.
- Student-facing answers and citations remain disabled until all source,
  academic, and release gates are approved.

## KI-007 - Advisor course-context and citation acceptance are incomplete

- Status: Abdullah's S04 caller merged into Integration at `a1f24b5`; final
  joint acceptance remains open. The current full 24-case result is 5 PASS / 0
  FAIL / 19 BLOCKED; the separate initial nine-case subset is 3 PASS / 0 FAIL /
  6 BLOCKED. Knowledge is now reported ready; the shared DeepSeek configuration is missing, and HTTP acceptance must be rerun after it is configured.
- S08 renders only a strict `approved_sources` bundle and requires its course ID
  to match S04's selected course. The API runtime still returns only
  `conversation_id`, `kind`, and `text`; no citation projection is populated.
  The readiness gate remains `review_pending`, so student messaging and
  citations stay disabled.
