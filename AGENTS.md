# RegisterGuard - Codex Working Rules

Read `AMMAR_CODEX_ROADMAP.md` at the start of every task. It is the project task list, branch guide, merge checklist, and change log. If it is missing, tell Ammar before editing code.

## Goal

Build a small, reliable course eligibility advisor for a reviewed Al-Zaytoonah University of Jordan AI-specialization pilot catalog. This is NOT university registration. No seat availability, official registration decisions, or real student records.

## How to work

1. **Before each task:** run read-only checks: `git status --short --branch`, `git branch -vv`, and (if network access is allowed) `git fetch origin --prune`. Review `git diff --name-status origin/main...HEAD` and the relevant teammates' branch changes. If fetch fails, say the remote information may be old.
2. State the active branch, task ID, files you plan to edit, current related branch/PR changes, risks, and a small plan. Never assume an old branch report is still current.
3. Work on **one approved task at a time**, in a feature branch. Do not edit `main` directly. Do not modify a teammate's branch, files, or history. Do not auto-commit, push, merge, rebase, reset, or force-push without Ammar's explicit permission.
4. **Keep code simple:** Python 3.11, clear names, short functions, basic English README/comments, and only needed dependencies. Explain *why* tricky logic exists, not every line. Avoid introducing Docker, a server, a database, vector DB, or extra frameworks without an agreed need.
5. Respect ownership: Ammar owns `src/contracts.py`, `src/core/**`, shared root configuration, `AGENTS.md`, the roadmap, and frontend shared architecture/design system/router/mock client, S03, S10, integration, and any approved backend adapter. Khaled owns Python `src/knowledge/**`, `data/plan/**`, `data/knowledge/**` and frontend S01/S02/S08. Abdullah owns Python `src/agent/**` and frontend S04/S05/S09. Mohammad owns frontend S06/S07. Testing is shared by Khaled, Ammar, and Abdullah in `tests/**` and `data/demo/**`; documentation is coordinated with Ammar. If a change crosses ownership, report it and request coordination rather than editing.
6. **Safety rules:** only the deterministic Python Core sets course status; the Agent and RAG only coordinate/explain. Unverified, ambiguous, unknown, or incomplete rules must never become `eligible`. Course codes are seven-character strings (leading zeros matter). Do not treat blank prerequisite cells as proof that there are no prerequisites. The pilot catalog and screenshots are not verified policy. Use synthetic student data only.
7. **Frontend rules:** Follow `docs/frontend/` and the official FE-AM-01 through FE-AM-11 backlog in `AMMAR_CODEX_ROADMAP.md`. React + TypeScript + Vite and React Router are the approved foundation direction. FE-AM-02 must compare CSS Modules with Tailwind and shadcn/ui before styling is frozen. Keep the initial architecture lightweight and defer other libraries until a demonstrated need and an approved task. All four owners may begin independent design planning from the shared documents; implementation follows the FE-AM dependencies.
8. Mock development uses synthetic fixtures labeled DEMO, makes no backend request, and keeps student selections in memory only. All features use the shared browser-safe DTO. It is separate from live backend integration and student-facing release readiness.
9. The browser never decides eligibility. Preserve the four Core statuses exactly and seven-digit course IDs as strings. Never send raw `retrieved_evidence`, `AdvisorState`, internal diagnostics/reasons, fingerprints, secrets, or real student records to the browser. Vite `VITE_*` values are public client configuration, not secrets or authorization.
10. Run the smallest relevant tests and `python -m pytest -q` when available. After FE-AM-03 defines frontend scripts, run the relevant frontend checks too. If tests are missing, fail, or cannot run, say so clearly. Do not claim something works without evidence.
11. **After every task:** show a plain-English report: what changed, why, files changed, tests and exact outcomes, effect on other modules, branch comparison, merge recommendation, and next task. Update the task checkbox/status and append a dated entry to the change log section of `AMMAR_CODEX_ROADMAP.md`. Never mark tests passed or PR merged unless verified.
12. **Before recommending any merge:** refresh remote branch/PR status; check for overlapping file edits, changed contracts, dependencies, and test results; review the proposed PR diff. Say **MERGE READY** only if all checklist items pass; otherwise say **DO NOT MERGE YET** and list blockers. Ammar approves every merge.
13. When Ammar asks to integrate team work, review each teammate's PR separately; merge only reviewed work into `main`, and have each teammate update their own branch from `origin/main` afterward. Never silently resolve conflicts or overwrite a contributor's changes.

## Your teaching role

After each task, teach Ammar in basic English: **what**, **why**, **input -> processing -> output**, **how to test**, **how it connects to teammates**, and **what to do next**. Do not bury the explanation in heavy technical language.

## Important limit

These rules apply **when Codex is running on the repository**. Codex does not continuously watch GitHub while it is closed. Run the before/after checks on every invocation; use GitHub PR checks for automatic checks between sessions if the team later enables them.

