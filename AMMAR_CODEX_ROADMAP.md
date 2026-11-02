# RegisterGuard - Ammar's Codex Roadmap and Team Integration Guide

**Owner:** Ammar  
**Repository:** `https://github.com/loplop05/Register-Guard`  
**Purpose:** A short task guide and change log for the RegisterGuard team.
**Last snapshot checked:** 2026-11-03. Branch details must be refreshed before work.

## How to use this roadmap

1. Choose one task and write its input, processing, and output.
2. Check the owner, files, current branch, and related PRs before editing.
3. Make the smallest change that completes the task.
4. Run the smallest useful test, then run `python -m pytest -q` when available.
5. Record the exact result. `PASS`, `FAIL`, and `NOT RUN` must never be guessed.
6. Ask Ammar before any merge. Merging into `main` is a separate decision from merging into `integration/Ammar`.

Testing is shared by Khaled, Ammar, and Abdullah. Any of the three may add or review synthetic tests. The project does not depend on a separate testing owner.

> **Start here:** Read the repository-root `AGENTS.md`, then this file. **Do not start coding everything at once.** Check the current files, ask which task Ammar wants to do, and implement only that approved task. Keep the guide updated with real test evidence.

## 1. Simple project goal

RegisterGuard helps a student understand whether selected courses meet **reviewed prerequisite rules**. It gives `eligible`, `ineligible`, `already_completed`, or `needs_review`, reasons, missing prerequisites, verified evidence, and safe alternative courses when relevant. It **does not** register courses or verify sections/seats. The initial pilot is Al-Zaytoonah University of Jordan, AI specialization, using independently reviewed source information, and **synthetic student histories only**.

Use a **future web client**, **deterministic Python rules**, a small source-backed retrieval module (RAG), and a basic Agent Workflow. The web technology is intentionally deferred. No unnecessary technical tools. The LLM must never decide eligibility by itself.

## 2. Current repository snapshot - CHECK AGAIN BEFORE EVERY TASK

Snapshot last refreshed on 2026-11-03. This table is a reference only; always run the refresh commands before work.

| Branch | Last checked ref | Use |
| --- | --- | --- |
| `main` | `origin/main` at `e715275` | Stable base. Do not edit directly. |
| `integration/Ammar` | Current integration HEAD includes A17B through `f3b3245` | Shared integration branch. PRs #5 and #6 plus Ammar's complete deterministic Core rules are integrated here. |
| `feat/khaled-data-rag` | `origin/feat/khaled-data-rag` at `bc497e3` | Khaled's data branch and the source branch for PR #5. |
| `feat/khaled-course-matcher-rag` | `origin/feat/khaled-course-matcher-rag` at `bf3c1a1` | PR #6 source branch; merged into `integration/Ammar` at `333379e`. |
| `feat/abdullah-agent-pr` | `origin/feat/abdullah-agent-pr` at `2cf3267` | Agent PR already merged into the integration branch. |

Do not infer readiness from a branch name or file presence. Check the actual diff, tests, contracts, and PR status before deciding that work is complete.

### Refresh commands (read-only except remote refs updated by fetch)

Run these at the **start of every task**, before any PR review, and at the end of each task:

```powershell
git status --short --branch
git branch -vv
git remote -v
git fetch origin --prune
git log --oneline --decorate --graph --all -15
git diff --name-status origin/main...HEAD
```

Check each available teammate branch without checking it out:

```powershell
git log --oneline origin/main..origin/feat/khaled-data-rag
git diff --name-status origin/main...origin/feat/khaled-data-rag
git log --oneline origin/main..origin/feat/abdullah-agent
git diff --name-status origin/main...origin/feat/abdullah-agent
```

Also list current GitHub PRs and their changed files using GitHub access if available. For a branch that does not exist on remote, say so; don't invent it. If `git fetch` fails because of network/auth restrictions, report **remote not verified** and do not use an old snapshot as merge evidence. These commands do not run by themselves when Codex is closed.

## 3. File ownership - NO CROSS-EDITING

| Person                                               | Owned files                                                                                                                                                                                            |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Ammar**                                      | future web entrypoint, `src/contracts.py`, `src/core/**`, root `README.md`, `requirements.txt`, `.gitignore`, `CONTRIBUTING.md`, `.github/**`, `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md` |
| **Ammar - future UI (pending agreement)** | selected web-interface files after Mohammad agrees to hand over UI ownership                                                                                                                           |
| **Khaled**                                     | `data/plan/**`, `data/knowledge/**`, `src/knowledge/**`                                                                                                                                          |
| **Abdullah**                                   | `src/agent/**`                                                                                                                                                                                       |
| **Shared testing**                            | `data/demo/**`, `tests/**`; Khaled, Ammar, or Abdullah may create and review tests                                                                                                                |
| **Documentation**                              | `docs/**` and user documentation; coordinate with Ammar before changing product behavior                                                                                                           |

**Before coding, confirm:** (1) Mohammad agrees to Ammar owning UI; (2) Abdullah stops independently changing root `requirements.txt` and requests dependencies through Ammar; (3) everyone agrees that shared contracts can change only after team coordination. If not confirmed, mark related tasks **BLOCKED**, not done.

Never make another contributor's branch your workspace; review it from your branch and through PRs. If another person requests a contract or dependency change, document it and coordinate first.

## 4. How the pieces connect

```text
Student enters completed and requested courses
       |
       v
Ammar: future web client input
       |
       v
Abdullah: run_advisor(AuditRequest) -> AuditReport
       |                         |
       |                         +--> Khaled: names + reviewed source evidence (RAG)
       |
       +--> Ammar: load_catalog() -> verified course/rule data from Khaled's CSVs
       +--> Ammar: check_eligibility() -> fixed course decisions
       +--> Ammar: find_alternatives() -> only safe eligible options
       |
       v
Abdullah: explanation (optional local LLM / safe template fallback)
       |
       v
Ammar: future web client displays AuditReport

Shared testing: Khaled, Ammar, and Abdullah create synthetic test cases and tests across all parts
```

The modules exchange the types in `src/contracts.py`. Keep these interfaces stable unless everyone agrees on a change:

```python
load_catalog() -> tuple[dict[str, Course], list[Prerequisite]]
validate_catalog(courses, rules) -> list[str]
check_eligibility(completed_course_ids, desired_course_ids, courses, prerequisites, *, academic_context=None, academic_rules=None) -> list[CourseCheck]
find_alternatives(completed_course_ids, desired_course_ids, courses, prerequisites, limit=3, *, academic_context=None, academic_rules=None) -> list[Alternative]
match_course(reference, *, catalog_path=None, aliases_path=None) -> MatchResult  # Khaled
retrieve_evidence(query, top_k=3) -> list[SearchHit]   # Khaled
run_advisor(request: AuditRequest) -> AuditReport      # Abdullah
future web renderer(report: AuditReport) -> None      # Ammar UI (technology TBD)
```

Call order matters. No teammate should replace these functions with invented APIs without agreement.

## 5. Key code risks to correct before integration

- **Blank prerequisite rows:** The Core now requires explicit `prerequisite_coverage_complete=True`; missing or false coverage returns `needs_review`. Khaled still needs to confirm the source data before incomplete rows may become eligible.
- **Outside-catalog prerequisite IDs:** Current validator rejects dependencies not listed as pilot courses. A valid prerequisite may be outside the pilot. Differentiate an unresolved external dependency from malformed data; never silently declare eligibility.
- **Credits:** The current contract requires integer credits; course-level credits are not yet verified in the source excerpts. Agree on nullable/unknown handling before catalog data is merged. Never invent credit hours.
- **Course codes:** Validate seven-digit string IDs; preserve the leading zero.
- **Agent safety:** A future web client must not silently override deterministic eligibility results. Ensure outputs cannot modify checks or invent course IDs/sources.
- **Alternatives:** Offer verified alternatives only, and only as appropriate; do not imply semester availability.
- **Tests:** `tests/test_workflow.py` is empty at the snapshot. Testing is shared: Khaled, Ammar, and Abdullah may create and review synthetic regression tests. Do not wait for a separate testing owner.
- **Requirements conflict:** Abdullah's branch changes root dependencies. Do not replace the working root requirements by accident; add only agreed packages and check Python installation.

The Al-Zaytoonah plan screenshots and transcribed course data are **unverified** until checked; source year remains unconfirmed. No unrelated university codes or real student records.

## 6. Work one role at a time - progress checklist

**Task status legend:** `[ ]` = not completed, `[x]` = completed with evidence. Use `BLOCKED` / `IN PROGRESS` / `READY FOR PR` / `MERGED` in the Task State table below. A checked task means implementation and local verification are complete; it does **not** mean merged.

### Stage 1 - GitHub and collaboration rules (RG-00 follow-up)

- [x] **A01** Check local branch, dirty files, recent remote branches, and open PRs; report risks without changing code.
- [x] **A02** Confirm ownership of `src/ui/**` with Mohammad and dependency/contract process with Abdullah and Khaled.
- [x] **A03** Create or update `feat/ammar-core` from the latest `main` (only with Ammar's approval). Avoid coding on the stale `integration/Ammar` branch.
- [x] **A04** Put `AGENTS.md` and this roadmap in the repo root on an Ammar-owned branch; check that Codex reads them.
- [x] **A05** Review root `.gitignore`, `README.md`, `CONTRIBUTING.md`, PR template, and current dependencies. Change only what is needed.

**Merge gate M1:** Clear ownership, reviewed instructions, no change that breaks current code, relevant tests run, PR reviewed. **Then merge the foundation PR to `main`**; tell all contributors to sync with `origin/main`.

### Stage 2 - Contracts and source rules (RG-00 / RG-04 preparation)

- [x] **A06** Read every TypedDict field in `src/contracts.py`; explain its purpose with a small example request/report.
- [x] **A07** Agree as a team on unknown credits, blank prerequisites, unknown external IDs, verification status, and catalog source metadata.
- [x] **A08** Apply the smallest agreed contract/schema updates; avoid breaking existing names or function signatures where possible.
- [x] **A09** Check that Abdullah's state and UI can use the contract; coordinate changes before other branches depend on it.

**Merge gate M2:** Agreement recorded, compatibility reviewed, sample `AuditReport` works, tests pass. **Merge contract PR early**, then ask teammates to sync before finishing their modules.

### Stage 3 - Catalog reader (RG-04)

- [x] **A10** Review `src/core/catalog.py`: input files, row checks, error messages, and expected output.
- [x] **A11** Validate 7-character IDs, duplicates, source references, review status, and cycles.
- [x] **A12** Keep valid external prerequisite IDs unresolved; reject invalid structures. Handle unverified/no-prerequisite claims safely.
- [x] **A13** Test with small synthetic CSV examples: valid, duplicate, invalid ID, missing external ID, and unreviewed record. Do not change Khaled's catalog files.

### Stage 4 - Core eligibility and alternatives (RG-05 / RG-06)

- [x] **A14** Fix `checker.py` so unknown, blank, and incomplete rules return `needs_review` rather than `eligible`.
- [x] **A15** Test `eligible`, `ineligible`, `already_completed`, `needs_review`, and same-term prerequisite requests.
- [x] **A16** Confirm `alternatives.py` only returns verified eligible, not completed/requested, with up to 3 options; no unsupported seat claim.
- [x] **A17** Extend the shared request/check contracts, implement the 90-hour, department-approval, and final-semester Core rules, and run regression tests for `0142230`, `0142231`, and `0142490`. Keep incomplete coverage as `needs_review`.
- [x] **A17B** Implement and test placement-exam exemptions and major-elective limits without treating exempted degree credits as completed/passed hours.

**Merge gate M3:** Core unit tests and review pass; no unverified course marked eligible; no files from another teammate modified. **Merge core PR**, then ask teammates to sync so Abdullah can integrate stable functions.

### Stage 5 - Future web interface; technology deferred (new Ammar ownership; RG-09)

- [x] **A18** Confirm UI ownership and design input/output boundaries; do not edit `src/ui` before agreement.
- [ ] **A19** Create a simple input for completed courses, requested courses, and optional question after the web technology is selected.
- [ ] **A20** Create a readable `render_report(AuditReport)` view with status, missing IDs, citations, warnings, and alternatives.
- [ ] **A21** Show Arabic course names and handle RTL layout; include explicit disclaimer about source coverage and seat availability.
- [ ] **A22** Render a synthetic/sample `AuditReport` without waiting for an LLM or all team modules.

**Merge gate M4:** UI works with the agreed contract and a sample report, has no decision logic, and has been reviewed. **Merge UI PR**; teammates sync.

**Direction update:** Streamlit code has been removed. Do not build a replacement web interface until Ammar selects the technology.

### Stage 6 - Team module review and integration (RG-12)

- [x] **A23** Review Khaled's source-data PR for source URLs, coverage, review status, valid course IDs, and prerequisite rules. Do not mark screenshots verified on your own.
- [x] **A24** Review Khaled's name matcher PR for matching behavior, valid `source_ref`, and no eligibility decisions; PR #6 merged into `integration/Ammar` at `333379e`.
- [x] **A25** Review Abdullah's workflow PR: `run_advisor` contract, fallback, deterministic calls, and no LLM changes to statuses.
- [ ] **A26** Review the team's test changes: synthetic data only, important edge cases, meaningful assertions, and exact test results.
- [ ] **A27** Integrate approved modules into the selected future web interface using the existing interfaces, with clear fallback errors and basic comments.
- [x] **A28** Run three Core/Agent scenarios, including an unreviewed rule, without a web frontend or LLM.

**Merge gate M5:** For **each teammate PR**, recheck `origin/main`, files changed, conflicts, contract compatibility, requirements, tests, and review. Merge PRs in dependency order. Once all required modules are integrated and tested, **merge Ammar's integration PR** and tell the team to sync.

### Stage 7 - Release review (RG-16)

- [x] **A29** Run `python -m pytest -q` and capture the real outcome (45 passed on 2026-11-03).
- [ ] **A30** Start and manually check the selected future web interface with synthetic input.
- [ ] **A31** Audit warnings, Arabic output, and source refs; ensure no claim of official eligibility or seat availability.
- [ ] **A32** Remove unused complexity/dependencies; keep clean code and basic English README instructions.
- [ ] **A33** Review final changes and PRs with teammates; merge only after evidence passes.

**Merge gate M6:** All required reviews and checks pass. Merge reviewed release fixes to `main`, then ask all teammates to sync and make no direct writes to `main`.

## 7. Task state and next task

Update this table after every approved task. Do not claim a task is done based on intention alone.

| Field                     | Current value                                                                                                                                                                                                     |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Current task              | A17B placement-exam exemptions and major-elective limit                                                                                                                                                             |
| State                     | MERGED AND PUSHED TO INTEGRATION; complete suite passes 59 tests                                                                                                                                                    |
| Active working branch     | `integration/Ammar`                                                                                                                                                                                                |
| Last passing test command | `python -m pytest -q` - PASS (59 combined Matcher/Core tests)                                                                                                                                                       |
| Last PR checked           | GitHub reports no open PRs; PR #6 is merged at `333379e`; Ammar's feature work is integrated through `0feb031`                                                                                                    |
| Next merge gate           | M5 - integrate remaining reviewed team modules before a release PR to `main`                                                                                                                                        |
| Current blockers          | No Ammar Core blocker; remaining end-to-end Agent, evidence, data-verification, and future UI work is outside this completed A17B merge                                                                              |

After A01, select the **next uncompleted, unblocked** task in order. Never skip a dependency to call something done.

## 8. Merge checklist - use this every time

### Before merge

- [ ] **Fresh remote:** Fetch `origin`; confirm the target branch and PR head are current.
- [ ] **Clean scope:** Confirm the working tree and list the PR files. Do not overwrite unrelated work.
- [ ] **Correct owners:** Only agreed files changed. Ask before crossing ownership boundaries.
- [ ] **Clear purpose:** The PR has one understandable goal and no unrelated changes.
- [ ] **Contracts and dependencies:** Check `src/contracts.py`, `requirements.txt`, and imports for compatibility.
- [ ] **Safety:** Unknown or incomplete academic data stays `needs_review`; no agent or RAG code decides eligibility.
- [ ] **Tests:** Run the smallest useful checks and `python -m pytest -q` when available. Record the exact result.
- [ ] **Review:** Check conflicts, review comments, and required teammate approval. Ammar gives the final approval.

### Merge action

- Merge only the approved PR into the named target branch.
- Do not merge a dependent PR early.
- Do not merge into `main` when the task targets `integration/Ammar`.

### After merge

- Verify the PR is actually merged and record its merge commit SHA.
- Fetch again and confirm the local target branch matches the remote target branch.
- Run the relevant smoke checks again.
- Update this roadmap and tell the affected teammates to sync.

If any required item fails, write **DO NOT MERGE YET** and name the blocker. After all items pass, write **MERGE READY** before performing the merge.

### Typical workflow for Ammar (PowerShell)

```powershell
# Before first work on a new feature branch:
git switch main
git pull --ff-only origin main
git switch -c feat/ammar-core   # only if it does not exist yet

# After one approved task:
python -m pytest -q
git status --short
git diff --check
git diff --stat
# Stage only owned files, e.g.: git add src/core/catalog.py
# Commit/push and open PR only after Ammar approves.
```

**Never work directly on `main` after the foundation.** Don't run `git reset --hard`, force-push, edit another person's branch, or auto-merge.

### Teammate instructions after an approved PR merges

Send this to each teammate (run in their own clone; not on Ammar's computer):

```powershell
git status --short    # save/commit/stash work first, if needed
git fetch origin
git switch feat/their-branch
git merge origin/main
# Resolve any conflicts with the owner, run tests, then push their branch.
```

Ask them to notify you about contract requirements, new dependencies, or cross-file changes **before** opening a conflicting PR.

## 9. After-task report - Codex must display this every time

Use this exact structure with simple explanations:

```text
TASK: Axx - short name
STATUS: DONE / IN PROGRESS / BLOCKED
BRANCH: ...

WHAT CHANGED:
- ...
WHY:
- ...
FILES CHANGED:
- path - purpose
HOW IT WORKS:
- Input -> what Python does -> output
TESTS:
- command - PASS / FAIL / NOT RUN, with real output summary
TEAM IMPACT:
- Khaled: ... / Ammar: ... / Abdullah: ...
GIT REVIEW:
- Current changes vs main: ...
- New branch/PR changes detected: ...
- Possible conflicts: ...
MERGE DECISION:
- MERGE READY / DO NOT MERGE YET / NOT AT A MERGE GATE
- Reason: ...
NEXT TASK:
- Axx - ...
LESSON FOR AMMAR:
- What to understand and one practical way to verify it
```

After the report, update the task checkbox, state table, and change log **only if the status is supported by evidence**. Show the roadmap diff to Ammar. If roadmap updates would conflict with changes on another branch, explain and coordinate rather than overwriting.

## 10. Change log - append after each approved task

This is not a record of completed work yet. Each new entry should include date, task ID, branch, commit/PR link if available, files, tests, and merge status. Example template:

```markdown
### YYYY-MM-DD - Axx - Task name
- **Branch:** `feat/ammar-core`
- **Status:** DONE locally / READY FOR PR / MERGED / BLOCKED
- **Change:** One simple sentence.
- **Files:** `file1.py`, `file2.py`
- **Tests:** `python -m pytest -q` - PASS (actual count) / FAIL / NOT RUN
- **Other branches reviewed:** Khaled ..., Abdullah ...; remote checked at ...
- **Merge:** Not ready / PR #... pending / merged into `main` at SHA ...
- **What Ammar learned:** One or two basic sentences.
```

### 2026-10-30 - A01 - Repository status refresh

- **Branch:** `integration/Ammar`
- **Status:** DONE locally; no code changes
- **Change:** Checked the local branch, working tree, remote refs, teammate branches, and attempted the GitHub PR lookup.
- **Files:** `AMMAR_CODEX_ROADMAP.md` - status and evidence only
- **Tests:** NOT RUN - this was a read-only repository review
- **Other branches reviewed:** `origin/feat/khaled-data-rag` and `origin/feat/abdullah-agent`; `git fetch origin --prune` succeeded on 2026-10-30.
- **Merge:** Not ready; no code PR was created, and open PR status is unverified because the connected GitHub account cannot access the repository.
- **What Ammar learned:** A successful Git fetch verifies branch refs, but it does not prove that the GitHub connector can read pull requests.

### 2026-10-30 - A02 - Ownership and dependency process

- **Branch:** `integration/Ammar`
- **Status:** DONE locally; confirmed by Ammar
- **Change:** Ammar confirmed that everyone agrees on UI ownership, dependency coordination, and contract-change coordination; no code was changed.
- **Files:** None in the repository; roadmap status only
- **Tests:** NOT RUN - this task requires team confirmation, not code execution
- **Other branches reviewed:** `origin/feat/khaled-data-rag` and `origin/feat/abdullah-agent`; remote fetch succeeded.
- **Merge:** Not ready; this was a coordination task with no branch or PR change.
- **What Ammar learned:** Ownership and dependency rules are now agreed before editing shared or cross-team files.

### 2026-10-30 - A03 - Ammar feature branch

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; not pushed
- **Change:** Created the branch from the latest `origin/main` after Ammar approved starting Stage 1.
- **Files:** No code files changed.
- **Tests:** NOT RUN - branch setup only
- **Other branches reviewed:** `origin/main`, `origin/feat/khaled-data-rag`, and `origin/feat/abdullah-agent`.
- **Merge:** Not ready; no commit or push was made.
- **What Ammar learned:** A feature branch protects `main` while core work is developed.

### 2026-10-30 - A04 - Repository instructions

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; not committed
- **Change:** Added `AGENTS.md` and `AMMAR_CODEX_ROADMAP.md` to the repository root.
- **Files:** `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md`
- **Tests:** NOT RUN - documentation setup only
- **Other branches reviewed:** No teammate files were changed.
- **Merge:** Not ready; the documentation commit was pushed, but no code PR exists.
- **What Ammar learned:** Keeping the working rules inside the repository makes future sessions consistent.

### 2026-10-30 - A05 - Root configuration review

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; no configuration changes needed
- **Change:** Reviewed `.gitignore`, `README.md`, `CONTRIBUTING.md`, the PR template, and `requirements.txt`.
- **Files:** No root configuration files changed.
- **Tests:** NOT RUN - review-only task
- **Other branches reviewed:** Abdullah's branch still has a possible `requirements.txt` conflict.
- **Merge:** Not ready; the next code task has not started and no code PR exists.
- **What Ammar learned:** The current root setup is small, but dependency changes must be reviewed before merging.

### 2026-10-30 - Documentation commit and push

- **Branch:** `feat/ammar-core`
- **Status:** DONE; pushed to origin
- **Change:** Committed and pushed the repository instructions and roadmap.
- **Files:** `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md`
- **Tests:** NOT RUN - documentation-only change
- **Commit:** `561a0fa` - `docs: add project rules and roadmap`
- **Merge:** Not ready; this branch is not merged into `main`.
- **What Ammar learned:** The branch now has the project rules and roadmap on GitHub, while `main` is unchanged.

### 2026-10-30 - A06 - Shared contract explanation

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; no code changed
- **Change:** Explained every field in `src/contracts.py` and checked the request/report shape against the documented agent flow.
- **Files:** `src/contracts.py` was reviewed only; no file change.
- **Tests:** NOT RUN - review-only task
- **Other branches reviewed:** Abdullah's agent files are empty on `origin/main`; Khaled's branch adds folder structure only.
- **Merge:** Not ready; the Stage 2 contract changes are local and still uncommitted.
- **What Ammar learned:** Contracts are the shared input/output boundary; changing a field can affect the core, agent, RAG, UI, and tests.

### 2026-10-30 - A07 - Ammar data-rule decisions

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; leader decision recorded
- **Change:** Set safe rules: unknown credits use `None`; blank prerequisite coverage is `needs_review`; external prerequisite IDs stay unresolved and cannot approve a course; only verified rules can produce `eligible`; source references must resolve through the source-reference catalog.
- **Files:** `src/contracts.py` and this roadmap
- **Tests:** NOT RUN - decision and contract-design task
- **Team impact:** Khaled must include explicit prerequisite coverage and valid source references; the shared team must test unknown and unresolved cases.
- **Merge:** Not ready; Stage 2 changes are uncommitted.
- **What Ammar learned:** A leader decision must be written as a clear rule so every branch can implement the same behavior.

### 2026-10-30 - A08 - Small contract update

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; uncommitted
- **Change:** Changed course credits to `int | None` and added `prerequisite_review_status` to distinguish reviewed no-prerequisite coverage from missing data.
- **Files:** `src/contracts.py`
- **Tests:** `python -m py_compile src/contracts.py` - PASS; contract import - PASS.
- **Team impact:** Catalog loading must populate the new field later; no teammate file was changed.
- **Merge:** Not ready; downstream catalog and tests must be updated before integration.
- **What Ammar learned:** A small explicit field is safer than guessing from a missing prerequisite row.

### 2026-10-30 - A09 - Contract compatibility check

- **Branch:** `feat/ammar-core`
- **Status:** DONE locally; design review
- **Change:** Confirmed the documented `AdvisorState` and `AuditReport` fields can use the shared contract types; no agent or UI files were changed.
- **Files:** `src/contracts.py` was checked; `src/agent/**` and `src/ui/**` were not edited.
- **Tests:** NOT RUN - Abdullah's state/workflow and the UI are not implemented yet.
- **Team impact:** Abdullah must import the shared types; the UI must consume `AuditReport` without changing decisions.
- **Merge:** Not ready; agent/UI implementations are still pending.
- **What Ammar learned:** Compatibility can be checked at the boundary before the other modules are implemented.

### 2026-10-31 - Integration - PR #3 into `integration/Ammar`

- **Branch:** `integration/Ammar`
- **Status:** MERGED into integration branch; not merged into `main`
- **Change:** Merged Khaled's academic plan data and rules PR so the integration branch now contains the catalog handoff and knowledge structure.
- **Files:** `data/knowledge/README.md`, `data/plan/`, `src/knowledge/`
- **Tests:** `python -m compileall -q app.py src` - PASS; JSON parse check - PASS; `python -m pytest -q` - BLOCKED by installed `schemathesis` requiring missing `_pytest.subtests`; `python -m pytest -q -p no:schemathesis` - no tests ran.
- **Other branches reviewed:** `origin/feat/khaled-data-rag` and `origin/feat/abdullah-agent`; `git fetch origin --prune` succeeded on 2026-10-31.
- **Merge:** PR [#3](https://github.com/loplop05/Register-Guard/pull/3) merged into `integration/Ammar` at `7511634949c466e5c974b19651f01e57f7db9cb2`; PRs #1 and #2 were already merged; Abdullah has no open PR.
- **What Ammar learned:** The integration branch is a safe staging area, but merging data does not mean the rules are verified or implemented in the deterministic core.

### 2026-10-31 - Core compatibility pass - A10-A17

- **Branch:** `integration/Ammar`
- **Status:** IN PROGRESS; committed locally, not pushed
- **Change:** Added fail-closed catalog and checker behavior for seven-digit IDs, unknown credits, unresolved external prerequisites, missing prerequisite coverage, and optional agent explanations.
- **Files:** `src/core/catalog.py`, `src/core/checker.py`, `app.py`, `AMMAR_CODEX_ROADMAP.md`
- **Tests:** `python -m compileall -q app.py src` - PASS; catalog smoke check - PASS (`61` courses, `37` rules); inline safety cases - PASS; `python -m pytest -q` - BLOCKED by installed `schemathesis` requiring `_pytest.subtests`; `python -m pytest -q -p no:schemathesis` - no tests ran.
- **Other branches reviewed:** Khaled's PR #3 is merged; Abdullah's branch has duplicate catalog files, an incomplete workflow, and dependency conflicts, so it was not merged.
- **Merge:** Local compatibility commit is not ready for `main`; source-reference mapping and teammate modules remain incomplete.
- **What Ammar learned:** Compatibility means every module must share the same contract, but safety still requires the core to return `needs_review` when the data is incomplete.

### 2026-11-02 - A10-A28 - Integration branch completion pass

- **Branch:** `integration/Ammar`
- **Status:** IN PROGRESS; local changes are uncommitted
- **Change:** Hardened catalog validation and malformed-ID handling, made deterministic Agent calls independent of optional LangChain imports, added the Streamlit report renderer, and verified the merged PR #4 workflow.
- **Files:** `src/core/catalog.py`, `src/core/checker.py`, `src/agent/workflow.py`, `app.py`, `src/ui/__init__.py`, `src/ui/components.py`, `AMMAR_CODEX_ROADMAP.md`
- **Tests:** `python -m compileall -q app.py src` - PASS; focused catalog/Core/Agent/UI smoke checks - PASS; `python -m streamlit run app.py --server.headless true --server.port 8502` - PASS startup; `python -m pytest -q` - BLOCKED by installed Schemathesis requiring `_pytest.subtests`; `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q` - no tests collected.
- **Other branches reviewed:** PR #4 from `feat/abdullah-agent-pr` is merged into this branch at `29f7c58`; Khaled's source-reference catalog, matcher, and RAG remain placeholders; shared regression tests are still incomplete.
- **Merge:** DO NOT MERGE YET; local verification is good, but regression tests and Khaled-owned source/RAG work are still missing.
- **What Ammar learned:** Optional Agent dependencies should not prevent the deterministic Core or the UI fallback from running. Missing prerequisite coverage must remain `needs_review` until the data owner provides explicit reviewed coverage.

### 2026-11-02 - UI direction - Streamlit deferred

- **Branch:** `integration/Ammar`
- **Status:** DEFERRED; no code changes to the prototype
- **Change:** Recorded that Streamlit is temporary and the final web platform will be selected later.
- **Files:** `AMMAR_CODEX_ROADMAP.md`
- **Tests:** NOT RUN - planning-only update
- **Other branches reviewed:** None; no teammate branch was changed.
- **Merge:** Not applicable; no PR or merge was created.
- **What Ammar learned:** The Core and Agent contracts can stay stable while the final web interface is chosen later.

### 2026-11-02 - Remove Streamlit prototype

- **Branch:** `integration/Ammar`
- **Status:** DONE locally; uncommitted
- **Change:** Removed the Streamlit entrypoint, UI renderer, dependency, and setup command; kept the Core and Agent contracts available for a future web client.
- **Files:** `app.py` deleted, `src/ui/**` deleted, `requirements.txt`, `README.md`, `AMMAR_CODEX_ROADMAP.md`
- **Tests:** `python -m compileall -q src` - PASS; Core/Agent smoke checks - PASS; pytest with plugin autoload disabled - no tests collected.
- **Other branches reviewed:** No teammate branch was changed; Khaled knowledge and shared testing placeholders remain.
- **Merge:** Not ready; future web technology is not selected and tests are not collected.
- **What Ammar learned:** Removing the temporary frontend does not change the shared deterministic Core or Agent workflow.

### 2026-11-02 - A23 - Review Khaled PR #5

- **Branch:** `integration/Ammar`
- **Status:** DONE locally; merge blocked by the project checklist
- **Change:** Reviewed PR #5's six Khaled-owned data/documentation files and verified that it preserves explicit prerequisite coverage and project-confirmed special-rule metadata.
- **Files:** `AMMAR_CODEX_ROADMAP.md` - recorded review evidence; no Khaled-owned file was edited.
- **Tests:** `rtk python -m compileall -q src` - PASS; `rtk python -m unittest discover -v` - PASS with 0 tests; `rtk python -m pytest -q -p no:schemathesis` - no tests ran; merged-result catalog/JSON smoke check - PASS (`61` courses, `37` rules, `37` verified coverage, `24` needs_review coverage).
- **Other branches reviewed:** `origin/feat/khaled-data-rag` at `bc497e3`; PR #6 targets that branch and remains stacked. `git fetch origin --prune` succeeded on 2026-11-02.
- **Merge:** PR #5 remains open and unmerged because no teammate review or CI status is recorded. PR #6 was not merged or edited.
- **What Ammar learned:** A clean merge simulation can prove the data fits the current Core, but the team merge gate still needs independent review evidence before remote merge.

### 2026-11-02 - A23 - Merge Khaled PR #5

- **Branch:** `integration/Ammar`
- **Status:** MERGED into integration branch; not merged into `main`
- **Change:** Merged PR #5's six Khaled-owned academic data and documentation files into `integration/Ammar`.
- **Files:** `data/knowledge/README.md`, `data/plan/KHALED_REGISTERGUARD_HANDOFF.md`, `data/plan/README.md`, `data/plan/academic_rules.json`, `data/plan/courses.csv`, `data/plan/plan_metadata.json`.
- **Tests:** `rtk python -m compileall -q src` - PASS; catalog/JSON smoke check - PASS (`61` courses, `37` rules, `37` verified coverage, `24` needs_review coverage); `rtk python -m unittest discover -v` - PASS with 0 tests; `rtk python -m pytest -q` - BLOCKED by installed Schemathesis/_pytest.subtests mismatch; `rtk python -m pytest -q -p no:schemathesis` - no tests ran; `rtk git diff --check` - PASS.
- **Other branches reviewed:** `origin/feat/khaled-data-rag` remains at `bc497e3`; PR #6 remains open against that branch and was not merged or edited. Remote fetch succeeded on 2026-11-02.
- **Merge:** PR #5 merged remotely and locally at `c5269a953344a9cfe5ae784b26888d382a1bf243`; `integration/Ammar` is synchronized with `origin/integration/Ammar`.
- **What Ammar learned:** Merging PR #5 makes Khaled's reviewed data available to the integration Core, but it does not implement the special academic rules or merge the dependent matcher PR.

### 2026-11-02 - Process update - shared testing and clear roadmap

- **Branch:** `integration/Ammar`
- **Status:** DONE locally; documentation/process update only
- **Change:** Made testing a shared responsibility for Khaled, Ammar, and Abdullah; removed the separate testing-owner dependency; simplified the roadmap instructions and merge checklist; replaced garbled dash characters with plain hyphens.
- **Files:** `AMMAR_CODEX_ROADMAP.md`, `AGENTS.md`
- **Tests:** Documentation checks - PASS; no Python code changed.
- **Other branches reviewed:** No teammate branch was changed; `git fetch origin --prune` succeeded on 2026-11-02.
- **Merge:** Not applicable; no product-code PR was created.
- **What Ammar learned:** A clear owner and test checklist lets any of the three developers finish and verify a task without waiting for one specific tester.

### 2026-11-03 - A17 - Special academic rules and safe coverage

- **Branch:** `feat/ammar-special-rules`
- **Status:** DONE and included in pushed branch commit `29b9473`
- **Change:** Added a backward-compatible academic context, structured unmet conditions, validated special-rule loading, deterministic 90-hour/approval/final-semester checks, and an explicit full-coverage safety flag.
- **Files:** `src/contracts.py`, `src/core/academic_rules.py`, `src/core/catalog.py`, `src/core/checker.py`, `src/core/alternatives.py`, `src/core/__init__.py`, `src/core/README.md`, `tests/__init__.py`, `tests/test_special_rules.py`, `AMMAR_CODEX_ROADMAP.md`.
- **Tests:** Initial A17 suite - PASS (13 tests); after PR #6 integration, combined `unittest` and pytest runs - PASS (44 Matcher/Core tests); default pytest - FAIL before collection because the installed Schemathesis plugin requires missing `_pytest.subtests`.
- **Other branches reviewed:** PR #6 at `bf3c1a1`, Abdullah's merged PR #4 branch, and Abdullah's separate WIP branch; remote fetch succeeded on 2026-11-03.
- **Merge:** Ready for Core/Contract PR review. Khaled's coverage confirmation and Abdullah's Agent integration remain separate owner tasks and are not silently included.
- **What Ammar learned:** Passing a known special condition is not enough for `eligible`; complete prerequisite coverage must also be confirmed by the data owner.

### 2026-11-03 - A24 - Merge RG-07 Course Matcher PR #6

- **Branch:** `feat/ammar-special-rules`, updated to `origin/integration/Ammar` at `333379e`
- **Status:** PR #6 MERGED into Integration; A17 work was later committed and pushed at `29b9473`
- **Change:** Re-reviewed and merged Khaled's six-file RG-07 matcher PR, then fast-forwarded the Ammar special-rules branch to the merge commit without overwriting local Core/Contract work.
- **Files:** PR #6 added `data/plan/RG07_ALIAS_REVIEW.md`, `data/plan/course_aliases.csv`, `src/knowledge/RG07_HANDOFF.md`, `src/knowledge/course_matcher.py`, `src/knowledge/test_course_matcher.py`, and updated `src/knowledge/README.md`; one shared matcher-to-Core regression test was added in `tests/test_special_rules.py`.
- **Tests:** Pre-merge matcher simulation - PASS (30 tests); combined local `unittest` - PASS (44 tests); `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 rtk python -m pytest -q` - PASS (44 tests); `rtk git diff --check` - PASS with line-ending warnings only.
- **Other branches reviewed:** PR #6 head `bf3c1a1`; target `origin/integration/Ammar`; no overlapping Contract/Core files; remote fetch succeeded before and after merge.
- **Merge:** PR #6 merged into `integration/Ammar` at `333379e46a8ce221f42999a172ea0f9866541bef`. Not merged into `main`.
- **What Ammar learned:** The Matcher converts a reviewed name or alias to a canonical course ID; the Core then applies academic rules and remains the only source of eligibility status.

### 2026-11-03 - A17/A29 - Compatibility pass and branch delivery

- **Branch:** `feat/ammar-special-rules`
- **Status:** PUSHED at `29b9473`; READY FOR PR REVIEW
- **Change:** Made the new coverage flag backward-compatible while still fail-closed; aligned the root README, contribution workflow, and PR checklist with the merged Matcher and special-rule contracts; added repository-local pytest isolation for the broken global Schemathesis plugin.
- **Files:** Ammar-owned/shared Contract, Core, root configuration/documentation, roadmap, PR template, and regression tests only. No Abdullah- or Khaled-owned working files were edited.
- **Tests:** `python -m pytest -q` - PASS (45 tests); focused `unittest` - PASS (45 tests); `python -m compileall -q src tests` - PASS; `git -c core.safecrlf=false diff --check` - PASS.
- **Other branches reviewed:** PR #6 is merged at `333379e`; the current branch is based on that integration commit. Remote state was refreshed on 2026-11-03.
- **Merge:** Feature branch pushed and ready to open for review; not authorized or merged into `integration/Ammar` or `main`.
- **What Ammar learned:** Input is a matched course ID plus optional student facts; the Core validates rules and returns a fixed status; the Agent must pass these facts through without changing the status.

### 2026-11-03 - Integration - A17/A29 into `integration/Ammar`

- **Branch:** `integration/Ammar`
- **Status:** MERGED AND PUSHED; not merged into `main`
- **Change:** Fast-forwarded the complete reviewed `feat/ammar-special-rules` branch onto the integration branch, preserving merged PR #6 and adding the stable Contract/Core special-rule flow, shared tests, and aligned project documentation.
- **Files:** 15 Ammar-owned/shared files from commits `29b9473` and `0feb031`; no conflict resolution and no teammate-owned working files changed.
- **Tests:** Pre-merge and post-merge `python -m pytest -q` - PASS (45 tests); `python -m compileall -q src tests` - PASS; diff checks - PASS.
- **Other branches reviewed:** GitHub reports no open PRs. `origin/feat/abdullah-agent` is a divergent WIP branch with unreviewed data/dependency changes and must sync before a focused Agent PR. No RG-08 branch exists on the remote.
- **Merge:** Integration is current and safe as a team base. **DO NOT MERGE TO `main` YET** because Agent context/Matcher wiring, workflow tests, RG-08, and remaining data verification are incomplete.
- **What Ammar learned:** Integration now contains the reviewed Matcher, shared Contracts, and deterministic Core; the next dependency is teammate wiring and evidence, not more eligibility logic in the Agent.

### 2026-11-03 - A17B - Placement exemptions and elective limits

- **Branch:** `feat/ammar-placement-electives`
- **Status:** COMMITTED at `f3b3245`; MERGED AND PUSHED to `integration/Ammar`
- **Change:** Validated placement/elective rule data; implemented `0-49`, `50-79`, and `80-100` placement outcomes; kept exemptions separate from passed hours; enforced the three-course major-elective cap in direct checks and alternatives; added structured condition codes.
- **Files:** `src/contracts.py`, `src/core/academic_rules.py`, `src/core/context_rules.py`, `src/core/checker.py`, `src/core/alternatives.py`, `src/core/__init__.py`, `src/core/README.md`, `README.md`, `tests/test_special_rules.py`, `AMMAR_CODEX_ROADMAP.md`.
- **Tests:** Focused Core suite - PASS (29 tests); `python -m pytest -q` - PASS (59 tests); `python -m compileall -q src tests` - PASS; diff check - PASS.
- **Other branches reviewed:** No teammate branch was modified; work started from synchronized `integration/Ammar` at `0034466` after a successful remote fetch.
- **Merge:** Fast-forwarded into `integration/Ammar` after Ammar's explicit approval; not merged into `main`.
- **What Ammar learned:** Placement exemptions can satisfy course prerequisites, but only the explicit completed/passed-hour input may satisfy the 90-hour gate.

### 2026-11-03 - Integration - A17B into `integration/Ammar`

- **Branch:** `integration/Ammar`
- **Status:** MERGED AND PUSHED; not merged into `main`
- **Change:** Fast-forwarded the reviewed placement-exam and major-elective implementation from `feat/ammar-placement-electives` without conflicts or cross-owner edits.
- **Files:** Ten Ammar-owned/shared Contract, Core, documentation, roadmap, and test files from `f3b3245`.
- **Tests:** Pre-merge and post-merge `python -m pytest -q` - PASS (59 tests); `python -m compileall -q src tests` - PASS; diff checks - PASS.
- **Other branches reviewed:** The feature branch was exactly one commit ahead of `origin/integration/Ammar`; remote refresh confirmed no target movement before merge.
- **Merge:** Integration contains the complete A17B implementation. **DO NOT MERGE TO `main` YET** until the end-to-end phase is reviewed.
- **What Ammar learned:** A fast-forward merge preserves the reviewed feature commit exactly and makes the updated Core contract available from the shared integration branch.

## 11. Ready-to-use Codex prompts

**Beginning of a new session:**

> Read `AGENTS.md` and `AMMAR_CODEX_ROADMAP.md`. Refresh GitHub branch and PR information. Check my local working tree. Do not change files yet. Show me the next uncompleted, unblocked task, what you plan to edit, why, and the merge risks. Teach me in simple English.

**After approving a task:**

> Work only on task Axx using the current contract and owner rules. Keep code simple and comments in basic English. Run relevant tests. Then give the full after-task report, update the roadmap accurately, and tell me if we are ready for the next PR gate. Do not commit, push, or merge without permission.

**Before reviewing a teammate PR:**

> Read the latest roadmap and fetch remote changes. Compare this PR with `origin/main` and check file ownership, contracts, dependency updates, tests, and conflicts. Show me a small summary and an explicit MERGE READY or DO NOT MERGE YET decision. Do not merge it.

**After a PR is merged:**

> Verify the PR really merged into `main`, show which files changed, record the merged SHA and test evidence, update the roadmap log, and write the exact short message I should send teammates to sync their own branches.

---

**Always check, then explain, then change, then test, then explain again.** Ammar remains the final merge decision-maker.
