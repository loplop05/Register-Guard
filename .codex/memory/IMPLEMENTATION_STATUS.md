# Implementation status

Updated: 2026-12-01 (Asia/Amman)

## Current Git state

- Active branch: `integration/Ammar`.
- Local HEAD and `origin/integration/Ammar`: `6fe042c`.
- Working tree contains only the current Ammar-owned review/status updates.
- `origin/main` is at the older project baseline; the active branch is 53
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
- Khaled's RG08 PRs #9 and #10 are integrated. The exact evaluated index and
  selector hashes are verified locally, and AM-20 provisioned the runtime
  models. During the PR #12 review the adapter first failed closed on
  `generation_unavailable`; after local Ollama startup, a real evaluated-index
  case returned the fixed safe `review_required` projection with no evidence
  leak. Live DeepSeek was not run.
- Ammar's PR #11 verification/status work is integrated at `6fe042c`.

## In progress or pending

- Abdullah's RG08 Agent adapter PR #12 was reviewed at `96cb2ca` and remains
  draft/unmerged with requested changes. Compound-course omission and
  legacy-checkpoint replay are reproducible blockers.
- AM-09: future UI integration is blocked by technology and ownership choice.
- AM-10: final release audit to `main` is not ready.
- AM-19 follow-up: resolve the two High Core findings in
  `.codex/memory/CODE_QUALITY.md` with focused tests and owner coordination.

## Latest verified checks

- On the feature branch before integration, `rtk pytest -q`: PASS — 168 tests.
- On `integration/Ammar` after the isolated AM-19 integration, `rtk pytest -q`:
  PASS — 159 tests.
- Focused Core/interface suite on the feature branch: PASS — 100 tests.
- Current integration full suite: PASS — 332 tests.
- PR #12 exact head focused gate: PASS — 215 tests; full suite: PASS — 404
  tests; compile, diff check, and merge-tree simulation: PASS. Separate probes
  reproduce three blockers not covered by those suites.
- Focused RG08 API/pipeline suite: PASS — 47 tests.
- Isolated `.venv` full suite: PASS — 332 tests; `pip check`: PASS.
- `rtk python -m compileall -q src tests`: PASS.
- `rtk git diff --check`: PASS before and after AM-19 edits.
- `rtk python -m pip check`: FAIL in the shared environment because unrelated
  global packages require conflicting protobuf, pytest, and Pillow ranges.
  This is a global-environment issue; the configured project `.venv` passes.

## Next recommended order

1. Abdullah fixes PR #12 compound/comparison routing and old-checkpoint replay;
   Ammar re-reviews the new exact head before integration.
2. Agree the policy for completed prerequisites whose catalog record is
   `needs_review`, then add a regression and the smallest Core fix.
3. Add a typed/fail-closed boundary for malformed `academic_context` and test
   direct Core calls.
4. Publish an automatic Python PR gate on the integration branch; PR #12 had
   no GitHub Actions run.
5. Re-run the full synthetic gate and isolated dependency check.
6. Only after team, source-review, UI, and runtime blockers clear, run AM-10.
