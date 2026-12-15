# RegisterGuard Integration Gate Checklist

Use this checklist before reviewing or merging any teammate work. Team PRs
target `integration/Ammar`; only a reviewed release PR may target `main`.
Eligibility remains owned by the deterministic Core.

## Current snapshot

- Checked: 2026-12-16 (Asia/Amman); `integration/Ammar` is at `d380ef8`, `origin/main` at `209a86f`; PRs #32 through #35 are merged and no PRs are open.
- AM-51/AM-52/AM-54/AM-55 implementations: English-name provenance, Advisor API contracts, Khaled's final Knowledge acceptance handoff, and Ammar's fail-closed Gateway receiver are on `integration/Ammar`
- `origin/main`: `209a86f`; integration is not a release to `main`
- PR #25: its 24-file head `1df6d2f` is integrated into `integration/Ammar`; shared catalog/API tests were reconciled on the target branch
- PR #26: merged into integration at `9cd6991`
- PR #29: reviewed and merged into integration at `4e5c810`; its only changed file was Abdullah's Agent handoff
- PR #30: reviewed and merged into integration at `e6674c3`; nine Knowledge, evidence-validation, test, and handoff files, with no Core, Agent, frontend, or dependency changes
- Integration verification: Python 654 passed, 0 skipped on the AM60 integration baseline; the current local post-PR #35 run also passed 654/654. PR #35 is documentation-only and GitHub has no CI run for its head.
- AM-55 frontend: Advisor remains disabled unless the readiness API reports `configured` and `content_release: approved`; the current backend reports `review_pending`. PR #31's S04 caller is merged at `a1f24b5`.
- PR #34: merged at `b0b2bae`. Khaled's later Edge report records 160/160 bilingual Completed/Desired clicks, pan/zoom, selection/details, S09/Advisor navigation, zero Advisor POSTs, and 23/23 focused CourseTree tests. The earlier Edge/Chrome automation runner still has a checkbox-focus limitation; manual keyboard verification remains open.
- PR #35: merged at `ed306da`; its eight changed files are documentation and the source-review register, with no runtime code or dependencies. Exact index and selector hashes and 61 project-use attestations were verified; public/source rights and academic approval remain separate gates.
- Earlier nine-case report on PR #32: 3 PASS (J05/J06/J11), 0 FAIL, 6 BLOCKED (J01/J12/J13/J14/J18/J23) because that environment lacked the Knowledge dependencies. Khaled's later AM-74 report verifies the Knowledge runtime and local traces; the shared API now reports `deepseek=missing`, so configure DeepSeek before the HTTP rerun. The prior full 24-case disposition remains 5 PASS / 0 FAIL / 19 BLOCKED until retested.
- AM-56 S08 frontend: the Gateway now forwards the optional `approved_sources` field and S08 renders it only after strict approval/schema validation; selected-course citations must match the course context. The API runtime currently returns only `conversation_id`, `kind`, and `text`, so no citation bundle is populated.
- AM-56 integration checks: Python 613, frontend 78, lint, typecheck, build, compileall, and `git diff --check` passed. The live Arabic and English API smoke returned `200/review` with no citations while release remains `review_pending`. Build keeps the existing >500 kB chunk warning.
- API citation projection remains blocked: the public response schema is ready for a strict optional bundle, but the runtime has no trusted approved-bundle provider. Do not accept approval flags or source records from Agent/model state. Ammar confirmed project-scope authorization on 2026-12-15; PR #35 records it across the 61-course source register. Applicable source/display rights, independent academic review, and release approval remain prerequisites.
- PR #25 had no GitHub Actions runs or commit status checks at its head; the integration suite was run after conflict resolution

PR #25 initially conflicted with the shared `src/contracts.py`,
`src/core/catalog.py`, and `tests/test_web_api.py` updates. The integration
merge resolves those overlaps on the target branch; the final Python and
frontend suites were run against the reconciled result.

## AM-74 Knowledge readiness update

Khaled's verified PR #32 report ([comment](https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7750503890)) confirms the pinned index/selector, local Knowledge dependencies/model, Catalog 61/61, and 159 focused tests. Local J02 and J18 checks passed; J23's local safe projection check passed. The shared API still reports `deepseek=missing`; 11 targeted HTTP requests returned 503 `detail`. Configure the authorized DeepSeek setting, rerun the HTTP cases, then record a fresh 24-case disposition. The prior 5 PASS / 0 FAIL / 19 BLOCKED result remains current until then.

## AM-73 final closeout order

1. **Ammar:** configure the already-authorized DeepSeek setting in the approved
   shared runtime; keep credentials out of chat and logs. Khaled verifies the
   Knowledge pins and evidence observations.
2. **Abdullah + Khaled:** once readiness confirms DeepSeek is configured, rerun
   J01/J12/J13/J14/J18/J23 over HTTP; confirm J18 returns zero evidence and
   correlate J23 through HTTP, LangGraph, KnowledgeAPI, and the safe public
   response. Then rerun the full 24-case matrix.
3. **Khaled + independent reviewer:** complete K2 judgments and freeze/run K3
   using reviewer-authored cases and key. Record source-specific rights separately.
4. **Ammar:** close the full Planner-to-Results-to-Advisor and desktop/tablet
   accessibility review; follow with AM-35 mobile review. Then run AM-10.
5. Keep `content_release: review_pending` until acceptance, independent review,
   source rights, and release approval are recorded. A `main` promotion is a
   separate reviewed and explicitly approved release action.

## AM-51 contract review decision

- The Catalog contract carries `name_en` with its `name_en_classification` as a
  pair. Only the four declared classifications are accepted. A missing,
  malformed, duplicate, incomplete, or mismatched sidecar disables every
  English label for that load; it does not affect eligibility rules or catalog
  availability. The Catalog API returns the pair only when both values pass
  validation.
- The 61-row title sidecar on PR #25 matches the 61-row review matrix by
  course ID, English title, and classification. Frontend display of the
  classification still needs agreement with the UI owner; no UI behavior was
  changed in AM-51.
- **Advisor request:** preserve `message` and `conversation_id`; the backend API
  now accepts omitted/null `course_context` or the exact object
  `{ "course_id": "0114150" }`. It validates seven ASCII digits and current
  Catalog membership, then passes the ID only as an ephemeral hint for that
  invocation. It does not populate Core academic context, completed courses,
  or desired courses. Ammar's route-level Gateway receiver validates router
  state and keeps sending disabled while `content_release` is `review_pending`;
  Abdullah's S04 caller merged at `a1f24b5`.
- **Advisor response:** preserve `conversation_id`, `kind`, and `text`; the API
  schema defines optional `approved_sources` with strict allowlisted citation
  fields, matching course IDs, 1-10 citations, and all three approval flags.
  The runtime does not populate the bundle, and null is omitted from API
  responses. No sources or drafts reach students while approval gates remain.
- **Fallback behavior:** conflicting, multi-course, malformed, unknown, and
  unsupported selected-course requests clarify before retrieval. The Agent's
  ephemeral channel is scoped to one graph invocation.
- Any missing, stale, or mismatched evidence/source/release approval preserves
  the existing review/unavailable response and omits the citation bundle. No
  paths, hashes, scores, prompts, raw evidence, or approval records cross the
  API boundary. The Core remains the only eligibility authority.
- PR #25 and PR #30 code/data are integrated into `integration/Ammar`. PR #30
  fixes the `0420134` LF/CRLF metadata fingerprint check while still rejecting
  content drift. Ammar confirmed on 2026-12-15 that department authorization
  covers use of course materials, IDs, and related information within the
  project scope. Independent academic evidence review, held-out reviewer
  evaluation, six PDF hash discrepancies, and four incomplete legacy records
  remain unresolved; this confirmation does not itself complete content or
  student-facing release approval. Khaled's report records 133 technically
  verified chunks
  and 353 blocked chunks; no public source is approved. S08 now mounts the
  `ApprovedSources` view, but the runtime does not populate `approved_sources`
  and `content_release` remains `review_pending`. **DO NOT MERGE integration to
  `main` or enable student-facing sources yet.**
- The Gateway forwards safe text and the optional `approved_sources` bundle.
  The frontend validates the exact approval flags and citation schema, and
  matches citations to the selected course when S04 supplied one. Before any
  release readiness is changed to `approved`, Abdullah must supply the backend
  citation projection and the team must pass the bilingual joint scenarios.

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

- [X] Ammar confirmed department authorization for project-scope use of course
  materials, identifiers, and related information on 2026-12-15.
- [X] K-1 project-scope confirmation and source-group constraints are recorded
  in PR #35 and the 61-course source authorization register.
- [ ] Independent human evidence review covers representative successes,
  failures, B133, Arabic extraction, limited profiles, shared sources, and
  unsupported/mixed requests.
- [ ] A blind or held-out benchmark is complete and reports citation/locator
  correctness, unsupported answers, Arabic/English results, and failures.
- [X] K-4 handoff records the evaluated index/selector hashes, environment,
  test counts, limitations, and reproducibility procedure; the hashes match the
  provisioned index and active selector. K-2/K-3 review execution remains open.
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

Current decision: **DO NOT MERGE YET** into `main`. Integration contains newer
frontend, Core, Agent, and Khaled Knowledge work than `main`. PR #25 is
integrated into `integration/Ammar`; project-scope source-use authorization is
confirmed by Ammar, while independent academic review, held-out evaluation,
exact source-version reconciliation,
frontend provenance display agreement, and final joint live tests remain
incomplete. The RG08 student-facing answer and citation path stays disabled;
no official registration claims are authorized.
