# Implementation status

Updated: 2026-12-11 (Asia/Amman)

## Current Git state

- Active branch: `feat/ammar-live-core-workflow`, based on `origin/integration/Ammar` at `bc0cabd`.
- Current work is uncommitted and unpublished. The feature branch has no commits beyond integration yet.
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

## In progress or pending

- FE-AM-08/09: local API serves the project catalog and deterministic Core; team contract/security review and any hosted-service controls remain open.
- FE-AM-10: shared browser API client and state hook are ready; teammate screens still need to connect their routes and complete the planned journey.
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
- `python -m pytest tests/test_web_api.py -q`: PASS — 5 tests.
- Full `python -m pytest -q`: PASS — 512 tests.
- `python -m compileall -q src tests`: PASS.
- Frontend lint/typecheck/build: PASS; unit tests: PASS — 3 tests; `npm audit`: PASS — 0 vulnerabilities.
- Live Vite-to-local-API smoke: PASS — health available, catalog 61 courses, Core returned `needs_review` for the smoke request, 3 alternatives; browser screenshot resources same-origin only, zero horizontal overflow at 1440px.
- `git diff --check`: PASS.
- Isolated `.venv` `pip check`: PASS.
- Global `rtk python -m pip check`: FAIL only because unrelated installed
  packages conflict on protobuf, pytest, and Pillow.
- Live RG08 status-only smoke: PASS — pinned hashes matched; `0114150` was
  `evidence_review_pending`, `0142490` was `profile_only`, and `0142492` was
  `core_only`; all answers stayed empty and non-student-facing.

## Next recommended order

1. Publish/review this Ammar branch only after explicit approval; then have Khaled sync the integration baseline and complete K-1 through
   K-4.
2. Have Abdullah verify the real Agent-to-KnowledgeAPI boundary after Khaled's
   final evidence changes.
3. Have feature owners connect their screens through `useAppState()` and the shared browser-safe contracts.
4. Complete FE-AM-10 and run AM-10 only after the frontend and release gates
   pass.
