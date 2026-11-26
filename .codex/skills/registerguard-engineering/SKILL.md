---
name: registerguard-engineering
description: Maintain RegisterGuard memory and perform small, evidence-based Ammar engineering tasks.
---

# RegisterGuard engineering workflow

Use this skill for recurring RegisterGuard work. `AGENTS.md` and
`AMMAR_CODEX_ROADMAP.md` always take precedence.

## Start with verified context

1. Read `AGENTS.md` and `AMMAR_CODEX_ROADMAP.md`.
2. Read the relevant files in `.codex/memory/`; do not rescan unrelated code.
3. Run `rtk git status --short --branch`, `rtk git branch -vv`,
   `rtk git fetch origin --prune`, and `rtk git diff --name-status
   origin/main...HEAD` when network is allowed.
4. Record the active branch, task ID, ownership, affected files, risks, and
   plan before editing.

## Inspect incrementally

- Start with the affected implementation, its callers, contracts, and tests.
- Verify memory statements against current code before relying on them.
- Use focused probes and the smallest relevant tests to confirm a finding.
- Do not build a graph or reread the entire repository for a small local task.

## Safety and ownership

- Only the deterministic Core decides eligibility statuses.
- Preserve seven-character string IDs and source references.
- Unknown, malformed, ambiguous, incomplete, or unreviewed rules fail closed.
- Do not edit Khaled's data/knowledge modules or Abdullah's Agent modules;
  report coordination needs instead.
- Shared contract changes require explicit coordination.
- Do not commit, push, merge, rebase, reset, force-push, or switch branches
  destructively.

## Change and verify

- Use the smallest complete change. Do not rewrite working code for style.
- Add a focused synthetic regression for non-trivial safety behavior.
- Run the narrowest relevant test, then `rtk pytest -q` when shared behavior
  may be affected, plus `rtk python -m compileall -q src tests` and
  `rtk git diff --check` when relevant.
- Report exact PASS, FAIL, or NOT RUN results. Never infer a passing check.

## Keep memory current

After a substantial task, update only affected memory files:

- `IMPLEMENTATION_STATUS.md`: verified current state and next work.
- `ENGINEERING_DECISIONS.md`: durable decisions and rejected approaches.
- `CODE_QUALITY.md`: confirmed findings with severity and locations.
- `KNOWN_ISSUES.md`: reproducible bugs and workarounds.
- `SESSION_LOG.md`: one concise dated entry.

End with the required roadmap report: task/status, branch, changed files,
tests, risks/blockers, team impact, merge recommendation, and next task.
