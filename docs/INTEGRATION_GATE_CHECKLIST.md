# RegisterGuard Integration Gate Checklist

## Approved university MVP acceptance (2026-12-22)

Ammar explicitly approved replacing the mandatory 122-case K3 and three-run
matrix with one focused bilingual browser pass and targeted independent reviews:
Khaled reviews source/citation boundaries; Abdullah reviews Advisor routing and
Core safety. Formal screen-reader speech certification is deferred; keyboard,
control labels, RTL/LTR, mobile reflow and critical accessibility defects remain
in scope. Historical failed scores and missing evidence remain unchanged.

Required: deterministic Core correctness, existing regressions, real English and
Arabic messaging, safe Knowledge abstention, source-specific review before any
syllabus answer/citation, secret protection, authentication, request/rate/spending
limits, HTTPS, genuine independent approvals and branch protections.

Missing V6 and original LR32/LR36 sources do not block this narrower supported
scope when affected questions safely abstain. They still block those content
claims. Keep `content_release=review_pending` until the applicable source-specific
release evidence is accepted. Do not advertise unavailable syllabus coverage.

## PR #60 integration closeout (2026-12-22)

Ammar accepted the current MVP scope as integration leader and will personally
handle Khaled's and Abdullah's independent review requirements. Do not start
another team evaluation cycle or request reviews on his behalf. This closeout
targets `integration/Ammar` only. Deployment, Railway, new features, and further
evaluation phases are outside this task; hosting authorization is not a blocker
for this integration PR.

- [X] Approved MVP scope and existing focused bilingual browser evidence recorded.
- [X] Security remediation uses the supported LangChain releases: LangGraph
  1.3.5, SDK 0.4.17, and LangSmith 0.16.12 replace orjson with meteorjson.
  See [the upstream security advisory](https://trust.langchain.com/updates).
  No advisory suppression, vulnerable downgrade, or risk exception is used.
- [X] Fresh regression: 953 Python tests passed, 1 platform skip, 355 subtests;
  98 frontend tests passed; lint, typecheck, build, compileall and pip check pass.
  Clean-install and project-environment pip-audit find zero known vulnerabilities;
  npm production audit finds zero vulnerabilities. CourseTree browser passes.
- [X] GitHub release-validation passed on verified runtime head `27e7be7`:
  [run 51136759217](https://github.com/loplop05/Register-Guard/actions/runs/51136759217),
  both regression and image build/import jobs. This documentation closeout also
  triggers the same mandatory checks; final-head results are tracked on PR #60.
- [ ] Actual required review approvals are recorded on GitHub. The latest
  inspected reviews from both owners are `CHANGES_REQUESTED` on `e4c986e`;
  Ammar's scope acceptance does not fabricate or dismiss those submissions.
- [ ] Refresh PR head/base, inspect the final diff and overlapping changes,
  mark ready and merge only after mandatory checks and approvals pass.
- [ ] Verify the resulting Integration commit and tree against the accepted head.

Core remains the only eligibility authority. Synthetic data, private credentials,
allowlisted public output, fail-closed source review, rate/spending limits, and
unchanged evaluated index/selector pins remain mandatory. Keep
`content_release=review_pending`; unsupported or unapproved source claims abstain.
HTTPS and access controls remain requirements for any future operation, which
this integration task does not authorize or perform.

> **Historical integration snapshots:** Read the dated AM-74–AM-81 entries below as records of their original runs. DeepSeek/Ollama readiness and setup notes are pre-AM-81 history, not current configuration or fallback instructions. The current provider is GPT-6 Luna through the OpenAI Responses API; use [the migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [the roadmap](../AMMAR_CODEX_ROADMAP.md) for current gates.

Use this checklist before reviewing or merging any teammate work. Team PRs
target `integration/Ammar`; only a reviewed release PR may target `main`.
Eligibility remains owned by the deterministic Core.

## Current snapshot

- AM-78 is a separately scoped **course presentation** explicitly requested by Ammar. A GitHub Pages build may be reviewed for `main` only if it exports Core-generated synthetic snapshots, rejects unsupported input, keeps the AI Advisor and citations closed, and passes the static browser/demo checks. It does not change `content_release=review_pending` or close independent K2/K3 and full accessibility gates for student-facing use.
- Checked 2026-12-16 (Asia/Amman): PRs #36-#39 are integrated; PR #40/#41 prepared the scoped Pages demo, PR #42 released it to `main`, and PR #43 fixed the Pages workflow dependency at `2d578e7`. Actions run `49683410256` passed. `origin/main` is `2d578e7`; `origin/integration/Ammar` is `5d2c72b`.
- AM-51/AM-52/AM-54/AM-55 and PRs #34-#38 are integrated on `integration/Ammar`. The closeout adds one narrow CourseTree mobile style plus test-only scripts and sanitized reports.
- The static course presentation is released to `main`; this does not promote the full Integration branch or the student-facing Advisor.
- Configured loopback readiness reported `deepseek=configured`, `knowledge=verified`, and `content_release=review_pending`; Catalog returned 61 courses.
- PR #37 recorded AM-76 in Khaled's results file while keeping the official 5 PASS / 0 FAIL / 19 BLOCKED result until adoption. AM-77 reran a configured, sanitized trace and local browser journey; see below.
- Python 654 and frontend 86 passed for the Pages release; lint, typecheck, build, bilingual local QA, and live URL/asset/snapshot checks passed. Keep the full student-facing release gate and citation path closed pending independent academic review, held-out evaluation, remaining accessibility acceptance, and final sign-off.

## AM-77 integrated technical closeout

The new [sanitized trace](../artifacts/acceptance/am77_joint_trace_20261216.json)
records all 23 J01-J18 HTTP request slots, 10 KnowledgeAPI invocations, 10
retrievals, 12 selector model calls, 12 reviewer model calls, and 4 recovery
model calls. J23 has five correlated routes: J01-J04 each returned three
technically and locator-verified internal candidates; J18 returned zero.
J02 made two selector and two reviewer calls including recovery. J12's new
first turn returned three verified candidates and its second turn clarified
with a new conversation; the earlier AM-76 transient failure remains recorded
separately. Every successful HTTP response exposed only the public allowlist;
the malformed J08 request returned 422 with only `detail`.

The same report records J19's three internally rejected candidates, J20's
missing/invalid-index and unavailable-generator fallbacks, and the configured
HTTP fallback with Knowledge disabled. J21/J22 focused fixture/API checks
passed 87/87. The [browser journey](../artifacts/acceptance/journey/results.json)
passed in English and Arabic: live synthetic Planner request returned Core
`needs_review`, Results displayed it and hid it after input changed, and the
CourseTree handoff supplied the exact Advisor course context. The Advisor
composer remained disabled with zero message POSTs, transcripts, or citation
cards. Headless Edge layout/navigation measured 144 route-language-width cases
at 320-1440px after a 320px CourseTree heading fix: zero document overflow and
zero interaction failures. This is a viewport/reflow proxy; native 200% browser
zoom and screen-reader interpretation still require separate review.

Exact-head PR #36's CourseTree browser probe passed in headless Chrome and
Edge. PR #37 changed only Khaled's Knowledge documentation/results and retained
the prior official count. The local Ollama CLI/server are both 0.40.3, while
Khaled's run reported 0.40.22; the `qwen3:4b` digest matched. No student-facing
RG08 answer or citation was enabled. **DO NOT MERGE YET** into `main` until
the independent K2/K3 results, team adoption of the joint matrix, remaining
manual accessibility review, and release-owner sign-off are recorded.

## AM-76 configured local acceptance

The local configured API and Vite app were started on loopback. Readiness returned
`configured`, `deepseek=configured`, `knowledge=verified`, and
`content_release=review_pending`; Catalog returned 61 courses. Local Ollama is 0.40.3 versus Khaled?s report of 0.40.22; `qwen3:4b` worked, but align versions on the shared rerun. All J01-J18
request bodies were exercised through the test-only Knowledge observer, including
the expected clarification/422 controls and safe public response fields. J01-J04
and J13/J14 showed three technically verified candidates per supported request;
J18 returned no candidates. J19 returned three internal candidates and zero
technical passes. J20 produced `no_index`, `invalid_index`, and
`generation_unavailable` with no evidence. J21/J22 fixture checks passed. J23
correlated the five specified live routes with the public allowlist.

J15-J17 clarified without Knowledge when no student record was provided. Direct
KnowledgeAPI returned `core_only`; an explicit synthetic Core adapter check
matched the direct eligibility HTTP endpoint for status and unmet conditions.
J24 passed through the real local browser in English and Arabic, including course
context, RTL, disabled composer/Send, no transcript or citation cards, and zero
Advisor message POSTs. One earlier J12 retrieval attempt failed transiently; the
repeated observed request passed.

Focused Python passed 207/207; RG08 API passed 18/18; frontend passed 84/84.
A separate CourseTree browser script fails to focus its checkbox after pointer
selection in headless Chrome and Edge, while direct checkbox focus after search
and Enter succeeds. The UI owner should reconcile that exact test with Khaled's
reported Edge interaction result.

All 24 IDs have local evidence at their documented layers, but the formal
Knowledge-owned results record and team sign-off are still pending. The last
recorded official 24-case disposition remains 5 PASS / 0 FAIL / 19 BLOCKED until
Khaled updates the sanitized matrix. Keep `content_release: review_pending`.

## AM-75 configured HTTP smoke

The loopback API is now configured (`deepseek=configured`, `knowledge=verified`,
release still `review_pending`). Health returned 200 and Catalog 61 courses.
Ammar sent 11 synthetic requests across J01-J04, J18, and J12-J14; all returned
HTTP 200 with only `conversation_id`, `kind`, and `text`, and the expected
conversation relationships held. This smoke did not have the test-only
Knowledge observer, so J23 route correlation and the full 24-case matrix remain
open. The previous full disposition stays 5 PASS / 0 FAIL / 19 BLOCKED until a
new coordinated run.

## AM-74 Knowledge readiness update

Khaled's verified PR #32 report ([comment](https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7750503890)) confirms the pinned index/selector, local Knowledge dependencies/model, Catalog 61/61, and 159 focused tests. Local J02 and J18 checks passed; J23's local safe projection check passed. The shared API still reports `deepseek=missing`; 11 targeted HTTP requests returned 503 `detail`. Historical AM-74 next step (superseded by AM-81): configure the authorized DeepSeek setting, rerun the HTTP cases, then record a fresh 24-case disposition. This is not current configuration; use the Luna migration plan and roadmap for current gates.

## AM-73 final closeout order

1. **Abdullah + Khaled:** attach the test-only Knowledge observer and rerun
   J01-J04, J12-J14, J18, and J23 over configured HTTP; verify counts, context,
   and the safe public response.
2. **Team:** rerun the full 24-case matrix and record a new disposition. The
   current 5 PASS / 0 FAIL / 19 BLOCKED result remains until then.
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

Current decision: **DO NOT MERGE YET** for the full Integration/student-facing
release. The narrowly scoped static course presentation is already deployed on
`main`; it does not include a live API, Advisor, or citation path. Integration
contains newer frontend, Core, Agent, and Khaled Knowledge work than the
released demo. Project-scope source-use authorization is confirmed by Ammar,
while independent academic review, held-out evaluation, exact source-version
reconciliation, frontend provenance display agreement, and final joint live
tests remain incomplete. The RG08 student-facing answer and citation path stays
disabled; no official registration claims are authorized.
