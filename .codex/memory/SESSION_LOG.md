# Session log

## 2026-11-26 — AM-19 — Persistent memory and initial Ammar audit

- Read `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md`, RTK instructions, and the
  relevant engineering skills.
- Refreshed Git state. Active branch: `feat/ammar-core-input-validation` at
  `0f88f00`; fetch succeeded; worktree was clean before this task.
- Created the seven memory files under `.codex/memory/` and the project-local
  skill at `.codex/skills/registerguard-engineering/SKILL.md`.
- Audited `src/contracts.py`, `src/core/**`, root configuration, the workflow,
  and focused shared tests without changing application behavior.
- Confirmed 168 full tests and 100 focused Core/interface tests pass; compile
  checks pass. Shared `pip check` remains affected by unrelated global package
  conflicts.
- Recorded two High findings: malformed direct academic context can crash the
  Core, and an unreviewed completed prerequisite can satisfy a dependent
  eligible request. Also recorded medium/low optimization backlog items.
- Next: agree the two safety decisions, add focused regressions, then review
  Khaled's RG-08 work separately.

## 2026-11-26 — Integrate AM-19 into `integration/Ammar`

- Refreshed origin and confirmed no GitHub pull requests were returned for the
  repository.
- Committed AM-19 separately as `899bbb6`, then cherry-picked only that commit
  into `integration/Ammar` as `1eeef21`.
- The roadmap had one expected history conflict; the newer Ammar-owned roadmap
  entries were preserved. No source, contract, data, Agent, Matcher, or UI
  files were changed.
- The remote integration branch was not pushed. Team members should sync from
  `origin/integration/Ammar` after publication by Ammar.

## 2026-11-27 — AM-20 — RG08 index verification and local provisioning

- Refreshed Git and confirmed local/remote `integration/Ammar` at `fe83818`.
- Preserved the supplied Team Index package outside Git and configured the user
  `RG08_INDEX` path to the exact evaluated index.
- Verified the pinned index and selector hashes, 61 profiles, 56 educational
  courses, five limited profiles, and 486 isolated chunks.
- Rebuilt the index separately and proved the different hash is caused only by
  LF/CRLF-dependent provenance and metadata hashes; all chunks are identical.
- Provisioned `qwen3:4b` and `intfloat/multilingual-e5-small`; live bilingual
  internal API checks preserved empty answers and non-student-facing evidence.
- Created the ignored project `.venv`; its `pip check` passes, the E5 model
  loads, and the full suite passes with 332 tests. The global Python install
  still contains unrelated dependency conflicts and should not be used.
- Added `RG08_INDEX_VERIFICATION_REPORT.md`. No teammate source, commit, push,
  merge, or release action was performed.
- Ammar later explicitly approved publication to `integration/Ammar`; the
  verified documentation/status scope was committed and opened as PR #11.
