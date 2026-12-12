# Implementation status

Updated: 2026-12-12 (Asia/Amman)

## Current Git state

- Active checkout: `feat/ammar-top-navigation` from refreshed `origin/integration/Ammar` at `88a5f6c`.
- `origin/integration/Ammar` resolves to `88a5f6c`; PR #21 head remains `159b723` and targets `main`; `origin/main` is `209a86f`.
- Draft PR #22 proposes AM-49 from `feat/ammar-top-navigation` to `integration/Ammar`. It is not merged; native zoom and S06/S07 journey gates remain open.
- PR #21 is still open from the older `159b723` head to `main`. Its AM-47 review is historical; refresh the diff and checks before any merge. AM-09/AM-10 and RG08 acceptance gates remain open.

## Completed and verified

- Deterministic Core status flow, fail-closed catalog/rule validation, placement
  boundaries, and major-elective cap.
- AM-22 Core hardening: malformed direct/nested `academic_context` now returns
  structured `needs_review`, and an unreviewed completed prerequisite cannot
  satisfy a dependent course.
- Shared `AuditRequest`/`AuditReport` boundary and Agent/Core synthetic flow.
- Abdullah PR #12 RG08 Agent adapter merged at `d2fa01e`; comparison wording,
  checkpoint replay, and evidence non-disclosure regressions pass.
- Abdullah PR #13 frontend-safe output handoff is integrated locally as
  `1a874a1`; it changes documentation only and does not implement a UI.
- AM-25 final Khaled handoff is prepared in `docs/KHALED_FINAL_HANDOFF.md` and
  `docs/INTEGRATION_GATE_CHECKLIST.md`; no Khaled-owned source/data changed.
- Direct live KnowledgeAPI and Agent-adapter smoke passes for reviewed,
  Core-delegated, and limited-profile cases. AM-42 also ran the DeepSeek graph:
  English reached KnowledgeAPI and safely returned `blocked/review_required`;
  Arabic stopped at `needs_clarification`, so bilingual acceptance remains open.
- Khaled RG08 exact evaluated index and selector hashes verified locally; the
  internal API returns safe empty-answer projections.
- AM-32 shared UI handoff: React Flow/Dagre dependencies, completed-course
  actions, unknown/user-entered academic context state, revision-based result
  freshness, compatibility for the frontend API request names, nullable
  English catalog names, and a responsive keyboard-operable mobile drawer.
- Mohammad's agreement to Ammar's shared UI ownership was confirmed for AM-32.
  Khaled's S01/S02/S08 screens (PR #17) and Abdullah's S04/S05/S09 screens
  (PRs #19/#20) are merged. AM-41 connects those routes on `integration/Ammar`;
  AM-45/46 later added the safe Advisor gateway.

## In progress or pending

- FE-AM-09: route hookup and the Advisor API/gateway are on integration. Mohammad's S06/S07, the full planner-to-results journey, and integrated desktop/tablet accessibility review remain open.
- Current integration route coverage: S01/S02/S03/S04/S05/S08/S09/S10 render their pages. S06/S07 remain placeholders; S09 is a deep link, not a primary navigation item. The Advisor gateway and API were published to `origin/integration/Ammar` as `1f8e6d1` under AM-46.
- AM-49 adds a responsive mobile AppShell on its feature branch after Ammar's navigation-pack request. EN/AR browser reflow at 360/390/720px passed; native 200% zoom and complete mobile feature acceptance remain open.
- Khaled must coordinate reviewed English catalog values; the current API correctly returns `name_en: null` rather than inventing translations.
- FE-AM-02 design handoff is recorded complete in `docs/frontend/06_FE_AM_02_DESIGN_HANDOFF.md`; integrated accessibility acceptance remains open under FE-AM-09.
- No university SIS/student-record connection exists; the live local data source is the repository's project-reviewed pilot catalog.
- Khaled: source authorization, independent human evidence review, blind
  benchmark, and release approval for RG08 remain open.
- Abdullah approved the AM-45 edit for one explicit Arabic syllabus form. It now reaches Matcher and KnowledgeAPI; he should review that diff and broader Arabic phrasings. English DeepSeek → Agent → KnowledgeAPI returned the fixed blocked response safely.
- Khaled: complete K-1 through K-4 in `docs/KHALED_FINAL_HANDOFF.md`.
- AM-10: final release audit to `main` is not ready.

## Team screen progress (2026-12-12)

Count implemented routes where `screenRoutes.placeholder` is `false`, divided
by each owner's assigned screens in `docs/frontend/00_MASTER_PLAN.md`. This is
screen implementation progress, not total task or release completion.

| Owner | Implemented screens | Progress |
| --- | ---: | ---: |
| Ammar | 2 / 2 | 100% |
| Khaled | 3 / 3 | 100% |
| Abdullah | 3 / 3 | 100% |
| Mohammad | 0 / 2 | 0% |
| **Total** | **8 / 10** | **80%** |

Remaining work outside that screen count: Mohammad's S06/S07, end-to-end
planner-to-results and integrated accessibility review, Abdullah's bilingual
live graph acceptance, Khaled's RG08 acceptance (K-1/K-4 partial; K-2/K-3
incomplete), and the AM-10 release audit.

## Latest verified checks

- AM-49 feature branch: frontend lint/typecheck/build PASS, 49 frontend tests PASS, 519 Python tests PASS, compileall PASS; 82 headless Edge cases had zero overflow or interaction failures. Native zoom and screen-reader checks remain open.

- Focused Core/special/interface/Agent suite: PASS — 122 tests.
- `python -m pytest tests/test_web_api.py -q`: PASS — 7 tests on AM-32.
- Full `python -m pytest -q`: PASS — 514 tests on AM-32.
- `python -m compileall -q src tests`: PASS.
- Frontend lint/typecheck/build: PASS; unit tests: PASS — 18 tests; `npm audit`: PASS — 0 vulnerabilities.
- AM-33 route follow-up: frontend lint/typecheck/build PASS; frontend unit tests PASS — 19 tests. S09 direct-route behavior and omission from primary navigation are covered by the added app regression.
- AM-34 desktop-first follow-up: frontend lint/typecheck/build passed; frontend unit tests passed (19); `git diff --check` passed after removing mobile-specific shell behavior and updating project scope docs.
- PR #20 exact head: frontend lint/typecheck/build passed; 40 frontend tests across 9 files, 514 Python tests, compileall, and `git diff --check` passed; `npm ci` found 0 vulnerabilities. No GitHub Actions/status checks were registered.
- Live Vite-to-local-API smoke: PASS — health available, catalog 61 courses, Core returned `needs_review` for the smoke request, 3 alternatives; browser screenshot resources same-origin only, zero horizontal overflow at 1440px.
- `git diff --check`: PASS.
- Isolated `.venv` `pip check`: PASS.
- Global `rtk python -m pip check`: FAIL only because unrelated installed
  packages conflict on protobuf, pytest, and Pillow.
- Live RG08 status-only smoke: PASS — pinned hashes matched; `0114150` was
  `evidence_review_pending`, `0142490` was `profile_only`, and `0142492` was
  `core_only`; all answers stayed empty and non-student-facing.
- AM-41 route integration: frontend lint/typecheck/build PASS, 41 frontend
  tests PASS, full Python suite PASS (514), compileall and diff checks PASS.
- AM-42 live graph: synthetic English request safely reached KnowledgeAPI and
  returned `blocked/review_required`; Arabic returned `needs_clarification`
  before retrieval. Focused Agent tests: 146 passed.
- AM-45 local feature: focused Python 112 passed; full Python 519 passed;
  frontend 42 passed; lint, typecheck, build, and compileall passed. Live HTTP
  readiness and catalog succeeded; Arabic Advisor POST returned 200/review.
  Exact index and pipeline pins matched. RG08 content release is still pending.
  A live negative final-semester turn exposed an Agent grounding error; it was
  fixed and rerun with Core `ineligible`. The HTTP boundary suppresses positive
  conversational claims pending broader grounding review.

## AM-47 exact PR-head verification (2026-12-12)

- Python pytest: PASS — 519 tests.
- Frontend unit tests: PASS — 42 tests; lint and typecheck passed.
- Production build passed with a non-blocking 680.99 kB JavaScript chunk-size warning.
- Python compileall and `git diff --check` passed; `npm audit` found 0 vulnerabilities.
- PR #21 has no registered review, GitHub Actions run, or status check.

## Next recommended order

1. Complete the FastAPI planner-to-results journey and coordinate Mohammad's
   S06/S07 screens.
2. Run integrated desktop/tablet keyboard, screen-reader, contrast, and zoom
   review; keep mobile deferred to AM-35.
3. Have Abdullah review and rerun the Arabic DeepSeek graph path, and have
   Khaled/authorized reviewers close RG08 K-1 through K-4 evidence gates.
4. Run the AM-10 release audit only after its product and evidence gates pass.
