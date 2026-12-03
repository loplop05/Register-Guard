---
name: registerguard-core-safety
description: Audit or improve RegisterGuard's deterministic eligibility Core, contracts, catalog validation, and fail-closed academic rules.
---

# RegisterGuard Core safety

Use this skill when the task concerns `src/contracts.py`, `src/core/**`, catalog/rule validation, prerequisite logic, academic context, or safety regressions. Do not use it to implement Agent, Matcher, RAG, or UI behavior.

## Model the boundary

Treat the flow as:

`AuditRequest` (seven-character IDs plus optional `academic_context`) -> catalog/rules/prerequisite validation -> deterministic Core -> `CourseCheck`/`AuditReport` statuses, conditions, missing facts, and source references.

Read `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md`, the relevant Core README, implementation, and focused tests before changing anything. Inspect the current behavior with a small synthetic case before deciding that a defect exists.

## Non-negotiable invariants

- Only the deterministic Core may produce `eligible`, `ineligible`, `already_completed`, or `needs_review`.
- Unknown course IDs, malformed IDs, ambiguous references, missing student facts, incomplete prerequisite coverage, unsupported rule conditions, or unreviewed policy must not produce `eligible`.
- Course IDs are strings of exactly seven digits; preserve leading zeroes.
- `completed`, `currently_enrolled`, and `exempted` are separate. An exemption may satisfy a verified prerequisite but must not increase passed credit hours.
- A blank prerequisite row is not proof of no prerequisites. Coverage must be explicit and verified.
- Check the 89/90 passed-hour boundary, approval `yes`/`no`/`unknown`, final-semester `yes`/`no`/`unknown`, placement boundaries 49/50/79/80, and the combined completed-plus-requested major-elective cap of three.
- Preserve reason codes, missing conditions, and valid source references. Never invent academic policy or official-registration claims.

## Change and verify

If a confirmed defect is Ammar-owned, make the smallest compatible change in `src/contracts.py` or `src/core/**` and add focused synthetic regression coverage under `tests/**` when needed. If the defect is in `src/agent/**`, `src/knowledge/**`, `data/plan/**`, or `data/knowledge/**`, report the owner and required coordination instead of editing it.

Run the narrowest relevant tests first, then `python -m pytest -q`, `python -m compileall -q src tests`, and `git diff --check` when applicable. Record actual PASS, FAIL, or NOT RUN results and confirm that no tested unknown or incomplete case becomes `eligible`.

Do not commit, push, merge, reset, or rewrite another owner's files. End with input -> processing -> output, files changed, tests, team impact, named blockers, and the next task.
