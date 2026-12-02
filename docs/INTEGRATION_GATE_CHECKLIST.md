# RegisterGuard Integration Gate Checklist

Use this checklist before reviewing or merging any teammate work. Team PRs
target `integration/Ammar`; only a reviewed release PR may target `main`.
Eligibility remains owned by the deterministic Core.

## Current snapshot

- Checked: 2026-12-02
- Current branch: `integration/Ammar` at `02ed806`
- PRs #9-#12: reviewed and merged into `integration/Ammar`
- RG-08 branch/API: integrated for internal, fail-closed use
- Current local suite: 485 tests passed
- AM-22 Core safety regressions: malformed context and unreviewed prerequisite
  cases return structured `needs_review`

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
- [ ] Prerequisite coverage is explicit; blank or missing coverage is not complete.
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

Current decision: **DO NOT MERGE TO `main` YET**. The integration branch passes
its local gates, but RG-08 source authorization and independent evidence review,
real Agent-to-RG08 runtime smoke, UI transport/ownership decisions, stale
documentation cleanup, and the final release audit remain incomplete.
