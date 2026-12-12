# RegisterGuard Integration Gate Checklist

Use this checklist before reviewing or merging any teammate work. Team PRs
target `integration/Ammar`; only a reviewed release PR may target `main`.
Eligibility remains owned by the deterministic Core.

## Current snapshot

- Checked: 2026-12-04
- Current remote integration branch: `origin/integration/Ammar` at `cab75e0`
- Current remote main branch: `origin/main` at `f3ca81e5`
- PRs #9-#12: reviewed and merged into `integration/Ammar`
- PR #13: frontend-safe handoff integrated locally and published on the current baseline
- PR #14: reviewed and merged into `integration/Ammar` as `8a80d1b`
- PR #15: reviewed and merged backend integration into `main` as `f3ca81e5`
- RG-08 branch/API: integrated for internal, fail-closed use
- Exact merged-tree suite: 507 tests passed
- AM-23 Core safety regressions: malformed/unknown inputs, academic context,
  and placement boundaries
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

## Gate 5 - Khaled finalization before frontend integration

Use [`KHALED_FINAL_HANDOFF.md`](KHALED_FINAL_HANDOFF.md) as the owner checklist.

- [ ] Source authorization and redistribution limits are recorded.
- [ ] Independent human evidence review covers representative successes,
  failures, B133, Arabic extraction, limited profiles, shared sources, and
  unsupported/mixed requests.
- [ ] A blind or held-out benchmark is complete and reports citation/locator
  correctness, unsupported answers, Arabic/English results, and failures.
- [ ] Exact evaluated index/selector hashes, environment, test counts,
  limitations, and handoff are reproducible.
- [X] Focused RG08 tests, full synthetic regression, compilation, and diff
  checks pass on the synchronized baseline.
- [X] Direct live KnowledgeAPI and Agent-adapter smoke passes for reviewed,
  Core-delegated, and limited-profile cases with empty public answers and no
  raw evidence exposure.
- [X] Local DeepSeek graph and FastAPI Advisor smoke ran with synthetic English
  and Arabic questions. English reached KnowledgeAPI and returned a fixed
  review reply. Arabic now routes through Matcher and KnowledgeAPI; a live
  relevance rejection remained a safe review reply. This is runtime evidence,
  not content release approval.
- [ ] Repeat the full bilingual graph and browser journey after final RG08
  evidence review and any Agent grounding changes; record the final results.
- [X] React, FastAPI, and the Advisor gateway are selected and connected on a
  local feature branch. Release and integrated UI acceptance remain open.

**Frontend readiness definition:** the local transport is implemented, while
Gate 5 content acceptance remains open. Do not call the backend 100% ready or
release RG08 content until every Gate 5 item is verified. This does not approve
a release merge into `main`.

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

Current decision: **BACKEND MERGED TO `main` FOR INTERNAL ENGINEERING**.
The exact main tree passes the synthetic and compilation gates and contains no
content difference from the verified integration tree. Independent human
evidence review was skipped, the fresh benchmark is not independently authored,
source redistribution rights are not independently verified, and full DeepSeek
graph smoke is not run. These remain evidence/release limitations; they do not
authorize student-facing evidence or official registration claims.
