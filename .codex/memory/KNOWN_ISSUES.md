# Known issues

Updated: 2026-12-19 (Asia/Amman)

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

## KI-005 - Correlated bilingual Agent-to-RG08 acceptance awaits adoption

- Status: the configured local run exercised J01-J18 HTTP bodies with the
  test-only observer and safe public schema; J23 correlated the required live
  routes. J19/J20 were checked at their specified runtime layers, J21/J22
  fixtures passed, and J24 passed through the local browser in English and Arabic.
- J01-J04 and J13/J14 supported requests returned three technically verified
  internal candidates; J18 returned zero candidates. J05-J08 and J10/J11
  clarified without Knowledge; malformed numeric J08 returned the expected 422.
  J12 had one transient `retrieval_error`, then passed on an observed repeat.
- J15-J17 clarified with no student record and made no Knowledge call. Direct
  KnowledgeAPI returned `core_only`; a synthetic Core adapter/HTTP comparison
  matched the outcome fields.
- Khaled's PR #37 has recorded the AM-76 attempts in the Knowledge-owned
  results file and is integrated. AM-77 adds a separate, sanitized configured
  HTTP trace with per-attempt counters and J23 correlation. Abdullah's J12/J23
  reconciliation and team adoption are not recorded. The last official
  24-case disposition remains 5 PASS / 0 FAIL / 19 BLOCKED. Keep
  `content_release: review_pending`.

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

- Status: Abdullah's S04 caller merged into Integration at `a1f24b5`. AM-76
  verified the gated Advisor route in English and Arabic: selected course
  context matched, composer and Send stayed disabled, no transcript/citations
  appeared, and zero message POSTs occurred.
- The API still returns only `conversation_id`, `kind`, and `text`; it has no
  trusted approved-bundle provider. Citations remain unavailable by design while
  `content_release` is `review_pending`.

## KI-008 - CourseTree checkbox focus after pointer selection resolved

- Status: resolved by Abdullah's PR #36, integrated as `f3df7dc`.
  Exact-head `CourseTree.browser.mjs` passed in headless Chrome and Edge;
  84 frontend tests, typecheck, lint, and build passed. This closes the
  specific pointer-to-checkbox focus failure; the broader manual screen-reader
  and native-zoom acceptance under AM-09 remains open.

## KI-009 - QA runner cannot start npm.cmd on Windows

- Status: Fixed and verified in the local `feat/openai-migration` checkout; not
  yet published or integrated. Windows npm stages now run through
  `%COMSPEC% /d /c`.
- Focused runner tests: 4 passed. `python -m tests.qa --fresh` passed QA 38,
  Core 118, Agent/API integration 92, full Python 911, frontend unit 97, lint,
  typecheck, and build. Browser stage was `NOT_RUN`. Abdullah was asked to
  coordinate on PR #56; no reply was present at the final check.

## KI-010 - Luna live evaluation awaits source-transfer and release gates

- Status: Open; the synthetic live-provider validation succeeded, but full RG08
  live acceptance was not run.
- The loopback application uses one shared $5 request budget. The direct provider
  and Advisor-classifier probes each used a stricter $0.01 cap and sent only a
  synthetic prompt or allowlisted public cue words. `RG08_INDEX` was empty, so
  no RG08 evidence or private records were sent. Readiness reports
  `knowledge=missing` and `content_release=review_pending`.
- Explicit approval for external transfer of retrieved RG08 material,
  independent K2/K3 results, team/manual acceptance, live RG08 grounding/quality
  review, Abdullah's Windows `npm.cmd` runner fix, and release approval remain
  pending. Local messaging is available for synthetic manual checks only; keep
  real student records and restricted sources out of the app until the required
  gates pass.
