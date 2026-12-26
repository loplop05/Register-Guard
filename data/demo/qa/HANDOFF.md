# RegisterGuard QA Agent handoff

Baseline `de1343cffc4fe9f65a2e2d5f9ba894f9a03fd640` on `integration/Ammar`.
The QA branch is `feat/abdullah-qa-agent`.

## Architecture and use

The project skill in `.agents/skills/registerguard-qa/SKILL.md` directs a Codex
session to `python -m tests.qa`. The runner uses existing pytest, frontend and
CourseTree browser checks. It writes a fingerprinted checkpoint, JUnit XML,
catalog review queue and defect log under `.pytest_cache/registerguard-qa/`.
Use `--fresh --browser` for complete local revalidation. From a clean checkout,
install the declared Python requirements in an isolated environment and use
`npm ci --prefix frontend`. Chrome, Node and free ports 8000 and 5175 are needed
for `--browser`. An ephemeral fresh Codex CLI session in this worktree listed
`registerguard-qa` among its discovered project skills.

## Completion matrix

| Responsibility | Verified automation | Remaining gate |
|---|---|---|
| RG-03 catalog | 61 unique courses, 37 recorded relationships, IDs, categories, aliases, English labels and source references checked structurally | Khaled and academic reviewer compare source claims and approve classifications and prerequisites |
| RG-13 synthetic ground truth | 31 distinct fixture scenarios plus existing Core and integration tests | Academic reviewers approve the underlying project rules |
| RG-14 source and output audit | Existing evidence, Agent, API, frontend and Chrome checks run through the workflow | Authorized live provider, pinned Knowledge runtime and joint acceptance |

The 36 QA tests comprise 31 fixture scenarios, three inventory, catalog and
alternative tests, and two runner regression tests. The focused Core and
integration suites are contained in the 1237-test full Python suite. Their
counts must not be added to that total.

## Academic checklist

For each item in `SOURCE_REVIEW.md`, Khaled and the academic reviewer should
compare the seven-digit ID, Arabic and English names, category, course source,
each prerequisite and its source reference against the authorized study plan.
Record reviewer, date, source version and decision. Escalate any mismatch to
Ammar before changing Core or declaring a rule verified. Empty relationship
rows require explicit review.

## Release acceptance

Run the documented joint scenarios over real HTTP with the authorized DeepSeek,
LangGraph, KnowledgeAPI, pinned index, Ollama and embedding configuration.
Correlate retrieval with safe Advisor responses. Keep `content_release` at
`review_pending` until academic, source-use and release approvals are recorded.
Do not expose internal evidence or draft citations.

## Proposed publication

Commit message: `feat(qa): introduce reusable RegisterGuard QA automation agent`

Suggested PR title: `test(qa): add resumable RG-03, RG-13 and RG-14 workflow`

Suggested PR description:

> Add a project-local QA skill, fingerprinted checkpoint runner, 31 synthetic
> ground-truth scenarios, catalog structure audit and review handoff. Reuse
> existing Core, Agent, Knowledge, API, frontend and CourseTree browser tests.
> Automated checks passed on the stated integration baseline. Academic source
> verification and live provider/Knowledge acceptance remain open. No production
> code or shared CI files change.

## Evidence and known limitations

The user's final manual run with `.venv/bin/python -m tests.qa --fresh --browser`
passed all nine workflow checks with zero exit codes. The final run passed
36 QA, 134 Core, 90 integration, 1237 full Python and 97
frontend unit tests. Lint, typecheck, build and the real Chrome CourseTree
browser regression passed. A separate portability check created `.venv` in this
worktree, installed both declared Python requirement files and ran `npm ci`.
The 36 QA tests passed in that dedicated environment. The normal terminal setup
commands are in README.md. A fresh ephemeral Codex CLI process discovered the
project-local skill. The full regression was not repeated for portability.
