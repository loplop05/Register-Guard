# Implementation status

Updated: 2026-12-12 (Asia/Amman)

## Current Git state

- Active task branch: `feat/ammar-abdullah-route-handoff`, based on `integration/Ammar` after AM-32 merge commit `2d53360` and roadmap commit `f795162`.
- AM-32 PR #18 is merged to `integration/Ammar` at `2d53360`; `main` remains unchanged.
- `origin/main` remains the older release base; no release merge is approved.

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
  Core-delegated, and limited-profile cases. Full DeepSeek graph smoke is not
  run because no local `DEEPSEEK_API_KEY` is configured.
- Khaled RG08 exact evaluated index and selector hashes verified locally; the
  internal API returns safe empty-answer projections.
- AM-32 shared UI handoff: React Flow/Dagre dependencies, completed-course
  actions, unknown/user-entered academic context state, revision-based result
  freshness, compatibility for the frontend API request names, nullable
  English catalog names, and a responsive keyboard-operable mobile drawer.
- Mohammad's agreement to Ammar's shared UI ownership was confirmed for AM-32.
  Abdullah's S04/S05/S09 feature components are still not present in the
  refreshed shared branch. A proposed router/state contract is in
  `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md`; direct S09 route is hidden from
  primary navigation while its placeholder remains.

## In progress or pending

- FE-AM-09: Abdullah has no visible S04/S05/S09 feature PR or branch in the refreshed remote state. The shared route contract is proposed but awaits Abdullah's confirmation; S04/S05/S09 screens and component hookup, the full planner-to-results journey, and integrated accessibility review remain open.
- Current route coverage: S03 and S10 render their implemented screens. S01/S02/S08 feature modules exist, but `App.tsx` still renders placeholders for them. S04/S05/S09 and S06/S07 are still placeholders without feature components.
- Scope decision AM-34: current feature work is desktop/tablet first (768px and wider). Mobile-only AppShell UI has been removed on this branch; mobile layouts, 320px/375px captures, and 200% zoom/reflow are reserved for AM-35, the final UI stage.
- Khaled must coordinate reviewed English catalog values; the current API correctly returns `name_en: null` rather than inventing translations.
- FE-AM-02 team design review and accessibility gates remain open.
- No university SIS/student-record connection exists; the live local data source is the repository's project-reviewed pilot catalog.
- Khaled: source authorization, independent human evidence review, blind
  benchmark, and release approval for RG08 remain open.
- Abdullah: add/verify a real Agent-to-KnowledgeAPI runtime smoke and sync the
  feature branch before more Agent changes.
- Khaled: complete K-1 through K-4 in `docs/KHALED_FINAL_HANDOFF.md`.
- AM-10: final release audit to `main` is not ready.

## Latest verified checks

- Focused Core/special/interface/Agent suite: PASS — 122 tests.
- `python -m pytest tests/test_web_api.py -q`: PASS — 7 tests on AM-32.
- Full `python -m pytest -q`: PASS — 514 tests on AM-32.
- `python -m compileall -q src tests`: PASS.
- Frontend lint/typecheck/build: PASS; unit tests: PASS — 18 tests; `npm audit`: PASS — 0 vulnerabilities.
- AM-33 route follow-up: frontend lint/typecheck/build PASS; frontend unit tests PASS — 19 tests. S09 direct-route behavior and omission from primary navigation are covered by the added app regression.
- AM-34 desktop-first follow-up: frontend lint/typecheck/build passed; frontend unit tests passed (19); `git diff --check` passed after removing mobile-specific shell behavior and updating project scope docs.
- Live Vite-to-local-API smoke: PASS — health available, catalog 61 courses, Core returned `needs_review` for the smoke request, 3 alternatives; browser screenshot resources same-origin only, zero horizontal overflow at 1440px.
- `git diff --check`: PASS.
- Isolated `.venv` `pip check`: PASS.
- Global `rtk python -m pip check`: FAIL only because unrelated installed
  packages conflict on protobuf, pytest, and Pillow.
- Live RG08 status-only smoke: PASS — pinned hashes matched; `0114150` was
  `evidence_review_pending`, `0142490` was `profile_only`, and `0142492` was
  `core_only`; all answers stayed empty and non-student-facing.

## Next recommended order

1. Have Khaled sync the published integration baseline and complete K-1 through
   K-4.
2. Have Abdullah verify the real Agent-to-KnowledgeAPI boundary after Khaled's
   final evidence changes.
3. Have feature owners connect their screens through `useAppState()` and the shared browser-safe contracts.
4. Complete FE-AM-10 and run AM-10 only after the frontend and release gates
   pass.
