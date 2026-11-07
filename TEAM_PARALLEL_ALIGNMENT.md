# RegisterGuard team alignment

**Last verified:** 2026-11-07 (remote refs, PRs, catalog coverage, and tests refreshed)
**Working branch:** `feat/ammar-core-input-validation` (published feature branch)
**Integration HEAD:** `d1342a4` (`origin/integration/Ammar`)
**Main base:** `origin/main` at `e715275` (32 commits behind integration)

This is a compact resume reference, not proof that a feature works. Re-run the
baseline commands and inspect code before relying on any entry.

## Branch and PR state

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `origin/integration/Ammar` -> `d1342a4` | Shared integration branch; current remote base for Ammar work. |
| Ammar | `origin/feat/ammar-ui-director-skill` -> `8de7c63` | Published skill branch; not merged into integration. |
| Ammar | `origin/main` -> `e715275` | Stable base; do not edit directly. |
| Khaled | `origin/feat/khaled-data-rag` -> `bc497e3` | Historical data/RG-01–03 delivery; PR #5 is merged. No RG-08 implementation/API is present. |
| Khaled | `origin/feat/khaled-course-matcher-rag` -> `bf3c1a1` | RG-07 source branch; PR #6 is merged into integration. |
| Khaled | `origin/fix/khaled-pre-rag-integration` -> `a954339` | PR #8 merged into integration at `c648db7`; pre-RAG coverage/grounding work is integrated. RG-08 syllabus retrieval is not included. |
| Abdullah | `origin/feat/abdullah-agent-integration` -> `46fe613` | PR #7 merged into integration at `3b0e372`; current Agent boundary is covered by synthetic tests. |
| Abdullah | `origin/feat/abdullah-agent` -> `c3e111a` | Older WIP branch with unreviewed/divergent Agent and demo/data changes; do not integrate silently. |
| Abdullah | `origin/feat/abdullah-agent-pr` -> `2cf3267` | Historical branch; no current integration action. |

GitHub read-only status: no open PRs; PRs #7 and #8 were verified as merged.
PR #8 merged into `integration/Ammar` as `c648db7`.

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
- New compatibility problems from teammate branches: **none found**.
- AM-14 addresses a separately reproduced Core input-validation defect on Ammar's local branch; no teammate source was modified.
- Ammar's AM-14 branch validates request ID lists and is published separately from integration. Full local suite: 168 passed.

## Current blockers and next action

- Khaled must deliver a real RG-08 API and reviewed evidence metadata before RG-08 review. PR #8 provides project-approved coverage confirmation, not independent university certification.
- UI technology is undecided. Current `AGENTS.md` lists UI ownership as pending, while an older roadmap entry records agreement; confirm the current owner before implementation.
- A final release audit and release PR to `main` are still pending.

Next Ammar action: review the published Core, documentation, UI-specification,
and workflow diff in a PR against integration. Review Khaled's RG-08 delivery
when a real PR exists.

## Verification and workflow assets

- Baseline checks: `git status --short --branch`, `git branch -vv`,
  `git fetch origin --prune`, `git log --oneline --decorate --graph --all -15`,
  `git diff --name-status origin/main...HEAD`.
- Current `origin/integration/Ammar` baseline: `python -m pytest -q` -> 159 passed.
  Current local AM-14 branch: `python -m pytest -q` -> 168 passed; Core safety
  suite -> 66 passed; Agent integration -> 5 passed. The earlier isolated
  Python 3.11 requirements check is recorded in the roadmap, not rerun here.
- Project-local skills on integration: `registerguard-alignment`,
  `registerguard-core-safety`, and `registerguard-regression`. The UI Director
  skill is published on a separate Ammar feature branch.
- AM-13 UI specification and AM-17 Python workflow are on Ammar's published
  feature branch. The workflow has not run on GitHub.
- GitHub connector was used read-only for PR state. No new MCP server was
  configured. External skills were inspected but not installed.

**Integration recommendation:** PR #8 is MERGED into `integration/Ammar` at
`c648db7`. **DO NOT MERGE TO `main` YET**: RG-08, UI decisions, independent
source certification, and final release review remain open.
