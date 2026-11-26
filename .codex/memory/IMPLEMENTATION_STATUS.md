# Implementation status

Updated: 2026-11-26 (Asia/Amman)

## Current Git state

- Active branch: `integration/Ammar`.
- Local HEAD: `1eeef21`, one local AM-19 integration commit ahead of
  `origin/integration/Ammar`.
- Working tree is clean after the isolated AM-19 integration.
- `origin/integration/Ammar` is at `d1342a4`.
- `origin/main` is at the older project baseline; the active branch is 33
  commits ahead and 0 behind according to the local comparison.
- AM-19 was committed as `899bbb6` on the feature branch and integrated here as
  `1eeef21`. No push, rebase, reset, or force-push was performed.

## Completed and verified

- Deterministic Core status flow and fail-closed catalog/rule validation.
- Placement exemption boundaries and major-elective cap.
- Shared request/report contract documentation.
- Agent/Core synthetic integration coverage.
- Ammar branch publication and Python PR workflow.
- AM-19 persistent memory files and project-local engineering skill.

## In progress or pending

- AM-06: review and integrate Khaled's remaining RG-08 syllabus evidence work
  when a reviewable PR/target is available.
- AM-09: future UI integration is blocked by technology and ownership choice.
- AM-10: final release audit to `main` is not ready.
- AM-19 follow-up: resolve the two High Core findings in
  `.codex/memory/CODE_QUALITY.md` with focused tests and owner coordination.

## Latest verified checks

- On the feature branch before integration, `rtk pytest -q`: PASS — 168 tests.
- On `integration/Ammar` after the isolated AM-19 integration, `rtk pytest -q`:
  PASS — 159 tests.
- Focused Core/interface suite on the feature branch: PASS — 100 tests.
- `rtk python -m compileall -q src tests`: PASS.
- `rtk git diff --check`: PASS before and after AM-19 edits.
- `rtk python -m pip check`: FAIL in the shared environment because unrelated
  global packages require conflicting protobuf, pytest, and Pillow ranges.
  This is an environment issue; isolated requirements verification remains a
  release follow-up.

## Next recommended order

1. Agree the policy for completed prerequisites whose catalog record is
   `needs_review`, then add a regression and the smallest Core fix.
2. Add a typed/fail-closed boundary for malformed `academic_context` and test
   direct Core calls.
3. Re-run the full synthetic gate and isolated dependency check.
4. Review Khaled's RG-08 branch/PR separately.
5. Only after team blockers clear, run AM-10 release audit.
