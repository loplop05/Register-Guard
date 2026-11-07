# RegisterGuard Integration Gate Checklist

Use this checklist before reviewing or merging any teammate work. Team PRs
target `integration/Ammar`; only a reviewed release PR may target `main`.
Eligibility remains owned by the deterministic Core.

## Current snapshot

- Checked: 2026-11-07
- Current branch: `feat/ammar-core-input-validation` (published feature branch)
- Integration base: `origin/integration/Ammar` at `d1342a4`
- GitHub PRs #7 and #8: verified closed and merged
- Open PRs: none
- RG-08 branch/API: not delivered
- Integration baseline: 159 tests passed; current local branch: 168 tests passed
- Prerequisite coverage: 61/61 pilot rows confirmed for project use by PR #8, not independently university-certified
- PR #7 Agent review: completed; boundary and full-graph fake-model tests pass
- Python workflow: published on Ammar's feature branch; GitHub run not yet available

## Gate 1 - Basic review

- [ ] Fetch `origin` and record the exact PR head and base SHAs.
- [ ] Confirm the PR targets `integration/Ammar`, unless it is the final release PR.
- [ ] Review changed files for ownership and unexpected files.
- [ ] Check contracts, dependencies, source refs, and test results.
- [ ] Confirm no personal student data, private records, or official-registration claims.
- [ ] Review the complete proposed diff; do not infer readiness from a branch name.

## Gate 2 - Abdullah Agent work

- [X] Intake keeps completed and desired courses separate.
- [X] The Agent uses the reviewed Matcher API for one complete reference.
- [X] `ambiguous` and `not_found` lead to clarification, never a guessed ID.
- [X] `academic_context` is forwarded to both Core calls.
- [X] The Agent never changes Core statuses or creates eligibility decisions.
- [X] `eligible`, `ineligible`, `already_completed`, and `needs_review` are preserved.
- [X] Missing facts produce clarification or `needs_review`.
- [X] Fallback reports have empty result lists, safe user text, and no fabricated evidence.
- [X] Technical exception details do not appear in user-facing warnings.
- [X] Synthetic tests cover valid, blocked, and `needs_review` requests.

## Gate 3 - Khaled Matcher and source data

- [ ] Matcher returns canonical seven-digit string IDs, preserving leading zeroes.
- [ ] Matcher returns `matched`, `ambiguous`, or `not_found` with valid source refs.
- [ ] Unreviewed aliases and invalid data fail safely.
- [ ] Matcher never checks eligibility or invents a course ID.
- [ ] Catalog schemas validate IDs, duplicates, credits, source refs, and review status.
- [X] Prerequisite coverage is explicit; blank or missing coverage is not complete.
- [ ] Unknown external prerequisite IDs remain `needs_review`.
- [ ] Academic rules are verified and unsupported rule conditions are rejected.
- [ ] Synthetic catalog/data tests pass; no personal records are included.

## Gate 4 - Khaled RG-08 evidence/RAG work

- [ ] A real implementation, API, corpus/manifest, and tests exist.
- [ ] Evidence preserves course ID, source, version/year, and page/section when available.
- [ ] Arabic and English content are handled and evaluated.
- [ ] Empty or ambiguous retrieval stays explicit; no unsupported answer is filled in.
- [ ] Evidence explains course content only and never changes Core eligibility.
- [ ] Retrieval errors produce safe warnings and no fabricated citations.
- [ ] Indexes and source files are reviewed for size, permissions, and private data.

## Required verification commands

Run the smallest relevant tests first, then the full gate:

```powershell
python -m unittest tests.test_interface_contract -q
python -m unittest tests.test_special_rules -q
python -m unittest src.knowledge.test_course_matcher -q
python -m pytest -q
python -m compileall -q src tests
git diff --check
```

Record the real result for every command. A zero-test run is not a pass.

## Decision

- **REVIEW READY:** ownership, contracts, tests, safety, and the proposed diff have been reviewed; blockers are recorded.
- **MERGE READY:** every relevant gate passes, the target/base is current, no overlap remains, and Ammar explicitly approves the merge.
- Otherwise report **DO NOT MERGE YET** with named blockers.

Current decision: **DO NOT MERGE YET**. RG-08 delivery, current UI decisions,
release-environment verification, and final release review remain incomplete.
The AM-14 Core input-validation change on Ammar's feature branch also needs its own reviewed PR.
