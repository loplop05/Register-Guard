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

## KI-005 — Bilingual Agent-to-RG08 acceptance is incomplete

- Status: Open coordination item; the full 24-scenario journey is not complete.
- On 2026-12-15, direct English and Arabic Advisor API requests both returned
  `200/review` with only `conversation_id`, `kind`, and `text`; no citations or
  evidence fields were returned. Readiness was configured and the pinned index
  verified, but `content_release` remained `review_pending`. This does not
  replace the joint DeepSeek → LangGraph → KnowledgeAPI/S08 scenario run.
- Abdullah's initial nine-case live run, reported on PR #32 on 2026-12-16,
  passed J05/J06/J11 over HTTP and blocked J01/J12/J13/J14/J18/J23, with no
  failures. In that test environment `RG08_INDEX`, `qwen3:4b`, and
  `sentence-transformers` were unavailable, so Knowledge calls did not occur
  for the positive content turns. FastAPI returned the expected safe response
  kinds/public fields; J12 used a separate conversation, J13/J14 reused the
  expected conversation, and J14 did not restore omitted context. An
  independent DeepSeek connectivity check passed, but J23 was not verified end
  to end. Rerun these cases on the authorized shared Knowledge environment; the
  full 24-case result remains 5 PASS / 0 FAIL / 19 BLOCKED.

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
  6 BLOCKED. The six blocked cases need the authorized configured runtime.
- S08 renders only a strict `approved_sources` bundle and requires its course ID
  to match S04's selected course. The API runtime still returns only
  `conversation_id`, `kind`, and `text`; no citation projection is populated.
  The readiness gate remains `review_pending`, so student messaging and
  citations stay disabled.
