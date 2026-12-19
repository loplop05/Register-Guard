---
name: registerguard-qa
description: Run and resume RegisterGuard independent QA for RG-03, RG-13 and RG-14. Use for catalog verification, synthetic regression and source/output audits.
---

# RegisterGuard QA

Read AGENTS.md and the roadmap. Preserve existing work and respect file ownership.
Run `python -m tests.qa` from the repository root using the project Python environment.
Add `--browser` for the local Chrome regression. It needs frontend dependencies and free
ports 8000 and 5175. Use `--fresh` to invalidate saved results.
Read the checkpoint and report paths printed by the runner. Resume with the same command;
use `--fresh` when live evidence or environment changes. Run `--help` for options.

Investigate failures using the reported pytest node IDs. Record defects with owner,
severity, reproduction and evidence. Never change production code or academic records.
Report unavailable sources or runtime as BLOCKED. Only Core decides eligibility.
Never include credentials, private evidence or real student data in reports.
Human academic and release approvals remain with their owners. Do not publish or merge.
