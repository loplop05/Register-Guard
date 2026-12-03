---
name: registerguard-regression
description: Run RegisterGuard's focused and full synthetic regression gates and report exact failures without changing unrelated code.
---

# RegisterGuard regression gate

Use this skill after Core, Agent, Matcher, data, contract, or integration changes, or when the user asks whether the repository is still safe. Do not use it as permission to merge, push, install packages globally, or silently repair unrelated failures.

## Establish scope

Read `AGENTS.md` and `AMMAR_CODEX_ROADMAP.md`. Run `git status --short --branch` and identify the changed files before choosing focused tests. Keep tests synthetic and respect ownership; diagnose teammate-owned failures without rewriting their modules.

## Verification ladder

Run the smallest relevant checks first, then the full gate when the change can affect shared behavior:

```powershell
python -m unittest tests.test_interface_contract -q
python -m unittest tests.test_special_rules -q
python -m unittest src.knowledge.test_course_matcher -q
python -m pytest -q
python -m compileall -q src tests
git diff --check
```

Add the Agent integration suite when `src/agent/**`, contracts, or Core boundaries changed: `python -m pytest -q tests/test_agent_integration.py`.

Use the repository's `pytest.ini` and pinned requirements. If dependency verification is needed, prefer a temporary isolated Python 3.11 environment and remove it afterward; do not change global packages or requirements without approval.

## Safety cases

When relevant, cover malformed/unknown IDs, ambiguous Matcher results, missing prerequisite coverage, same-term prerequisites, 89/90 passed hours, approval and final-semester `yes`/`no`/`unknown`, placement 49/50/79/80, exemptions, the three-elective cap, fallback reports, and an Advisor claim that conflicts with the Core status. A passing test must show the expected status and relevant reasons, not only that code executed.

## Report truthfully

For each command record the exact PASS, FAIL, or NOT RUN result and count. Distinguish repository failures from environment/plugin/dependency failures. Never claim a PR is merged or a feature is complete from documentation alone. If a failure belongs to another owner, name the file, branch, and requested follow-up. Do not commit, push, merge, reset, or modify unrelated files.
