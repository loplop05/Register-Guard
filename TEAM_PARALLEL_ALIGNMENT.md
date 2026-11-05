# RegisterGuard team alignment

**Last verified:** 2026-11-06  (PR #8 review/merge, ref refresh, and test run completed)
**Working branch:** `integration/Ammar`
**Integration HEAD:** `c648db7` (`origin/integration/Ammar`)
**Main base:** `origin/main` at `e715275` (six commits behind integration)

This is a compact resume reference, not proof that a feature works. Re-run the
baseline commands and inspect code before relying on any entry.

## Branch and PR state

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `integration/Ammar` -> `394acc3` | Shared integration branch; local baseline was clean before this workflow task. |
| Ammar | `origin/main` -> `e715275` | Stable base; do not edit directly. |
| Khaled | `origin/feat/khaled-data-rag` -> `bc497e3` | Historical data/RG-01–03 delivery; PR #5 is merged. No RG-08 implementation/API is present. |
| Khaled | `origin/feat/khaled-course-matcher-rag` -> `bf3c1a1` | RG-07 source branch; PR #6 is merged into integration. |
| Khaled | `origin/fix/khaled-pre-rag-integration` -> `a954339` | PR #8 merged into integration at `c648db7`; pre-RAG coverage/grounding work is integrated. RG-08 syllabus retrieval is not included. |
| Abdullah | `origin/feat/abdullah-agent-integration` -> `46fe613` | PR #7 merged into integration at `3b0e372`; current Agent boundary is covered by synthetic tests. |
| Abdullah | `origin/feat/abdullah-agent` -> `c3e111a` | Older WIP branch with unreviewed/divergent Agent and demo/data changes; do not integrate silently. |
| Abdullah | `origin/feat/abdullah-agent-pr` -> `2cf3267` | Historical branch; no current integration action. |

GitHub read-only status: PRs #1–#8 are closed and merged; PR #8 merged into
`integration/Ammar` as `c648db7`.

## Verified interfaces and ownership

- `src/contracts.py` and `src/core/**` are Ammar-owned. The deterministic Core
  alone decides `eligible`, `ineligible`, `already_completed`, and `needs_review`.
- `src/knowledge/**` and `data/plan/**` are Khaled-owned. RG-07 resolves a
  reviewed course reference to a canonical seven-digit string ID; it does not
  decide eligibility. PR #8 adds project-approved prerequisite coverage and
  pre-RAG grounding safeguards; RG-08 evidence/RAG is not integrated.
- `src/agent/**` is Abdullah-owned. PR #7 forwards `academic_context`, uses the
  Matcher, clarifies unknown references, preserves Core status, and falls back
  safely. The Agent may explain but cannot override Core results.
- `tests/**` and `data/demo/**` are shared and must remain synthetic.
- Team PRs target `integration/Ammar`; only a reviewed release PR may target
  `main`. Ammar approves every merge.

## Compatibility findings

- Current Core/Agent boundary tests cover matched, blocked, `needs_review`,
  unknown-course clarification, full-graph fake models, and rejection of an
  Advisor claim that changes the Core status.
- The current catalog has 61 courses and 37 prerequisite relations, and PR #8
  adds explicit complete prerequisite-coverage confirmation for all 61 rows
  under project-approved sources. This is not independent university
  certification; fail-closed behavior remains tested when coverage is incomplete.
- PR #8 changed Khaled-owned data/knowledge files, Abdullah-owned Agent files,
  shared tests, and integration documentation; no Ammar-owned Core or contract
  files were changed. Do not duplicate the Matcher, Agent, or future RAG in
  Ammar-owned modules.

## New changes since the previous alignment

- Khaled data/RG-08 ref: `bc497e3` -> `origin/feat/khaled-data-rag`: **no new commits or files**.
- Khaled RG-07 ref: `bf3c1a1` -> `origin/feat/khaled-course-matcher-rag`: **no new commits or files**.
- Abdullah integrated Agent ref: `46fe613` -> `origin/feat/abdullah-agent-integration`: **no new commits or files**.
- Abdullah WIP refs: `c3e111a` -> `origin/feat/abdullah-agent` and `2cf3267` -> `origin/feat/abdullah-agent-pr`: **no new commits or files**.
- Khaled pre-RAG ref: PR #8 head `a954339` was reviewed and merged into `integration/Ammar` as `c648db7`; 13 changed files, no README file changed.
- GitHub PR #8 status: **closed and merged**; no new PR was created by this task.
- New compatibility problems: **none found**.
- Ammar-only Core/Contracts improvements: **none justified by new teammate changes**; no code was modified.

## Current blockers and next action

- Khaled must deliver a real RG-08 API and reviewed evidence metadata before RG-08 review. PR #8 provides project-approved coverage confirmation, not independent university certification.
- UI technology and ownership are undecided; no UI implementation is authorized.
- A final release audit and release PR to `main` are still pending.

Next independent task: review Khaled's RG-08 evidence/retrieval delivery when a
real branch or PR exists; otherwise continue only with safe release
documentation or synthetic Core regression work.

## Verification and workflow assets

- Baseline checks: `git status --short --branch`, `git branch -vv`,
  `git fetch origin --prune`, `git log --oneline --decorate --graph --all -15`,
  `git diff --name-status origin/main...HEAD`.
- Last documented full suite: `python -m pytest -q` -> 102 passed;
  isolated Python 3.11 requirements check and compile check passed in the
  roadmap. Re-run before using this as release evidence.
- Project-local skills created in this task: `registerguard-alignment`,
  `registerguard-core-safety`, and `registerguard-regression`.
- GitHub connector was used read-only for PR state. No new MCP server was
  configured. External skills were inspected but not installed.

**Integration recommendation:** PR #8 is MERGED into `integration/Ammar` at
`c648db7`. **DO NOT MERGE TO `main` YET**: RG-08, UI decisions, independent
source certification, and final release review remain open.
