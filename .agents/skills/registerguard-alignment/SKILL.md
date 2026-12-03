---
name: registerguard-alignment
description: Refresh RegisterGuard team branch, contract, and PR state and maintain a concise compatibility reference before integration work.
---

# RegisterGuard parallel alignment

Use this skill when a task asks to refresh team state, compare Khaled's or Abdullah's work, assess integration compatibility, or prepare a merge/release gate. Do not use it for an isolated Core bug fix or a test-only run.

## Read and inspect

1. Read `AGENTS.md` and `AMMAR_CODEX_ROADMAP.md`. If present, also read `AMMAR_CODEX_ROADMAP_SIMPLE.md`, `TEAM_PARALLEL_ALIGNMENT.md`, and relevant handoffs.
2. Run the read-only baseline: `git status --short --branch`, `git branch -vv`, `git fetch origin --prune` when network is allowed, `git log --oneline --decorate --graph --all -15`, and `git diff --name-status origin/main...HEAD`.
3. Compare only relevant branches with exact refs and changed-file lists. Use GitHub read-only PR metadata to confirm target, head SHA, state, and merge status; never infer PR state from a branch name or Markdown claim.
4. Inspect the contract boundaries that matter: `src/contracts.py`, `src/core/**`, `src/agent/**`, `src/knowledge/**`, `data/plan/**`, and `docs/INTEGRATION_GATE_CHECKLIST.md`. Do not edit teammate-owned source or data while performing alignment.

For a compact local baseline, run `scripts/collect_git_snapshot.py --repo .`. The script is read-only and does not fetch, modify Git state, or access credentials.

## Compatibility rules

- The deterministic Core is the only authority for eligibility statuses.
- Unknown, ambiguous, incomplete, or unreviewed information must remain fail-closed and must never become `eligible`.
- Preserve seven-character course IDs, leading zeroes, source references, ownership boundaries, and existing public interfaces unless a coordinated contract change is verified.
- Separate "pushed", "reviewed", "merged into integration", and "merged into main".

## Update the living reference

When the user asks for a durable alignment update, replace stale claims in `TEAM_PARALLEL_ALIGNMENT.md` with a concise verified snapshot. Include:

- branch names and exact SHAs for Ammar, Khaled, and Abdullah;
- PR target/head/state and changed-file ownership;
- verified module interfaces and compatibility findings;
- blockers, required owner actions, and the next independent task;
- exact test results, skills changed, and MCP tools used or rejected.

Label unknown or unrun items explicitly. Do not mark work reviewed from documentation alone.

## Stop conditions and report

Do not commit, push, merge, rebase, reset, force-push, switch branches, install external skills, or change MCP configuration. Report the active branch, evidence checked, ownership conflicts, compatibility result, tests, and **DO NOT MERGE YET** unless every relevant gate passes and Ammar has separately approved the merge.
