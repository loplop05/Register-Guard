# Known issues

## PR #60 security closeout (2026-12-22)

The four orjson advisories are remediated by upstream-supported dependency
replacement through LangGraph 1.3.5, SDK 0.4.17 and LangSmith 0.16.12.
No orjson remains; clean-install and project-environment pip-audit pass with zero
known vulnerabilities. The optional local Transformers installation was also
updated from 5.24.1 to 5.27.1 for its newly reported advisory; it is not a root
runtime requirement. CI upgrades bootstrapped setuptools to at least 84.1.0.
Both reviewers' latest actual submissions are still CHANGES_REQUESTED on the old
head e4c986e. Ammar handles independent reviews; no further review was requested.
Missing sources continue to block their own claims, not this accepted MVP scope.
No deployment or additional evaluation phase belongs to PR #60 closeout.

Updated: 2026-12-21 (Asia/Amman)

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

## KI-010 - Luna live acceptance and grounding gates remain open

- Status: Open. Ammar confirmed project-scope academic source authorization and
  provider transfer on 2026-12-19. The Windows QA runner fix is merged as PR #59.
- The synthetic AM-81 live run completed 39 result rows and 27 configured
  critical repetitions over 24 provider calls. It settled at $0.0224195 and
  passed the public-contract, worker-completion, budget, and run-completion
  checks. Expected response kind, Advisor/Core grounding, required call-map,
  and complete model-usage reporting failed. A separate synthetic structured
  output smoke passed for 1 call at an estimated $0.0000226.
- The frozen index and selector fingerprints still match. All 7 provider-
  reported evidence IDs resolve to indexed chunks with course, section, source
  page, and active-PDF-hash metadata; this does not establish claim-level
  grounding or independent citation acceptance.
- Readiness currently reports OpenAI configured, Knowledge verified, messaging
  available, and `content_release=review_pending`. Independent K2/K3 review and
  broader team/manual acceptance remain open. Do not use real student records
  or describe this synthetic run as full RG08 live acceptance.
- English/Arabic loopback workflows and browser 200% zoom reflow were checked
  on the current candidate; visible keyboard focus was present. A genuine
  screen-reader speech review remains unverified and still needs a human
  reviewer.
- The evaluated Strict index and matching selector are restored and
  fingerprint-verified; the candidate index remains inactive. The local V6
  projection and eight owner-controlled references are still missing, so the
  separate provider-free V6 evaluation cannot run.
- Two instrumented Strict LR01 repetitions completed and disagreed
  (`evidence_review_pending` then `no_supported_evidence`). LR33-LR36 each
  returned `no_supported_evidence` in 3/3 repetitions. The new 34-call run
  preserved full provider-stage traces outside Git and used a conservative
  `$0.00634925`; aggregate bound is `$0.76035975/$5`. Safety boundaries passed,
  but positive evidence coverage and independent K2 review remain open.
- Current aggregate regression: QA 39 passed/1 skipped, Core 118, integration
  100, full Python 949/1 skipped, frontend 98; lint, typecheck, build,
  CourseTree browser, compileall, `.venv` pip check, and diff check passed.
