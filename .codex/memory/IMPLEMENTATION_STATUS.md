# Implementation status

Updated: 2026-12-04 (Asia/Amman)

## Current Git state

- Active branch: `feat/ammar-doc-cleanup`.
- `origin/main` and local `main` contain the merged backend baseline at `209a86f`.
- `origin/integration/Ammar` remains at `eb65385`; the current cleanup branch is based on `main`.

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
  Core-delegated, and limited-profile cases. A controlled synthetic DeepSeek
  graph smoke also ran after the local key was configured.
- Khaled RG08 exact evaluated index and selector hashes verified locally; the
  internal API returns safe empty-answer projections.

## In progress or pending

- AM-09: choose UI technology, owner, and transport boundary. No frontend is
  present yet.
- Khaled: source authorization, independent human evidence review, blind
  benchmark, and release approval for RG08 remain open.
- Abdullah: add/verify a real Agent-to-KnowledgeAPI runtime smoke and sync the
  feature branch before more Agent changes.
- Khaled: complete K-1 through K-4 in `docs/KHALED_FINAL_HANDOFF.md`.
- AM-10: final student-facing release audit remains open; backend merge is complete.

## Latest verified checks

- Focused Core/special/interface/Agent suite: PASS — 122 tests.
- Full `rtk python -m pytest -q`: PASS — 507 tests.
- `rtk python -m compileall -q src tests`: PASS.
- `rtk git diff --check`: PASS, including `origin/main...HEAD`.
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
3. Coordinate UI technology, owner, and Python/API transport.
4. Implement AM-09, then run AM-10 only after the frontend and release gates
   pass.
