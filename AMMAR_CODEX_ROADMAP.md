# RegisterGuard — Ammar's Simple Codex Roadmap

**Owner:** Ammar
**Project:** `loplop05/Register-Guard`
**Working integration branch:** `integration/Ammar`
**Status baseline:** 2026-12-19 (PR #53's application snapshot is in Integration at `4130696`; PR #54 published this status record; `main` remains at `db11eaf`; release gates remain open)

## 1. Mission

Build a **safe academic course eligibility advisor** for Al-Zaytoonah University of Jordan's AI study plan. The Python Core is the **only source of eligibility decisions**. Matcher, Agent, RAG, and future UI must never override it. Results are advisory, not official registration decisions; no seat or timetable availability is checked. Use only synthetic student records in tests.

**Work one small task at a time. Explain the plan and ask Ammar to approve before editing. Do not commit, push, open/merge a PR, or alter another owner's files without explicit approval.**

## 2. Current baseline — verify, do not assume

| Area                  | Baseline status (2026-11-27)                                                         |
| --------------------- | ------------------------------------------------------------------------------------ |
| Academic catalog      | 61 courses with project-approved complete coverage; 37 prerequisite relations integrated |
| Course Matcher        | RG-07 merged into `integration/Ammar`                                              |
| Deterministic Core    | Eligibility, 90-hour/approval/final-semester conditions integrated                   |
| Additional Core rules | Placement exemptions and major-elective cap integrated (A17B)                        |
| Tests                 | Shared integration baseline: **512 passed**; AM-32 feature branch: **514 passed** |
| Agent                 | PR #7 and PR #12 RG08 adapter are merged; PR #13 frontend handoff is integrated locally into `integration/Ammar` |
| Evidence/RAG          | PRs #9, #10, and #11 integrated; exact evaluated index/selector verified; PR #12 live adapter returned safe `review_required` after local Ollama startup |
| UI                    | Desktop React foundation, S03/S10, and the local catalog/Core API are on `integration/Ammar`. Other owner screens and complete end-to-end review remain open. |
| Release               | Newer integration work is **not merged into `main`**                         |

Never call a component "done" based only on a commit, file, or this table. Check current code, PRs, and test output first.

## 3. Ownership — strict

- **Ammar:** `src/contracts.py`, `src/core/**`, root configuration, `AGENTS.md`, this roadmap, integration reviews; future web UI **only after ownership and technology are approved**.
- **Khaled:** `data/plan/**`, `data/knowledge/**`, `src/knowledge/**`.
- **Abdullah:** `src/agent/**`.
- **Shared tests:** `tests/**`, `data/demo/**` (coordinate before overlapping edits).
- **Docs:** `docs/**` requires coordination.

Do not rewrite teammate files. Request changes through the owner. Do not add dependencies or change shared contracts without coordinating consumers.

## 4. Run these checks at the start of EVERY session

```powershell
git status --short --branch
git remote -v
git fetch origin --prune
git branch -vv
git log --oneline --decorate --graph --all -15
git diff --name-status origin/main...HEAD
python -m pytest -q
```

Check relevant open PRs, their target branches, and changed files. If fetch or tests fail, report **UNVERIFIED** or **FAIL** with the real reason. Never pretend checks ran. Preserve a dirty working tree; do not reset, force-push, or switch branches destructively.

## 5. Next tasks — Ammar ONLY (in order)

### NOW: Safe independent work, while Khaled and Abdullah finish

- [X] **AM-01 — Refresh state.** Checked branch, working tree, remote refs/PRs, exact test result, and the integration-to-`main` diff. **Done:** status, test count, and blockers are recorded below.
- [X] **AM-02 — Audit the Core.** Inspect checker, catalog, alternatives, context rules, contracts, and academic-rule loader. Look for gaps; do not rewrite passing code for style. **Done when:** concrete risks are listed with file/function and recommended fix.
- [X] **AM-03 — Close safety gaps.** Add or correct only Ammar-owned Core code and coordinated shared tests, if AM-02 proves a defect. Test unknown/incomplete data, same-term prerequisites, missing external IDs, 89/90-hour boundary, approval yes/no/unknown, placement scores 49/50/79/80, exemption handling, 3-elective limit across completed + requested, and alternatives. **Done when:** the appropriate regression tests pass and no unsupported `eligible` is produced.
- [X] **AM-04 — Stabilize interfaces.** Document required `AuditRequest.academic_context` inputs, `CourseCheck` statuses/conditions, source refs, and fallback errors for teammate integration. Review compatibility; **do not edit `src/agent/**` or `src/knowledge/**`.** **Done when:** a small synthetic request and expected report shape are documented/tested.
- [X] **AM-05 — Prepare integration gate.** Build a short review checklist for pending Agent, Matcher, source data, and RAG PRs; record what tests must pass. **Done when:** review criteria are ready without prematurely merging.
- [X] **AM-11 — Optimize Codex workflow.** Create only the project-local alignment, Core-safety, and regression skills needed for recurring RegisterGuard work; add a concise team reference and a read-only Git snapshot helper. **Done:** all skill validators, helper checks, and the existing test gates pass; no application or teammate-owned source changed.
- [X] **AM-14 — Validate Core request ID lists.** Reject malformed completed-course input and malformed desired-course containers before eligibility or alternatives can be produced. **Verified:** 66 focused Core safety tests and 168 full tests passed; published on Ammar's feature branch.
- [X] **AM-15 — Refresh current-state documentation.** Correct the README, integration checklist, and team alignment reference using PR #8, 61/61 project-approved coverage, current refs, and exact test output. **Published:** 168 tests passed; no teammate-owned files changed.
- [X] **AM-13 — Prepare a document-based UI specification.** Define the student flow, screen content, states, contract mapping, RTL rules, and later visual gates using only the supplied UI Director references and current contracts. **Published:** `docs/UI_SCREEN_SPEC.md`; no UI code or Figma screen was reviewed.
- [X] **AM-17 — Prepare automated Python PR checks.** Add an Ammar-owned GitHub Actions workflow for Python 3.11 dependency, test, and syntax checks on team PRs and integration/main pushes. **Published:** YAML parsed and 168 local tests passed; GitHub Actions run NOT RUN until a matching PR, target-branch push, or manual dispatch.
- [X] **AM-18 — Publish the Ammar feature branch.** Commit the verified AM-14, AM-15, AM-13, and AM-17 changes on `feat/ammar-core-input-validation` and push that branch to `origin`. No merge or PR is included.
- [X] **AM-19 — Establish persistent project memory and initial Ammar audit.** Added `.codex/memory/**` and `.codex/skills/registerguard-engineering/SKILL.md`; audited Ammar-owned contracts/Core/configuration without changing application behavior. Verified 168 full tests and 100 focused Core/interface tests; recorded two High follow-up findings and a prioritized optimization backlog.
- [X] **AM-20 — Verify and provision Khaled's exact RG08 index.** Preserved the authorized package outside Git, matched the pinned index and selector hashes, confirmed the rebuild mismatch is caused only by LF/CRLF-dependent embedded provenance hashes, provisioned local models, passed 47 focused and 332 full tests, and recorded the internal-only handoff in `RG08_INDEX_VERIFICATION_REPORT.md`.
- [X] **AM-66 — Restore and verify the local Integration runtime.** Installed the declared requirements into the existing `.venv`, started the loopback API and Vite app, and verified Python, frontend, type, lint, build, and runtime health checks. Updated the frontend run instructions to use the project interpreter and corrected stale Planner/Results ownership and status text. Interactive CourseTree selection remains unverified after Edge detected concurrent user input; Abdullah owns follow-up.
- [X] **AM-67 — Review and merge Khaled PR #33 into `integration/Ammar`.** Reviewed the exact 10-file diff and verified that Core, Agent, contracts, frontend, and dependency manifests were untouched. The recovery stays private and technical review remains separate from publication approval. Merged GitHub PR #33 as `0f59cfa`; fast-forwarded local Integration to the same ref. Post-merge Python regression: 654 passed, 0 skipped; the live 24-case run is still 5 PASS / 0 FAIL / 19 BLOCKED, so the `main` release gate remains closed.
- [X] **AM-68 — Review Abdullah PR #34 and verify CourseTree in Edge.** Reviewed the refreshed PR and exact three-file diff, then tested node selection, switching, desired-course selection, and the matching details route in Edge in English and Arabic against the isolated PR preview. Frontend tests: 84 passed; typecheck, lint, build, and diff check passed. PR #34 remains open and two commits behind current Integration; it has no GitHub Actions runs, reviews, or review threads. No CourseTree source was changed and no merge was performed.
- [X] **AM-69 — Record department authorization for project-scope materials.** Ammar confirmed that the AI department and its head authorize use of course materials, course identifiers, and related information within the project scope. Recorded this as project-scope permission; independent evidence review, held-out evaluation, and release readiness remain separate. Refreshed GitHub: PR #34 is still at `f95e8d6`, now 3 commits behind Integration and `mergeable: false`; no teammate branch or source was modified.
- [X] **AM-70 - Review and merge Abdullah PR #34 into `integration/Ammar`.** Ammar explicitly authorized direct integration. Reviewed the refreshed three-file CourseTree diff and merged PR #34 at reviewed head `0391ef0` with merge commit `b0b2bae`; local and remote Integration now match. The exact-head frontend suite passed 84/84; lint, typecheck, build, and diff check passed. Manual Edge clicks for Completed/Desired passed in English and Arabic and state was restored. The automated browser runner stopped at its checkbox-focus assertion before mouse/pan/zoom checks; keyboard automation remains unverified. No backend, Core, Agent, contract, or dependency files changed.
- [X] **AM-71 - Review and merge Khaled PR #35 into `integration/Ammar`.** Ammar authorized direct Integration merge after review. PR #35 changed eight documentation/review-register files only and merged from head `0040200` as `ed306da`; local Integration matches `origin/integration/Ammar`. Re-ran the 55-test Knowledge/source/held-out subset and full Python suite (654 passed, 0 skipped); diff check and exact index/selector fingerprints passed. Verified all 61 course register entries carry project-use authorization while publication and source authorization remain unapproved. GitHub reports no CI run for the PR. Khaled's 85 focused tests and link checks are author-reported; the current shared runtime/24-case acceptance was not rerun. PR #34's later Edge report records 160/160 bilingual control clicks, pan/zoom and navigation, 23/23 focused tests, and zero Advisor POSTs; the keyboard focus automation limitation remains.
- [X] **AM-72 - Record Abdullah's initial nine-case live acceptance.** Verified the report in PR #32's comment: J05/J06/J11 PASS over HTTP, 0 FAIL, and J01/J12/J13/J14/J18/J23 BLOCKED because that test environment lacked `RG08_INDEX`, `qwen3:4b`, and `sentence-transformers`. FastAPI/LangGraph ran and an independent DeepSeek connection check passed, but required Knowledge calls and full-path J23 were not verified. The full 24-case result remains 5 PASS / 0 FAIL / 19 BLOCKED. No code changed; keep `content_release: review_pending`.
- [X] **AM-73 - Publish the final team closeout plan.** Refreshed current Integration/main/PR state, separated the nine-case subset from the 24-case acceptance, assigned owner actions and exit criteria, and corrected stale integration-gate and issue notes. Documentation only; `git diff --check` is the verification gate; no code or release settings changed.
- [X] **AM-74 - Record Khaled's Knowledge runtime readiness and the remaining DeepSeek blocker.** Verified his PR #32 comment: Integration `d380ef8`, index/selector pins match, Knowledge dependencies/model and Catalog are ready, 159 focused tests passed, local J02/J18 checks passed, and local J23 safe-projection check passed. Full HTTP is still blocked because shared readiness reports `deepseek=missing`; no new 24-case disposition is claimed. Documentation only; `git diff --check` passed.
- [X] **AM-75 - Start configured HTTP smoke on Integration.** Confirmed the existing loopback service readiness and catalog; sent 11 exact synthetic requests from J01-J04, J18, and J12-J14. All returned HTTP 200 with only `conversation_id`, `kind`, and `text`; conversation isolation/follow-up behavior matched expected. No Knowledge observer was attached, so J23 route-call correlation and the full 24-case disposition remained open. No code or runtime settings changed; `rtk git diff --check` passed.
- [X] **AM-76 - Run configured local layered acceptance.** Started FastAPI/Vite on loopback, verified configured DeepSeek and pinned Knowledge, exercised observed J01-J18 HTTP requests, J19/J20 runtime checks, J21/J22 fixtures, J23 correlation, and bilingual J24 browser gate. Python 207 + RG08 API 18 and frontend 84 passed. A separate CourseTree checkbox-focus script fails after pointer selection in headless Chrome/Edge; keep UI follow-up open. Local results are not yet written to Khaled's matrix, so the official 5 PASS / 0 FAIL / 19 BLOCKED total remains until owner recording/sign-off. No app/index/selector changes or publication.
- [X] **AM-77 - Integrate reviewed PRs and record a reproducible technical closeout.** Reviewed Abdullah PR #36 and Khaled PR #37 separately at their exact heads, merged both into `integration/Ammar`, then merged the AM-76/AM-77 closeout through PR #38 as `c3c78e7`. PR #36 resolves the automated CourseTree checkbox-focus failure. A sanitized configured HTTP observer records J01-J18 attempt counts and J23 correlation; direct J19/J20 controls and the bilingual Planner-to-Results-to-gated-Advisor browser journey were rerun. A 320px CourseTree header overflow was corrected. Independent K2/K3 judgments, final team adoption, screen-reader/native-zoom acceptance, and release approval remain open; `content_release` stays `review_pending`.
- [X] **AM-78 - Publish a scoped GitHub Pages course demo.** Ammar requested a `main` merge and GitHub deployment for a course presentation, then chose a static Pages demo. The build exports 61 one-course, no-facts synthetic results from deterministic Python Core; unsupported inputs are rejected and Advisor/RG08 evidence remains gated. PR #42 released the demo to `main`; PR #43 pinned the missing PyMuPDF 1.28.2 dependency and merged as `2d578e7`. GitHub Actions run `49683410256` passed, and the live page, assets, catalog, and 61 Core result snapshots returned 200 and matched the local export. This presentation does not certify K2/K3 or authorize student-facing Advisor content.
- [X] **AM-79 — Integrate Khaled PRs #45–#50 into `integration/Ammar`.** GitHub confirms all six PRs are merged to Integration; PR #47's merge commit is `62a703a`. The current integrated tree is verified with the AM-80 regression run below.
- [X] **AM-80 — Review and merge Khaled PR #53 into `integration/Ammar`.** Reviewed exact head `122b194` against base `ebfeaa7`; merged as `4130696`. The Advisor follow-up, comparison, career, and reviewed-Arabic fixes pass the full Python suite. `content_release` remains `review_pending`; this is an Integration merge, not release approval.
- [X] **AM-81 — Migrate the local Advisor and Knowledge runtime to GPT-6 Luna.** PR #60 merged into `integration/Ammar` on 2026-12-26 as `89ca509` from independently approved `5b1928a`, after exact-head CI and local regression/security checks. Integration tree matches the reviewed candidate. Historical failed evaluations remain unchanged; unsupported source claims abstain and `content_release=review_pending` remains. Main publication and deployment are separate. See the latest AM-10 entry and `docs/review/AM10_INTEGRATION_CLOSEOUT_20261226.md`.
- [X] **AM-82 - Prepare unified Luna evaluation plan.** Reviewed the 40 LA cases in PR #57 and 40 LR cases in PR #58 against the local synthetic harness/manifest and QA Agent proposal in PR #56. Prepared the unified matrix, overlap map, acceptance gates, manual review, execution order, and shared $5 budget envelope. The matrix was executed under AM-81 on 2026-12-20; its technical boundaries passed, while human grounding and K2/K3 evidence remain separate open release gates.
- [X] **AM-83 - Apply approved Advisor eligibility display policy and verify remediation.** Integrated the verified bfac630 Advisor remediation into the migration candidate while preserving newer changes. Validated plans display exact deterministic Core statuses and reasons; known Core reason strings and the advisory notice also have exact Arabic renderings, while unknown text stays English. Fresh aggregate QA: Python 949 passed/1 skipped, frontend 98 passed, QA 39 passed/1 skipped; lint, typecheck, build, and CourseTree browser regression passed. The 200% browser reflow and visible keyboard focus were checked. Screen-reader speech remains unverified. PR #60 is still unmerged; release gates remain open.

- [X] **AM-03B — Core review items 1–4.** DONE locally on `integration/Ammar` by Ammar's explicit request. Validate placement action order and direct-call catalog records; explain/cite successful conditions using the existing contract. New safety suite: 57 passed; full suite: 159 passed. Uncommitted and not pushed.

### LATER: Only when teammate dependencies are available

- [X] **AM-31 - Integrate Abdullah PR #13, then Khaled PR #17.** Reviewed each PR separately and merged them in order into `integration/Ammar`. The combined Python regression passes. Route registration, public shell, advisor gateway, and integrated accessibility remain open under AM-09.
- [X] **AM-32 - Prepare Abdullah's S04/S05/S09 shared frontend handoff.** Implemented on `feat/ammar-s04-s05-s09-shared-contract` from `2320161`: React Flow/Dagre dependencies, shared completed-course actions, fail-closed academic context state, result freshness, API field compatibility, optional English catalog DTO, and responsive keyboard-operable mobile navigation. PR #18 was merged into `integration/Ammar` at `2d53360` (2026-12-12). Abdullah's feature screens remain his work and can now sync from the integration branch. Mobile screenshots and 200% zoom review remain unverified because the browser access host was unavailable.

- [X] **AM-27 - Review Khaled PR #14 RG08 final delivery.** Exact PR head `009ac0e` targets `integration/Ammar`; changed files are limited to Khaled-owned Knowledge/docs plus focused tests. Independent human review was skipped as requested and remains a release/frontend gate. Exact-head focused tests: 55 passed; full suite: 507 passed; compile, selector hash, and diff checks passed. PR remains unmerged pending Ammar's explicit merge approval.
- [X] **AM-28 - Complete post-merge backend and release gate.** PR #14 is merged into `origin/integration/Ammar` at `8a80d1b`; release PR #15 promoted the backend to `origin/main` at `f3ca81e5`. Exact main-tree tests: 507 passed; compilation and diff-check passed. Frontend remains out of scope. RG08 evidence stays internal and non-student-facing.
- [X] **AM-29 - Verify backend on main.** `origin/main` contains the full integration tree, integration is an ancestor, and the exact main tree passes the full synthetic regression and compilation gates. Remaining evidence limitations are documented and do not expose student-facing RG08 answers.
- [X] **AM-30 - Organize Ammar's shared frontend files.** Moved app composition and temporary route placeholders into `frontend/src/app/`, removed two empty leftover folders locally, and updated the handoff paths. Preserved all eight teammate-owned feature folders and FE-AM-02 visual artifacts. Frontend checks and 512 Python tests passed; ignored build/cache directories remain after automatic approval review rejected their recursive deletion. Commit `a6e2f52` was pushed to the feature branch and fast-forwarded into `origin/integration/Ammar` by Ammar's request.

- [X] **AM-06 — Review Khaled's RG-08 work.** PRs #9 and #10 reviewed and merged into `integration/Ammar` on 2026-11-27. Structural provenance and course isolation tests pass for the internal API; exact evaluated index provisioning and independent semantic review remain later gates.
- [X] **AM-07 — Review Abdullah's update.** Confirm Matcher resolution, academic-context forwarding, clarification of missing facts, deterministic statuses, and fallback. Review PR and tests before merging to `integration/Ammar`.
- [X] **AM-08 — End-to-end backend test.** Tested `student input -> matching -> Agent -> Core -> explanation/report` with valid, blocked, and `needs_review` cases using synthetic data and controlled fake models. Advisor claims cannot change Core status; live DeepSeek and RG-08 remain outside this test.
- [X] **AM-21 — Review and integrate Abdullah's RG08 Agent adapter.** PR #12 was re-reviewed at `b55ce97` after the requested fixes and merged into `integration/Ammar` as `d2fa01e`.
- [X] **AM-22 — Close Ammar Core safety findings.** Added fail-closed validation for malformed direct `academic_context`, required verified completed prerequisite records, and added connected Core/adapter regressions. Focused suite: 108 passed; full suite: 485 passed.
- [X] **AM-23 — Restore Core input fail-closed guards.** Reject malformed and unknown request IDs before eligibility or alternatives, handle unhashable academic-context values without crashing, and reject out-of-range placement scores for unrelated courses. Focused suite: 122 passed; full suite: 499 passed.
- [X] **AM-24 — Review and integrate Abdullah's PR #13 frontend-safe output handoff.** PR #13 targets `integration/Ammar`, changes only `src/agent/FRONTEND_OUTPUT_HANDOFF.md`, and was cherry-picked locally at `1a874a1` after exact-head review. The handoff matches the current contracts and preserves Core authority, safe RG08 boundaries, seven-digit IDs, and RTL guidance. Full suite: 499 passed; compile and full integration diff checks passed. The source PR remains open/draft with no GitHub Actions run.
- [X] **AM-25 — Prepare Khaled's final RG08 synchronization handoff.** Added `docs/KHALED_FINAL_HANDOFF.md` and refreshed the integration gate with finite acceptance criteria for source authorization, independent evidence review, blind/held-out evaluation, reproducibility, final tests, Agent runtime smoke, and frontend readiness. No Khaled-owned data/knowledge files were changed.
- [X] **AM-26 — Complete live KnowledgeAPI and Agent-adapter smoke.** With the exact configured RG08 index and local Ollama `qwen3:4b`, live cases `0114150`, `0142492`, and `0142490` returned `evidence_review_pending`, `core_only`, and `profile_only` with empty public answers and `student_facing: false`. The Agent adapter projected them safely to `review_required`, `delegate_core`, and `limited_profile`. Full DeepSeek graph smoke is **NOT RUN** because no `DEEPSEEK_API_KEY` is configured.
- [ ] **AM-09 - Complete integrated UI acceptance.** S01-S10, including Ammar's S06/S07 takeover, are present in Integration. AM-77 passed the synthetic Planner-to-Results-to-gated-Advisor journey in English and Arabic; PR #36 resolved the automated CourseTree checkbox-focus failure. Manual keyboard/screen-reader interpretation, contrast, native 200% zoom, and final desktop/tablet accessibility sign-off remain open. AM-35 mobile viewport tests passed at 320px/375px, but its native zoom and final review remain open. S08 only renders a strict approved bundle; the runtime does not provide one while `content_release` is `review_pending`.
- [X] **AM-51 — Carry English-title provenance through Core and Catalog API; review the final Advisor/source contract.** On `integration/Ammar`, added the four-value optional classification to the shared Course contract, atomically loaded labels with their classifications from a complete sidecar, and paired both values in the Catalog API. Re-reviewed PR #25 at `1df6d2f`; confirmed its 61 title/classification rows match the review matrix. Adopted Abdullah's request/response shapes as gated targets. Focused API tests: 14 passed; full Python suite: 532 passed, 15 skipped; compileall and diff check passed. The skips are PR #25-dependent Agent tests because the unmerged Knowledge modules are absent on integration. UI display coordination and RG08 source/release approvals remain open; PR #25 is merged into Integration, but it did not grant public redistribution or release approval.
- [X] **AM-33 — Coordinate Abdullah's S04/S05/S09 route handoff.** The shared route/state contract in `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md` was confirmed by Abdullah's PR #19, merged to `integration/Ammar` at `299564a`. Route wiring and exact checks are recorded under AM-37.
- [X] **AM-34 — Defer mobile UI to the final project stage.** Removed the mobile-only AppShell drawer/menu and narrow-screen layouts from Ammar's working branch; desktop/tablet work remains current. Updated the design plan, team checklist, route handoff, and README. Mobile layouts, 320/375px captures, and 200% zoom/reflow are now final-stage work after the desktop/tablet FastAPI journey.
- [ ] **AM-35 — Complete the final mobile UI stage.** The integrated English/Arabic pages and shared routes passed 320px/375px headless Edge viewport checks and the live synthetic Planner-to-Results journey under AM-77; a 320px CourseTree heading overflow was fixed. Complete native 200% zoom/reflow and the remaining manual accessibility sign-off after AM-09 desktop/tablet review.
- [X] **AM-36 — Set the After-MVP design source.** Linked the supplied RegisterGuard Figma file as the visual reference for After-MVP screen planning in `docs/frontend/08_AFTER_MVP_DESIGN.md` and the frontend master plan. The fetched `origin/After-MVP-Suggested-Design` remains unchanged at `209a86f`; implementation is not claimed.
- [X] **AM-37 — Merge Abdullah PR #19 and wire curriculum routes.** Merged PR #19 to `integration/Ammar` at `299564a`; wired S04/S05/S09 in `App.tsx`, updated route metadata, and added app-level S04 → S05 → S09 shared-state navigation coverage on `feat/ammar-pr19-router-integration`. Lint, typecheck, all 36 frontend tests, build, 514 Python tests, compileall, and diff check passed. Live API health/catalog requests returned OK and 61 courses. The branch is local and uncommitted; browser-based visual QA was unavailable.
- [X] **AM-38 — Complete Khaled's route handoff and Ammar's FE-AM-02 design package.** On `feat/ammar-am38-design-close`, mounted S01/S02/S08 in Ammar's shared router and public shell; documented route/Figma choices and the FE-AM-02 approval. Khaled-owned feature files were unchanged. Frontend lint/typecheck/build and 38 tests passed; integrated browser/keyboard/zoom review remains open. This branch is local and uncommitted.
- [X] **AM-39 — Review and merge Abdullah PR #20.** Exact PR head `f913b9c` targeted `integration/Ammar` at `299564a`; its eight changed files were limited to Abdullah's curriculum feature code/tests and handoff docs, with no dependency or shared-contract changes. Merged by Ammar's request to `integration/Ammar` at `6d63c70`. Exact-head checks passed: lint, typecheck, build, 40 frontend tests, 514 Python tests, compileall, and diff check. GitHub had no registered Actions runs or status checks.
- [X] **AM-40 — Review Khaled's RG08 final handoff.** PR #14 is confirmed merged at `8a80d1b`; the current Khaled branch is an ancestor of `origin/integration/Ammar`. Ammar's review is complete, but K-1 through K-4 are **not accepted as complete**: source rights are owner-attested only, independent human evidence review was deferred, the fresh benchmark was not independently authored, and exact model provenance/full graph smoke remain open. Current integration verification: 55 focused RG08 tests, 514 full Python tests, compileall, and `git diff --check` passed. No Khaled-owned files changed.
- [X] **AM-41 — Connect current frontend routes.** On `feat/ammar-connected-routes` from `6d63c70`, connected Khaled's public S01/S02 and safe unavailable S08, plus Abdullah's S04/S05/S09, through Ammar's shared router and state. S06/S07 remain placeholders. Lint, typecheck, 41 frontend tests, build, 514 Python tests, compileall, and diff check passed; browser visual/keyboard/zoom review and the planner-to-results API journey remain open. Published to `origin/integration/Ammar` at `9a85dde` under AM-44; `main` was not changed.
- [X] **AM-10 — Release audit and final owner approval.** Audit and regression evidence are complete. Ammar explicitly approved merging all remaining reviewed history into Integration and main on 2026-12-26, including a temporary review-count/last-push exception for PRs #62 and #63 only; strict CI and all other protection stay enforced, and review settings must be restored immediately after each merge. The final main SHA, post-merge CI and closure outcome are recorded in GitHub tracker #61 and the v1.0 release record after verification. No deployment is authorized; academic `review_pending` remains.

- [X] **AM-42 - Run live DeepSeek/KnowledgeAPI graph smoke.** The exact RG08 index hash matched. The English synthetic course-content request passed through DeepSeek and KnowledgeAPI, then returned the fixed `blocked/review_required` response without evidence or eligibility. The Arabic fixture returned `needs_clarification` before KnowledgeAPI, safely with no eligibility, so bilingual live acceptance remains OPEN. The key value was not displayed; no Agent source was changed.
- [X] **AM-43 - Finalize Ammar's FE-AM-02 design handoff.** Recorded Ammar's completion approval, final route/status wording decisions, and Khaled's S01/S02/S08 requirements in the handoff. Design package is complete; integrated accessibility and remaining product integration gates stay open under AM-09. Documentation only; `git diff --check` passed.
- [X] **AM-44 - Publish connected routes to Ammar integration.** Ammar authorized publication of the reviewed 11-file change set. Commit `9a85dde` was pushed as a fast-forward to `origin/integration/Ammar`; local `integration/Ammar` is synced. Frontend lint, typecheck, 41 tests, build, 514 Python tests, compileall, and diff check passed. `main` is unchanged; AM-09 release/integration gates remain open.
- [X] **AM-45 - Connect the Advisor API and runtime.** On `feat/ammar-advisor-api`, added the safe FastAPI message/reset/readiness endpoints, bounded in-memory conversations, a React gateway, and a narrow explicit Arabic syllabus route after Abdullah's approval. Live HTTP Arabic returned a review reply and conversation ID; English live returned the fixed RG08 review reply. A live negative final-semester case exposed and then verified a grounding fix: Core now returns `ineligible`, and the HTTP boundary blocks positive conversational claims pending broader grounding review. The exact index and pipeline pins matched locally. Focused Python 112, full Python 519, frontend 42, lint, typecheck, build, and compileall passed. RG08 content approval and integrated UI review remain open. Published under AM-46.
- [X] **AM-46 - Publish Advisor integration to Ammar integration.** Ammar authorized the push. Refreshed origin and found no open PR targeting `integration/Ammar`; the feature branch was a fast-forward from `1a9c100`. Re-ran 519 Python and 42 frontend tests, lint, typecheck, build, compileall, and diff check. Committed the reviewed 17-file change set as `1f8e6d1` and pushed it to `origin/integration/Ammar`. `main` remains unchanged.
- [X] **AM-47 — Review PR #21 release gate.** Refreshed `origin`; PR #21 is open from `feat/UI-and-documentation-Mohamed` to `main`, exact head `159b723`, with 214 files (+9,949/−53). Its head is the same as `origin/integration/Ammar`; it proposes promoting that full integration tree to `main`. No GitHub review, Actions run, or status check is registered, and the PR description's ownership/verification boxes are unchecked. Exact-head verification: Python 519 passed; frontend 42 passed; frontend lint, typecheck, build, Python compileall, `npm audit` (0 vulnerabilities), and `git diff --check` passed. Build has a non-blocking 680.99 kB chunk warning. **DO NOT MERGE YET:** AM-09 planner-to-results and accessibility gates remain open; S06/S07 are placeholders; Khaled's K-1–K-4 evidence acceptance is incomplete. Current screen implementation is 8/10 (80%): Ammar 2/2, Khaled 3/3, Abdullah 3/3, Mohammad 0/2. These percentages count implemented route screens only, not overall project or release readiness. No merge was made.
- [X] **AM-48 — Confirm PR #21 is already on Ammar integration.** After Ammar clarified the target, refreshed `origin` and compared refs: PR #21 head, `origin/integration/Ammar`, and local `integration/Ammar` all equal `159b723b5e022bef4e381d4c9a8005ed2147743b`; ahead/behind count is `0/0` and the branch diff is empty. No merge operation was needed. PR #21 remains open against `main`.
- [X] **AM-49 — Redesign shared top navigation.** On `feat/ammar-top-navigation` from refreshed `origin/integration/Ammar` at `88a5f6c`, replaced the workspace rail/topbar with a sticky responsive EN/AR header, retained routes/provider/catalog, and localized honest S06/S07 placeholders. Browser QA: 82 measured cases, zero overflow or interaction failures; frontend 49 tests and Python 519 tests pass. Native 200% zoom and full planner-to-results remain open. PR #22 was merged into `integration/Ammar` at `62885b8` under AM-50; `main` was not changed.
- [X] **AM-50 — Merge top navigation PR #22 into Ammar integration.** Ammar explicitly requested the integration merge. Refreshed and reviewed PR #22 at head `3f33399` against `origin/integration/Ammar` at `88a5f6c`; its scope contained frontend navigation, tests, documentation, and QA artifacts, with no backend, contract, dependency, academic data, or teammate feature source changes. Exact-head lint, typecheck, 49 frontend tests, build, 519 Python tests, compileall, and diff check passed. PR #22 merged at `62885b8`; local and remote integration match. Post-merge navigation tests (7) and Python tests (519) passed. Full design-pack acceptance, AM-09, and AM-10 remain open.

If an item is already supported by fresh evidence, mark it DONE and cite the evidence; don't repeat completed work. If blocked, skip to the next *independent* safe task and state why.

## 6. Team dependencies to track — DO NOT take over

| Owner                     | Waiting for                                                                        | Ammar's action                                       |
| ------------------------- | ---------------------------------------------------------------------------------- | ---------------------------------------------------- |
| **Khaled**          | PR #14 is merged; Ammar reviewed the K-1 through K-4 return. Acceptance remains blocked by source-group permissions, an independent human evidence review, an independently authored held-out benchmark, complete model provenance, and a full graph smoke | Khaled/authorized reviewer: supply rights evidence and human review/benchmark artifacts; keep evidence internal until approval. Do not change Core/Agent/UI during this follow-up |
| **Abdullah**        | PR #12 and PR #13 are merged. After Abdullah approved the AM-45 Agent edit, the explicit Arabic syllabus fixture reaches Matcher and KnowledgeAPI. Live Arabic retrieval may reject relevance and returns a safe review reply. | Review the AM-45 Agent diff and broader Arabic phrasings; preserve Core-only eligibility authority. |
| **Mohammad**           | S06 Planner and S07 Results designs/components and route/state review               | Coordinate his screens before closing AM-09; preserve Core-only result authority |

After any teammate PR, compare **branch + target + changed files + contracts + dependencies + tests + source safety**. Never infer "merged" from "pushed".

## 7. Non-negotiable compatibility and safety rules

1. **One authority:** Only deterministic Core decides `eligible`, `ineligible`, `already_completed`, or `needs_review`.
2. **Fail closed:** Unknown course, incomplete prerequisite coverage, missing required student facts, ambiguous name, or unreviewed rule must **not** become `eligible`.
3. **Strict IDs:** Course IDs are seven-character strings, including leading zeros. Reject malformed inputs; do not invent IDs.
4. **State separation:** `completed`, `currently_enrolled`, and `exempted` are different. Exemptions can satisfy verified prerequisites but must not automatically count toward 90 **passed** hours.
5. **No accidental elective overflow:** Consider completed courses and all newly requested major electives together; never recommend an invalid fourth option.
6. **Traceability:** Every decision preserves reason, missing conditions/prerequisites, and valid source refs. No made-up policy citations.
7. **Schemas first:** Validate input types, CSV/JSON contents, references, duplicate IDs, cycles, and contract compatibility before decisions.
8. **Tests are the gate:** Include boundary, negative, unknown, and integration cases. Record actual PASS/FAIL/NOT RUN and counts. Aim for very low error risk; do not claim a mathematically zero error rate.
9. **No official claims:** No official registration/approval, live course availability, real student data, or university portal access.
10. **Safe merges:** Team PRs target `integration/Ammar`. Only a fully reviewed release PR may target `main`; no automatic merges.

## 8. Codex workflow and report format

For each task:

1. **READ:** `AGENTS.md`, this roadmap, relevant code/tests, current branch and PRs.
2. **PLAN:** Identify ONE task, its owned files, expected input/output, risks, tests, and dependencies. Ask Ammar for approval.
3. **CHANGE:** After approval, make the smallest safe edit in authorized files only.
4. **VERIFY:** Run focused tests, `python -m pytest -q`, `python -m compileall -q src tests`, and `git diff --check` when relevant. Record exact output; a 0-tests run is **not** a passing suite.
5. **REPORT:** Show result and next step. Update checkboxes/status **only with evidence**. Show the roadmap diff. Do not commit/push/merge unless separately approved.

Always end with:

```text
TASK: AM-xx — ...
STATUS: DONE / IN PROGRESS / BLOCKED
BRANCH: ...
CHANGED: ... (or none)
TESTS: command -> PASS / FAIL / NOT RUN (real count/result)
RISKS / BLOCKERS: ...
TEAM IMPACT: Khaled ... | Abdullah ... | Ammar ...
MERGE: NOT READY / REVIEW READY / MERGE READY (never auto-merge)
NEXT: AM-xx — ...
```

## 9. Paste this into Codex at the start of a VS Code session

> Read `AGENTS.md` and `AMMAR_CODEX_ROADMAP_SIMPLE.md`. Refresh Git and PR status, inspect the current code, and run the existing test suite. Compare the actual state with the roadmap; never assume historical checkboxes are current. Focus on **Ammar's next uncompleted and unblocked task only**. Do not edit Khaled's or Abdullah's files, do not begin UI work, and do not commit, push, or merge. First show the task, file scope, risks, and test plan, then ask me to approve. After approved changes, run tests and update this roadmap only using evidence.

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

| Branch                             | Last checked ref                                           | Use                                                                                                          |
| ---------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `main`                           | `origin/main` at `e715275`                             | Stable base. Do not edit directly.                                                                           |
| `integration/Ammar`              | Current integration HEAD includes A17B through `f3b3245` | Shared integration branch. PRs #5 and #6 plus Ammar's complete deterministic Core rules are integrated here. |
| `feat/khaled-data-rag`           | `origin/feat/khaled-data-rag` at `bc497e3`             | Khaled's data branch and the source branch for PR #5.                                                        |
| `feat/khaled-course-matcher-rag` | `origin/feat/khaled-course-matcher-rag` at `bf3c1a1`   | PR #6 source branch; merged into `integration/Ammar` at `333379e`.                                       |
| `feat/abdullah-agent-pr`         | `origin/feat/abdullah-agent-pr` at `2cf3267`           | Agent PR already merged into the integration branch.                                                         |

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

| Person                                          | Owned files                                                                                                                                                                                            |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Ammar**                                 | future web entrypoint, `src/contracts.py`, `src/core/**`, root `README.md`, `requirements.txt`, `.gitignore`, `CONTRIBUTING.md`, `.github/**`, `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md` |
| **Ammar - future UI (confirmed for AM-32)** | shared shell/state/API/router and selected web-interface files; Mohammad agreed to the ownership handoff for this work                                                                                  |
| **Khaled**                                | `data/plan/**`, `data/knowledge/**`, `src/knowledge/**`                                                                                                                                          |
| **Abdullah**                              | `src/agent/**`                                                                                                                                                                                       |
| **Shared testing**                        | `data/demo/**`, `tests/**`; Khaled, Ammar, or Abdullah may create and review tests                                                                                                                 |
| **Documentation**                         | `docs/**` and user documentation; coordinate with Ammar before changing product behavior                                                                                                             |

**Before coding, confirm:** (1) Mohammad agrees to Ammar owning UI — **confirmed for AM-32 by Ammar**; (2) Abdullah requests root `requirements.txt` changes through Ammar; (3) shared-contract changes are coordinated with their consumers. AM-32 used Ammar-owned frontend dependencies and coordinated shared contracts; future changes still need the same checks.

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

- [X] **A01** Check local branch, dirty files, recent remote branches, and open PRs; report risks without changing code.
- [X] **A02** Confirm ownership of `src/ui/**` with Mohammad and dependency/contract process with Abdullah and Khaled.
- [X] **A03** Create or update `feat/ammar-core` from the latest `main` (only with Ammar's approval). Avoid coding on the stale `integration/Ammar` branch.
- [X] **A04** Put `AGENTS.md` and this roadmap in the repo root on an Ammar-owned branch; check that Codex reads them.
- [X] **A05** Review root `.gitignore`, `README.md`, `CONTRIBUTING.md`, PR template, and current dependencies. Change only what is needed.

**Merge gate M1:** Clear ownership, reviewed instructions, no change that breaks current code, relevant tests run, PR reviewed. **Then merge the foundation PR to `main`**; tell all contributors to sync with `origin/main`.

### Stage 2 - Contracts and source rules (RG-00 / RG-04 preparation)

- [X] **A06** Read every TypedDict field in `src/contracts.py`; explain its purpose with a small example request/report.
- [X] **A07** Agree as a team on unknown credits, blank prerequisites, unknown external IDs, verification status, and catalog source metadata.
- [X] **A08** Apply the smallest agreed contract/schema updates; avoid breaking existing names or function signatures where possible.
- [X] **A09** Check that Abdullah's state and UI can use the contract; coordinate changes before other branches depend on it.

**Merge gate M2:** Agreement recorded, compatibility reviewed, sample `AuditReport` works, tests pass. **Merge contract PR early**, then ask teammates to sync before finishing their modules.

### Stage 3 - Catalog reader (RG-04)

- [X] **A10** Review `src/core/catalog.py`: input files, row checks, error messages, and expected output.
- [X] **A11** Validate 7-character IDs, duplicates, source references, review status, and cycles.
- [X] **A12** Keep valid external prerequisite IDs unresolved; reject invalid structures. Handle unverified/no-prerequisite claims safely.
- [X] **A13** Test with small synthetic CSV examples: valid, duplicate, invalid ID, missing external ID, and unreviewed record. Do not change Khaled's catalog files.

### Stage 4 - Core eligibility and alternatives (RG-05 / RG-06)

- [X] **A14** Fix `checker.py` so unknown, blank, and incomplete rules return `needs_review` rather than `eligible`.
- [X] **A15** Test `eligible`, `ineligible`, `already_completed`, `needs_review`, and same-term prerequisite requests.
- [X] **A16** Confirm `alternatives.py` only returns verified eligible, not completed/requested, with up to 3 options; no unsupported seat claim.
- [X] **A17** Extend the shared request/check contracts, implement the 90-hour, department-approval, and final-semester Core rules, and run regression tests for `0142230`, `0142231`, and `0142490`. Keep incomplete coverage as `needs_review`.
- [X] **A17B** Implement and test placement-exam exemptions and major-elective limits without treating exempted degree credits as completed/passed hours.

**Merge gate M3:** Core unit tests and review pass; no unverified course marked eligible; no files from another teammate modified. **Merge core PR**, then ask teammates to sync so Abdullah can integrate stable functions.

### Stage 5 - Future web interface; technology deferred (new Ammar ownership; RG-09)

- [X] **A18** Confirm UI ownership and design input/output boundaries; do not edit `src/ui` before agreement.
- [ ] **A19** Create a simple input for completed courses, requested courses, and optional question after the web technology is selected.
- [ ] **A20** Create a readable `render_report(AuditReport)` view with status, missing IDs, citations, warnings, and alternatives.
- [ ] **A21** Show Arabic course names and handle RTL layout; include explicit disclaimer about source coverage and seat availability.
- [ ] **A22** Render a synthetic/sample `AuditReport` without waiting for an LLM or all team modules.

**Merge gate M4:** UI works with the agreed contract and a sample report, has no decision logic, and has been reviewed. **Merge UI PR**; teammates sync.

**Direction update:** Streamlit code has been removed. Do not build a replacement web interface until Ammar selects the technology.

### Stage 6 - Team module review and integration (RG-12)

- [X] **A23** Review Khaled's source-data PR for source URLs, coverage, review status, valid course IDs, and prerequisite rules. Do not mark screenshots verified on your own.
- [X] **A24** Review Khaled's name matcher PR for matching behavior, valid `source_ref`, and no eligibility decisions; PR #6 merged into `integration/Ammar` at `333379e`.
- [X] **A25** Review Abdullah's workflow PR: `run_advisor` contract, fallback, deterministic calls, and no LLM changes to statuses.
- [ ] **A26** Review the team's test changes: synthetic data only, important edge cases, meaningful assertions, and exact test results.
- [ ] **A27** Integrate approved modules into the selected future web interface using the existing interfaces, with clear fallback errors and basic comments.
- [X] **A28** Run three Core/Agent scenarios, including an unreviewed rule, without a web frontend or LLM.

**Merge gate M5:** For **each teammate PR**, recheck `origin/main`, files changed, conflicts, contract compatibility, requirements, tests, and review. Merge PRs in dependency order. Once all required modules are integrated and tested, **merge Ammar's integration PR** and tell the team to sync.

### Stage 7 - Release review (RG-16)

- [X] **A29** Run `python -m pytest -q` and capture the real outcome (45 passed on 2026-11-03).
- [ ] **A30** Start and manually check the selected future web interface with synthetic input.
- [ ] **A31** Audit warnings, Arabic output, and source refs; ensure no claim of official eligibility or seat availability.
- [ ] **A32** Remove unused complexity/dependencies; keep clean code and basic English README instructions.
- [ ] **A33** Review final changes and PRs with teammates; merge only after evidence passes.

**Merge gate M6:** All required reviews and checks pass. Merge reviewed release fixes to `main`, then ask all teammates to sync and make no direct writes to `main`.

## 7. Task state and next task

- [X] **AM-52 - Merge Abdullah's API contract handoff and wire safe Advisor context.** PR #29 merged to `integration/Ammar` at `4e5c810`. The API validates optional selected-course context, forwards it only ephemerally, and clarifies invalid or unknown references. The approved-source response schema is strict but remains unpopulated until source and release gates pass. Full Python: 534 passed, 15 PR #25-dependent skips; compileall and diff checks passed.
- [X] **AM-53 - Merge Khaled's PR #25 into Ammar integration.** Integrated exact head `1df6d2f` into the existing branch and resolved overlap in the shared Course contract, catalog loader, and API tests while preserving name classification and context/citation coverage. Full Python: 607 passed, 0 skipped; frontend: 69 passed; lint, typecheck, build, compileall, and Git whitespace checks passed. PR #25 source and release gates remain closed; integration is not a student-facing release.
- [X] **AM-54 - Merge Khaled's PR #30 into Ammar integration.** Reviewed and merged exact head `7e93cb0` to `integration/Ammar` as `e6674c3`; no conflicts or new branch. Python: 613 passed, 0 skipped; compileall and Git whitespace checks passed. PR #30 has no GitHub Actions runs or status checks. Its source and release gates remain closed; integration is not a student-facing release.
- [X] **AM-55 - Add the release-gated Advisor Gateway and course-context receiver.** On the existing `integration/Ammar`, the Advisor route now reads `/api/v1/advisor/readiness` and only mounts a Gateway for `configured` plus `content_release: approved`; the current runtime reports `review_pending`, so messaging stays disabled. The route accepts one exact seven-digit `course_context` from navigation state and the Gateway forwards only that field. S04's caller and S08 citation rendering remain teammate actions.
- [X] **AM-56 - Connect approved citation display to S08.** On `integration/Ammar`, the Gateway now forwards the optional `approved_sources` field, and S08 renders only a strictly validated bundle with all approval flags. When S04 supplied course context, the citation bundle must match that seven-digit course ID. The API runtime currently returns no bundle and remains `review_pending`, so student-facing answers and sources stay disabled.
- [X] **AM-57 - Re-review Abdullah's PR #31 after synchronization.** Reviewed the exact three-file CourseTree diff at `bd782bdca6cda565e459f60d961d87a34b6f8897`; focused CourseTree tests (23), typecheck, and diff check passed. At that review checkpoint PR #31 was Draft and mergeable; it was later merged at `a1f24b5` under AM-62. Mohammad was unavailable, so Ammar reviewed the CourseTree change. Joint acceptance remains open.
- [ ] **AM-58 - Project approved citations through the Advisor API.** Blocked until the source owner supplies the authoritative chunk-to-source mapping and display records and the designated owners record source-use, independent academic, and release approvals. Do not accept a bundle from model/Agent state or enable student-facing output before those records exist.
- [X] **AM-59 - Run the authorized local AM-51 acceptance API checks.** Verified the ZIP integrity, the tested combined tree `60263fc27fd1d5c11af6e491660097048aa42c88` against PR #31 head `bd782bdca6cda565e459f60d961d87a34b6f8897`, the existing index/selector pins, and readiness. With Ammar's permission, used the already-present index on loopback without transferring it. Focused Python: 197 passed. The primary API run sent 23 requests across J01-J18 and observed 7 Knowledge calls, 15 technically verified candidates, and 2 `no_supported_evidence` results. Responses did not expose evidence or citations; the release gate stayed `review_pending`. Combined disposition: 14 PASS, 10 FAIL, 0 BLOCKED, 0 NOT RUN. J24 PASS is Khaled's recorded browser result and was not rerun here.
- [ ] **AM-60 - Complete shared live acceptance.** Khaled reports the authorized Knowledge runtime ready. The existing loopback API now reports `deepseek=configured`, `knowledge=verified`, and `content_release=review_pending`. Ammar ran 11 HTTP smoke requests across J01-J04, J18, and J12-J14; all returned 200 with the exact public keys, and conversation behavior matched the cases. Per-case Knowledge call counts and J23 graph correlation were not observed, so this is not scenario acceptance. Run the test-only observer, repeat the required traces, then rerun all 24 scenarios. The last full disposition remains 5 PASS / 0 FAIL / 19 BLOCKED until rerun.
- [X] **AM-61 - Close Mohammad's obsolete PR and recheck Abdullah's PR.** Closed PR #21 (`Mohamad-Emad`, base `main`, 214 files) without merging or changing its branch. At that checkpoint PR #31 was Draft, three CourseTree files, and 2 ahead / 4 behind; Ammar later merged it under AM-62. The 14 PASS / 10 FAIL result was the earlier AM-59 baseline, superseded by the current 24-case and nine-case results above.
- [X] **AM-62 - Merge Abdullah's S04 Advisor handoff into `integration/Ammar`.** At Ammar's explicit request, marked PR #31 ready from Draft and merged it with a merge commit. PR #31 closed as merged at `a1f24b5f61719506effe6df91900c8a5cc13fd74`; the Integration ref matches that merge commit. The merge is limited to the three CourseTree files. Acceptance failures remain open; this is not release approval.
- [X] **AM-63 - Implement the animated S01 landing page and interactive S02 guide.** Added bilingual responsive Landing/Tutorial routes, reduced-motion-safe transitions, six local-only guide steps, and screenshot/browser QA artifacts. Frontend: 83 passed; lint, typecheck, build, Python 613 passed, and `git diff --check` passed. Integrated locally after syncing the feature branch with `integration/Ammar` at `33946ab`; no product source overlap with the seven intervening integration commits.
- [X] **AM-64 - Merge Abdullah's AM60 Agent remediation into `integration/Ammar`.** Merged PR #32 as `c18d373`. Focused Agent/API: 138 passed; full Python: 623 passed; `git diff --check`: passed. PR scope is request understanding and Agent/API tests only. Live 24-case acceptance remains pending.
- [X] **AM-65 - Start Integration locally and verify the app smoke path.** Started the API and Vite on loopback without installing dependencies or changing product files. Health, catalog (61 courses), readiness, same-origin proxy, and app route responses passed. Synthetic eligibility returned `needs_review`; an English syllabus request and the exact UTF-8 J02 request returned safe `review` responses with no `approved_sources`. Focused/full Python and frontend regression results are recorded in the current-state table. Student release remains gated.

Update this table after every approved task. Do not claim a task is done based on intention alone.

| Field | Current value |
| --- | --- |
| Current task | AM-81 - complete migration closeout and obtain outstanding evidence/reviews before any merge decision. |
| State | Recovery, protected Strict reruns, localized results, and aggregate QA are complete. PR #60 is open/Draft at d0411ea; fresh reviews are requested from Abdullah and Khaled. No merge action was taken. |
| Active working branch | feat/openai-migration at d0411ea, matching origin/feat/openai-migration; integration/Ammar at 34501cf; main at db11eaf. |
| Latest verification | QA 39 passed/1 skipped; Core 118 passed; Agent/API 100 passed; Python 949 passed/1 skipped; frontend 98 passed; lint, typecheck, build, CourseTree browser regression, compileall, .venv pip check, and git diff --check passed. Exact Strict index/selector hashes match their frozen pins. Fourteen public references match V4 hashes; 34 new provider calls used a conservative $0.00634925. |
| Last PR checked | PR #60 is open/Draft at d0411ea against integration/Ammar at 34501cf; fresh reviews are requested and no new review has arrived yet. |
| Next merge gate | DO NOT MERGE YET. Resolve LR01 repeatability and LR33–LR36 positive coverage, receive the missing V6 projection and eight owner-controlled originals, complete provider-free V6 evaluation, obtain independent K2/K3 and academic/language judgments, and verify real screen-reader speech. Keep historical results and content_release=review_pending unchanged. |
| Current blockers | Missing V6 projection and eight original references; LR01 inconsistency and no supported evidence for LR33–LR36; blank independent K2/K3 decisions; human academic/language review; and unverified screen-reader speech. See docs/review/AM82_K2_K3_EVIDENCE_STATUS.md for artifact hashes and the custodian request. |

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

This section records completed or blocked work with its evidence. Each entry should include date, task ID, branch, commit/PR link if available, files, tests, and merge status. Example template:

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

### 2026-11-03 - Parallel alignment scan

- **Branch:** `integration/Ammar` at `f01b283`; remote refs refreshed successfully.
- **Status:** DONE for read-only alignment; no application code, teammate branch, commit, push, or merge was changed.
- **Change:** Updated the external `TEAM_PARALLEL_ALIGNMENT.md` reference with current Khaled and Abdullah branch SHAs, Markdown handoffs, verified code compatibility, teammate dependencies, and Ammar-only priorities.
- **Tests:** `python -m pytest -q` - PASS (59 tests); matcher unittest - PASS (30 tests); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Finding:** `AuditRequest.academic_context` exists in the Contract/Core, but the Agent adapter currently does not forward it to `check_eligibility()` or `find_alternatives()`. This belongs to Abdullah's `src/agent/**` ownership and requires coordination, not an Ammar-side takeover.
- **Merge:** **DO NOT MERGE YET**; no release PR is open and Agent context/matcher wiring, workflow tests, and RG-08 remain incomplete.
- **Next:** AM-02 - Audit the Core, then coordinate the Agent context-forwarding contract.

### 2026-11-03 - AM-02 - Core safety audit

- **Branch:** `integration/Ammar` at `f01b283`; no application code changed.
- **Status:** DONE - audit findings recorded; fixes deferred to AM-03 pending approval.
- **Findings:** `src/core/catalog.py:_read_rows` does not reject duplicate CSV headers and can load a later `verified` value over an earlier `needs_review`; `src/core/checker.py:check_eligibility` reports an unknown completed/requested seven-digit ID as `already_completed`; `src/core/academic_rules.py:load_academic_rules` ignores unknown course-specific rule conditions instead of rejecting them.
- **Tests:** `python -m unittest tests.test_special_rules -q` - PASS (29); `python -m pytest -q` - PASS (59); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS. Direct probes reproduced all three findings.
- **Team impact:** These are Ammar-owned Core/loader fixes. Abdullah still must forward `academic_context` in `src/agent/**`; no teammate files were changed.
- **Merge:** **DO NOT MERGE YET**; AM-03 regression fixes and Agent integration remain incomplete.
- **Next:** AM-03 - add focused regression tests and close only the confirmed safety gaps.

### 2026-11-03 - AM-03 - Close Core safety gaps

- **Branch:** `integration/Ammar` at `f01b283`; no teammate files changed.
- **Status:** DONE locally; uncommitted and not pushed.
- **Change:** Rejected duplicate catalog headers, returned `needs_review` for unknown completed/requested course IDs, rejected unsupported course-specific academic-rule conditions, and added three synthetic regression tests.
- **Files:** `src/core/catalog.py`, `src/core/checker.py`, `src/core/academic_rules.py`, `tests/test_special_rules.py`, `AMMAR_CODEX_ROADMAP.md`.
- **Tests:** `python -m unittest tests.test_special_rules -v` - PASS (32 tests); `python -m pytest -q` - PASS (62 tests); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Team impact:** Core remains the only eligibility authority. Abdullah still needs to forward `academic_context` in `src/agent/**`; no Agent or Knowledge code was changed.
- **Merge:** **DO NOT MERGE YET**; Agent context/matcher wiring, workflow tests, RG-08, and release review remain incomplete.
- **Next:** AM-04 - stabilize and document the shared interfaces with a synthetic request/report test.

### 2026-11-03 - AM-04 - Stabilize shared interfaces

- **Branch:** `integration/Ammar` at `f01b283`; no Agent or Knowledge files changed.
- **Status:** DONE locally; uncommitted and not pushed.
- **Change:** Documented `AuditRequest.academic_context`, `CourseCheck` statuses/conditions/source refs, `AuditReport` keys, fail-closed fallback behavior, and the Agent forwarding requirement in `src/core/README.md`. Added a synthetic request/report and fallback contract test.
- **Files:** `src/core/README.md`, `tests/test_interface_contract.py`.
- **Tests:** `python -m unittest tests.test_interface_contract -v` - PASS (2 tests); `python -m unittest tests.test_special_rules -q` - PASS (32 tests); `python -m pytest -q` - PASS (64 tests); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Team impact:** Abdullah must forward `academic_context` to both Core calls and later integrate the reviewed Matcher; Khaled's modules were unchanged.
- **Merge:** **DO NOT MERGE YET**; Agent integration, workflow tests, RG-08, and release review remain incomplete.
- **Next:** AM-05 - prepare the integration gate checklist.

### 2026-11-04 - AM-05 - Prepare integration gate

- **Branch:** `integration/Ammar` at `24f2183`; remote refs and GitHub PR status refreshed.
- **Status:** DONE locally; documentation only, uncommitted and not pushed.
- **Change:** Added `docs/INTEGRATION_GATE_CHECKLIST.md` covering ownership, contracts, Agent, Matcher, source data, RAG, required tests, and the distinction between REVIEW READY and MERGE READY.
- **Current gate:** GitHub PRs #1-#6 are closed and merged; no open PR or RG-08 branch is available. Agent context forwarding, workflow integration tests, RG-08 delivery, and release review remain incomplete.
- **Tests:** interface unittest - PASS (2); Core unittest - PASS (32); Matcher unittest - PASS (30); `python -m pytest -q` - PASS (64); compileall - PASS; diff check - PASS.
- **Team impact:** No teammate files or application code were changed. The checklist gives Abdullah and Khaled the acceptance criteria for their next work.
- **Merge:** **DO NOT MERGE YET**; current blockers remain open.
- **Next:** AM-06 - review Khaled's remaining RG-08 work when a real branch/PR exists.

### 2026-11-04 - AM-07 - Review Abdullah PR #7

- **Branch:** `integration/Ammar` at `3b0e372`; remote refresh succeeded.
- **Status:** DONE for the merged-PR review; no `src/agent/**` files changed.
- **Review:** PR #7 resolves course references through the reviewed Matcher, forwards `academic_context` to both Core checks, keeps clarification and unknown references fail-closed, validates Advisor claims against Core results, and uses deterministic fallback rendering. The compatibility facade remains available through `src/agent/workflow.py`.
- **Findings:** `tests/test_workflow.py` is empty; PR #7 did not add permanent Agent integration tests. The current catalog has 61 courses but zero explicit `prerequisite_coverage_complete=true` values, so the Core safely returns `needs_review` for otherwise plausible eligibility cases until Khaled confirms coverage.
- **Tests:** Before review `python -m pytest -q` - PASS (64); after AM-08 boundary tests `python -m pytest -q` - PASS (68); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Merge:** PR #7 is already merged into `integration/Ammar`; **DO NOT MERGE TO `main` YET** because full graph tests, RG-08, and prerequisite-coverage confirmation remain incomplete.
- **Next:** AM-08 - complete the full LangGraph smoke test with controlled fake LLMs.

### 2026-11-04 - AM-08 - Agent/Core boundary integration tests

- **Branch:** `integration/Ammar` at `3b0e372`; local test file is uncommitted and not pushed.
- **Status:** DONE locally; no live provider call was made.
- **Change:** Added five synthetic tests covering reviewed alias/name matching to Core, a full LangGraph invocation with fake request-understanding and Advisor tool-call models, a valid `already_completed` result, a special-rule `needs_review` result, unknown-course clarification/fallback, and rejection of an Advisor claim that changes the Core status.
- **Files:** `tests/test_agent_integration.py` only; no teammate-owned source files changed.
- **Tests:** Focused `python -m pytest -q tests/test_agent_integration.py` - PASS (5 tests); full `python -m pytest -q` - PASS (69 tests); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Team impact:** Abdullah's Agent boundary is exercised without calling DeepSeek. Khaled must provide explicit prerequisite-coverage confirmation before positive eligibility cases can be expected from the integrated catalog.
- **Merge:** **DO NOT MERGE YET**; the new test change is local and uncommitted, RG-08 is missing, and the catalog still lacks prerequisite-coverage confirmation.
- **Next:** AM-06 - review Khaled's RG-08 work when a real branch/PR exists.

### 2026-11-04 - AM-01 - Refresh state and release pre-audit

- **Branch:** `integration/Ammar` at `6535094`, synchronized with `origin/integration/Ammar`; `origin/main` remains at `e715275` and is six commits behind the integration line. Working tree was clean at refresh time.
- **Remote/PR status:** `git fetch origin --prune` succeeded. GitHub PR #7 is closed and merged at `3b0e372`; GitHub reports no open pull requests. The complete integration-to-`main` diff was reviewed at 52 changed files.
- **Tests:** `python -m pytest -q` - PASS (69); focused interface unittest - PASS (2); Core unittest - PASS (32); Matcher unittest - PASS (30); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS; public import/Matcher/Catalog/Graph smoke - PASS.
- **Dependency audit:** `python -m pip install --dry-run -r requirements.txt` resolved the project requirements. `python -m pip check` - FAIL because unrelated globally installed packages conflict (`schemathesis` wants pytest 9 while the project pins pytest 8; other global packages conflict on protobuf/Pillow). This environment result is not a repository test failure, but a clean release environment still needs verification.
- **Release pre-audit:** Core-only eligibility authority, fail-closed statuses, synthetic-data boundary, no-secret source scan, and no official-registration claims passed static review. `README.md` still says Abdullah's Agent update is pending, and `docs/INTEGRATION_GATE_CHECKLIST.md` still reports 64 tests and pre-PR7 blockers; documentation drift must be corrected before release review.
- **Blockers:** RG-08 is not delivered; all 61 catalog rows currently lack explicit complete prerequisite-coverage confirmation; UI technology/ownership is undecided; live DeepSeek evaluation was not run; the project has no release PR to `main`.
- **Decision:** **DO NOT MERGE YET**. AM-01 is complete; this is a release pre-audit, not the final AM-10 release audit.
- **Next:** Correct documentation drift, verify a clean isolated environment, then wait for Khaled's RG-08/coverage delivery before AM-06 and the final release audit.

### 2026-11-04 - Release preparation - documentation and isolated environment

- **Status:** DONE locally; no product code or teammate-owned files changed.
- **Documentation:** Updated `README.md` to record PR #7 Agent integration and updated `docs/INTEGRATION_GATE_CHECKLIST.md` to record 69 tests, completed Agent gates, and the current RG-08/coverage blockers.
- **Isolated verification:** Created a temporary Python 3.11 virtual environment, installed only `requirements.txt`, then ran `python -m pip check` - PASS (no broken requirements), `python -m pytest -q` - PASS (69 tests), and `python -m compileall -q src tests` - PASS. The temporary environment was removed after verification.
- **Interpretation:** The earlier global `pip check` conflicts are outside the repository dependency set. The project requirements resolve cleanly in isolation.
- **Merge:** **DO NOT MERGE YET**; RG-08, prerequisite-coverage confirmation, UI decisions, and final release review remain incomplete.
- **Next:** AM-06 when Khaled provides a real RG-08 branch/API; otherwise continue only with independent release documentation or synthetic Core tests.

### 2026-11-04 - AM-11 - Optimize Codex workflow

- **Branch:** `integration/Ammar` at `394acc3`, synchronized with `origin/integration/Ammar`; GitHub read-only review found PRs #1–#7 closed and merged and no open PRs.
- **Status:** DONE locally; new workflow files are uncommitted and not pushed.
- **Change:** Added three project-local skills under `.agents/skills/`: `registerguard-alignment` for branch/contract/PR refreshes, `registerguard-core-safety` for deterministic fail-closed Core audits, and `registerguard-regression` for focused/full synthetic verification. Added a read-only `collect_git_snapshot.py` helper and the concise `TEAM_PARALLEL_ALIGNMENT.md` resume reference.
- **Research decision:** Consulted official OpenAI skill guidance and inspected public skill examples for Python, Git safety, and skill quality. No external skill was installed and no new MCP server was configured; the existing GitHub connector was used read-only for PR state.
- **Files:** `.agents/skills/**`, `TEAM_PARALLEL_ALIGNMENT.md`, `AMMAR_CODEX_ROADMAP.md`. No `src/**`, `data/**`, teammate-owned files, commits, pushes, merges, or branch history changed.
- **Validation:** `quick_validate.py` - PASS for all three skills; snapshot helper - PASS; helper `py_compile` - PASS; `python -m unittest tests.test_interface_contract -q` - PASS (2); `python -m unittest tests.test_special_rules -q` - PASS (32); `python -m unittest src.knowledge.test_course_matcher -q` - PASS (30); `python -m pytest -q` - PASS (69); `python -m compileall -q src tests .agents/skills` - PASS; `git diff --check` - PASS.
- **Team impact:** Future sessions can refresh state, audit Core safety, and run regression gates without rereading the entire repository. Khaled's RG-08/coverage blockers and Abdullah's ownership boundaries remain unchanged.
- **Merge:** **DO NOT MERGE YET**. The workflow change is local/uncommitted, and RG-08, complete prerequisite-coverage confirmation, UI decisions, and final release review remain open.
- **Next:** AM-06 when Khaled provides a real RG-08 branch/API; otherwise use the new skills for independent documentation or synthetic regression work.

### 2026-11-04 - Parallel sync - no new teammate changes

- **Branch:** `integration/Ammar` at `394acc3`; `git fetch origin --prune` succeeded.
- **Scope:** Compared only the recorded Khaled and Abdullah refs against their current remote refs. All five ranges had no new commits and no changed files; GitHub read-only search reported no open PRs.
- **Result:** No new compatibility problems and no evidence-based Ammar-only Core/Contracts improvement. No application code or teammate-owned files were modified.
- **Tests:** `python -m pytest -q` - PASS (69 tests).
- **Merge:** **DO NOT MERGE YET**; existing RG-08, prerequisite-coverage, UI, and release-review blockers remain unchanged.
- **Next:** AM-06 when Khaled provides a real RG-08 branch/API.

### 2026-11-04 - Workspace cleanup

- **Change:** Removed only ignored/generated cleanup targets: `.pytest_cache/`, `.uv-cache/`, all repository `__pycache__/` directories, all `.pyc` files, and the empty `output/` tree.
- **Result:** 59 items removed (10 directories and 49 bytecode files). `rtk/history.db`, source, data, tests, docs, and project skills were preserved.
- **Verification:** No cleanup targets remain; `git diff --check` - PASS. Tests were not rerun because only ignored caches and empty output directories were removed.
- **Next:** Continue normal development; caches will be recreated automatically when tools run.

### 2026-11-06 - AM-06 - Review and integrate Khaled PR #8 pre-RAG work

- **Branch:** `integration/Ammar` at `c648db7`; synchronized with `origin/integration/Ammar` after merge.
- **Status:** IN PROGRESS for AM-06; PR #8 pre-RAG review and integration complete, but RG-08 syllabus evidence retrieval is still outstanding.
- **Change:** Reviewed and merged PR #8 into `integration/Ammar`, adding project-approved prerequisite coverage for all 61 courses, completed-course grounding safeguards, placement-score grounding, academic-rule freshness coverage, Arabic/Persian digit handling, and regression documentation/tests.
- **Files:** `data/plan/courses.csv`, `docs/PRE_RAG_INTEGRATION_VALIDATION.md`, `src/agent/completed_course_grounding.py`, `src/agent/freshness.py`, `src/agent/intake.py`, `src/agent/request_understanding.py`, `src/knowledge/RG07_HANDOFF.md`, and five regression-test updates/additions.
- **Tests:** PR-head `python -m pytest -q` - PASS (102); focused PR8 tests - PASS (65); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS; Matcher unittest - PASS (30); interface unittest - PASS (2).
- **Other branches reviewed:** PR #8 `fix/khaled-pre-rag-integration` at `a954339`; target `integration/Ammar` at `a05769d` before merge; PR had no submitted reviews or comments; remote refreshed successfully.
- **Merge:** PR #8 merged into `integration/Ammar` as `c648db7`; no README file was changed by the PR. Not merged into `main`.
- **What Ammar learned:** The Core can now use the project-approved complete prerequisite-coverage flags, while the Agent rejects unsupported completed-course claims and stale academic context. RG-08 syllabus retrieval and independent university certification are still separate work.
- **Next:** AM-06 continuation - review Khaled's RG-08 evidence retrieval/source references when that PR is available, then run the release audit only after the remaining blockers are resolved.

### 2026-11-06 - AM-03B - Core safety review items 1–4

- **Branch:** `integration/Ammar` at `da50c31`, synchronized with origin before editing; 31 commits ahead of `origin/main`. Ammar explicitly requested these edits directly on the integration branch.
- **Status:** DONE locally; uncommitted and not pushed. Existing roadmap and team-alignment edits were preserved.
- **Findings reproduced:** The initial new regression run had 41 failures and 11 passes against the existing implementation. Swapped placement actions were accepted, direct checker calls bypassed structural validation, and successful special-condition checks omitted explanations/citations.
- **Change:** Enforced score-to-action ordering while allowing JSON row reordering; validated catalog containers, field types, sources, duplicate edges, and cycles at the direct checker boundary; kept absent coverage fail-closed for older callers. Successful results now explain and cite applicable passed conditions in existing `reason` and `source_refs` fields; `unmet_conditions` remains empty on success.
- **Files:** `src/core/academic_rules.py`, `src/core/catalog.py`, `src/core/checker.py`, `src/core/README.md`, `tests/test_core_safety_review.py`, `AMMAR_CODEX_ROADMAP.md`.
- **Tests:** Baseline full suite: 102 passed. Final new regression suite: 57 passed. Final `python -m pytest -q`: 159 passed, including Agent integration, shared interfaces, and Matcher tests. `python -m compileall -q src tests`: PASS. `git diff --check`: PASS.
- **Branch/PR comparison:** Fetch succeeded; GitHub reported no open PRs. Khaled's PR8 source `a954339` and Abdullah's integrated Agent source `46fe613` contain no commits beyond this integration history. No teammate source/data, contracts, or dependency files were edited.
- **Team impact:** Abdullah receives richer explanations with unchanged result keys. Khaled's valid catalog continues to load. Malformed catalogs cause every requested course to return `needs_review`, because even unrequested records can affect elective counting. Source validation checks presence/type, not independent policy certification.
- **Input -> processing -> output:** Synthetic request plus catalog/rules -> validate records and evaluate deterministic conditions -> safe status, explanation, and citations.
- **Merge:** REVIEW READY locally; no commit, push, or merge performed. Release to `main` still requires the remaining integration/release work.
- **Next:** Review item 5 (GitHub Actions checks). Items 5–10 were not implemented as part of the approved items 1–4 scope; RG-08 remains a separate team dependency.

### 2026-11-07 - AM-14 - Fail-closed request ID lists

- **Branch:** `feat/ammar-core-input-validation`, created from `origin/integration/Ammar` at `d1342a4`; fetch succeeded and GitHub reported no open PRs. Khaled's PR8 source and Abdullah's integrated Agent branch have no commits beyond integration.
- **Status:** DONE locally; uncommitted and not pushed.
- **Finding:** A scalar `completed_course_ids="0420151"` made an already completed course return `eligible`. New synthetic regressions reproduced nine failures before the fix.
- **Change:** Validate completed-course ID lists and desired-course containers at the deterministic Core boundary. Invalid input returns `needs_review`; alternatives return an empty list. Valid four-argument callers and existing result keys remain supported.
- **Files:** `src/core/checker.py`, `src/core/alternatives.py`, `tests/test_core_safety_review.py`, and this roadmap. No Khaled or Abdullah source files changed.
- **Tests:** New focused regression before fix - FAIL (9); final `python -m pytest -q tests/test_core_safety_review.py` - PASS (66); `python -m pytest -q tests/test_agent_integration.py` - PASS (5); full `python -m pytest -q` - PASS (168); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS.
- **Team impact:** Abdullah's direct Agent adapter now receives fail-closed Core checks for malformed request shapes. Khaled's catalog and source data are unchanged.
- **Input -> processing -> output:** Synthetic course-ID lists -> validate shape and ID format before checking rules -> safe `needs_review` or the normal deterministic result.
- **Merge:** DO NOT MERGE YET; this is local work and no PR review or release audit has been completed.
- **Next:** AM-15 - refresh Ammar-owned current-state documentation while Khaled's RG-08 remains pending.

### 2026-11-07 - AM-15 - Refresh current-state documentation

- **Branch:** `feat/ammar-core-input-validation` from `origin/integration/Ammar` at `d1342a4`; remote refresh succeeded, GitHub reported no open PRs, and no new commits appeared on Khaled's PR8 or Abdullah's integrated Agent source branches.
- **Status:** DONE locally; uncommitted and not pushed.
- **Change:** Updated the root README, team alignment reference, and integration checklist to reflect PR #8's project-approved prerequisite coverage for all 61 courses, current branch refs, and measured tests. Historical roadmap entries were preserved. UI technology and current ownership remain unresolved in the active instructions.
- **Files:** `README.md`, `TEAM_PARALLEL_ALIGNMENT.md`, `docs/INTEGRATION_GATE_CHECKLIST.md`, and this roadmap. Earlier AM-14 Core/test edits remain in the same working tree; no Khaled or Abdullah implementation files changed.
- **Tests:** `python -m pytest -q` - PASS (168); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS. Current catalog count: 61 courses, 37 prerequisite relations, and 61 complete-coverage flags.
- **Team impact:** Khaled's RG-08 remains pending; Abdullah's Agent contract is unchanged. The checklist now distinguishes project-approved coverage from independent university certification.
- **Input -> processing -> output:** Fresh Git/PR/test/catalog evidence -> update current documentation -> accurate team reference and merge gate.
- **Merge:** DO NOT MERGE YET; changes are local, the UI-skill branch also edits the roadmap, and no PR review or release audit has occurred.
- **Next:** AM-13 - prepare a document-based UI specification using the supplied files; keep UI implementation deferred.

### 2026-11-07 - AM-13 - Document-based UI screen specification

- **Branch:** `feat/ammar-core-input-validation` from `origin/integration/Ammar` at `d1342a4`; remote fetch succeeded and GitHub reported no open PRs. The published UI Director branch changes only its skill files and the roadmap relative to integration.
- **Status:** DONE locally; uncommitted and not pushed.
- **Change:** Added a four-view student journey with required selection, result, source/alternative, error, loading, and retry states. Mapped the existing `AuditRequest` and `AuditReport` fields, including optional academic facts, Core-only statuses, source limits, Arabic RTL, and LTR course IDs. This is a planning artifact; no frontend or Figma visual review was performed.
- **Files:** `docs/UI_SCREEN_SPEC.md` and this roadmap. Earlier AM-14 and AM-15 local edits remain in the same working tree; no teammate implementation or data files changed.
- **Verification:** Compared the specification with `src/contracts.py`, the published UI Director references, and a synthetic `run_advisor` report; `python -m pytest -q` - PASS (168); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS. Browser screenshots and Figma review - NOT RUN because no frontend or Figma file is present.
- **Team impact:** Khaled's RG-08 can add real evidence later without changing Core status. Abdullah's Agent continues to supply the report; the future UI must render it without inventing decisions.
- **Input -> processing -> output:** Supplied design references plus current contracts -> define screens and states -> implementation-ready planning document.
- **Merge:** DO NOT MERGE YET; work is local and no PR, UI ownership decision, or visual QA exists.
- **Next:** Review an Ammar-owned automated test gate for team PRs while RG-08 remains pending.

### 2026-11-07 - AM-17 - Prepare automated Python PR checks

- **Branch:** `feat/ammar-core-input-validation` from `origin/integration/Ammar` at `d1342a4`; remote fetch succeeded and GitHub reported no open PRs. No newer Khaled or Abdullah commits appeared beyond integration.
- **Status:** DONE locally; workflow not committed or pushed, so no GitHub Actions run exists yet.
- **Change:** Added `.github/workflows/python-checks.yml` for PRs to `integration/Ammar` or `main`, pushes to those branches, and manual dispatch. It uses Python 3.11, existing requirements, `pip check`, the synthetic full suite, and compile checks. Permissions are read-only; no new project dependency was added.
- **Files:** `.github/workflows/python-checks.yml` and this roadmap. Earlier AM-14, AM-15, and AM-13 edits remain local; no teammate source or academic data changed.
- **Tests:** Local YAML parse - PASS (three events, six steps); `python -m pytest -q` - PASS (168); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS. GitHub Actions execution - NOT RUN.
- **Team impact:** Once published and integrated, the same Python gate can check Khaled and Abdullah PRs automatically. The workflow does not grant merge permission or certify academic sources.
- **Input -> processing -> output:** A PR or target-branch push -> install current requirements and run checks -> visible pass/fail status on GitHub.
- **Merge:** DO NOT MERGE YET; no workflow run or PR review exists, and Ammar must approve integration separately.
- **Next:** Review the combined Ammar-only local diff and prepare a clean publication plan; keep RG-08 and teammate-owned modules untouched.

### 2026-11-07 - AM-18 - Publish Ammar's feature branch

- **Branch:** `feat/ammar-core-input-validation`, based on `origin/integration/Ammar` at `d1342a4`; remote fetch succeeded and GitHub showed no open PRs before publication.
- **Status:** Published to `origin` by Ammar's explicit commit-and-push request; no PR or merge was made.
- **Change:** Committed the previously verified AM-14 Core input guard, AM-15 documentation refresh, AM-13 UI screen specification, and AM-17 Python workflow as one Ammar-owned feature branch.
- **Files:** `src/core/checker.py`, `src/core/alternatives.py`, `tests/test_core_safety_review.py`, `README.md`, `TEAM_PARALLEL_ALIGNMENT.md`, `docs/INTEGRATION_GATE_CHECKLIST.md`, `docs/UI_SCREEN_SPEC.md`, `.github/workflows/python-checks.yml`, and this roadmap.
- **Verification:** `python -m pytest -q` - PASS (168); Core safety - PASS (66); Agent integration - PASS (5); compile check, YAML parse, and `git diff --check` - PASS. GitHub Actions run - NOT RUN at publication.
- **Team impact:** No Khaled or Abdullah source/data files or contracts changed. The branch is ready for a separate PR review against `integration/Ammar`; the UI-skill branch also edits this roadmap and will need an overlap review.
- **Input -> processing -> output:** Reviewed Ammar-owned diff -> commit and push the feature branch -> a remote branch that teammates can inspect.
- **Merge:** DO NOT MERGE YET; there is no reviewed PR or GitHub Actions run, and `main` remains separate.
- **Next:** Review a PR from this branch to `integration/Ammar` when requested; wait for Khaled's RG-08 delivery before its integration review.

### 2026-11-26 - AM-19 - Persistent project memory and initial Ammar audit

- **Branch:** `integration/Ammar` at local commit `1eeef21`; fetch succeeded. The isolated AM-19 source commit was `899bbb6` on `feat/ammar-core-input-validation`.
- **Status:** DONE for memory initialization, initial audit, and local integration; application behavior unchanged. The remote integration branch was not pushed.
- **Change:** Created `.codex/memory/PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `ENGINEERING_DECISIONS.md`, `IMPLEMENTATION_STATUS.md`, `CODE_QUALITY.md`, `KNOWN_ISSUES.md`, and `SESSION_LOG.md`, plus `.codex/skills/registerguard-engineering/SKILL.md`.
- **Audit scope:** `src/contracts.py`, `src/core/**`, root configuration/workflow files, and shared Core/interface tests. Confirmed that the Core remains the only eligibility authority and that current synthetic behavior is fail-closed for tested cases.
- **Findings:** A malformed direct `academic_context` can raise `AttributeError`; an unreviewed completed prerequisite record can satisfy a dependent course and return `eligible`. Both are recorded for focused regression and policy/contract coordination before implementation. Medium/low maintainability and reproducibility items are also recorded.
- **Tests:** Feature-branch audit before integration: `rtk pytest -q` — PASS (168) and focused Core/interface suite — PASS (100). Post-integration on `integration/Ammar`: `rtk pytest -q` — PASS (159); `rtk python -m compileall -q src tests` — PASS; `rtk git diff --check` — PASS. `rtk python -m pip check` — FAIL because unrelated globally installed packages conflict with protobuf, pytest, and Pillow requirements; use an isolated environment for dependency verification.
- **Team impact:** No teammate-owned source or data changed. Khaled's RG-08 work remains a separate review dependency; Abdullah's Agent contract is unchanged; UI ownership remains undecided.
- **Integration:** Local AM-19 commit `1eeef21` is applied to `integration/Ammar`; no teammate-owned files were changed.
- **Release:** DO NOT MERGE YET into `main`. The two High Core findings remain unresolved, no remote integration push was made, and no release audit was performed.
- **Next:** Push only after Ammar's confirmation; then agree the completed-prerequisite policy, add focused tests, harden malformed Core context handling, and rerun the full gate before AM-06/AM-10.

### 2026-11-27 - AM-06 - Review Khaled PR #9 RG-08 pilot

- **Branch/PR:** `integration/Ammar` at `53cc8b5`; PR #9 head `origin/feat/khaled-syllabus-rag` at `7a0a4bc`, targeting `integration/Ammar`. Remote fetch succeeded. A separate `origin/feat/khaled-rag-full-corpus` ref at `53de8e1` was not mixed into this review.
- **Status:** IN PROGRESS; reviewed but not merged. GitHub has no CI checks for the PR. A formal `REQUEST_CHANGES` review was submitted because the required diff gate fails.
- **Scope/ownership:** 239 changed files, including RG-08 code, metadata, adapted PDFs, tests, and documentation. No `src/core/**`, `src/contracts.py`, `src/agent/**`, `data/plan/**`, or root dependency changes were found in the PR diff. The Core remains the only eligibility authority. The pilot documents remain internal-only and not student-facing.
- **Verified evidence:** Exact PR-head worktree: `rtk pytest -q` - PASS (345); RG-08 subset - PASS (186, 129 deselected); `rtk run python -m compileall -q src tests` - PASS; read-only audit - PASS (61 catalog records, 61 metadata records, 1 approved course, 60 blocked). GitHub metadata: PR open, target correct, mergeable, no CI checks, no prior reviews before this review.
- **Blocker:** `rtk proxy git diff --check 53cc8b5...7a0a4bc` - FAIL. Ten added Markdown lines in `data/knowledge/metadata/alignment_reviews/0112220.md`, `0114150.md`, `0125130.md`, and `0125220.md` contain trailing whitespace; added PDFs also produce diff-check noise without a PDF attribute. Khaled-owned files were not edited.
- **Team impact:** Abdullah may use the documented evidence-only `retrieve_syllabus()` boundary after a trusted pilot index is provisioned; no Agent integration was performed. Ammar/Core contracts are unchanged. Source permissions, human/blind evidence review, and student-facing generation remain blocked by the handoff.
- **Merge:** DO NOT MERGE YET into `integration/Ammar` until the diff gate is corrected or an explicit repository exception is coordinated and rerun on the exact PR head. This PR is not a release to `main`.
- **Next:** Khaled - clean the four review documents and coordinate PDF diff handling, then rerun full tests and diff checks. Ammar - re-review PR #9; after integration, run the post-merge regression and continue AM-10 only after remaining release gates are addressed.

### 2026-11-27 - AM-06 - Merge Khaled PRs #9 and #10 for Abdullah's handoff

- **Result:** PR #9 merged into `integration/Ammar` as `7c34e7d`; PR #10 merged afterward as `fe83818`. GitHub confirms both closed and merged. Local `integration/Ammar` fast-forwarded to `fe83818`, matching origin; the pre-existing roadmap and alignment edits remain uncommitted.
- **Reviewed scope:** PR #9 delivered the 61-record RG-08 pilot corpus, retrieval service, metadata, PDFs and tests. PR #10 added the full-corpus internal `KnowledgeAPI`, index builder, source-scoped evidence handling, evaluation and Abdullah handoff. The #10 branch contains #9; its incremental diff had 70 changed files. Neither PR changed `src/contracts.py`, `src/core/**`, `src/agent/**`, `data/plan/**` or root `requirements.txt`.
- **Tests:** PR #9 head: 186 RG-08 and 345 full tests passed. PR #10 head: 72 focused and 332 full tests passed; compilation passed. After both merges on integration: 72 focused RG-08, 5 Agent integration, 2 interface and 332 full tests passed; `python -m compileall -q src tests` and local `git diff --check` passed. GitHub CI checks were absent.
- **Accepted exception:** The combined PR diff retained ten trailing-space lines in four Khaled review documents and PDF text-diff noise. Ammar explicitly requested the merges after that issue was reported. PR #10's incremental diff check passed; this exception is recorded for later cleanup, not described as a passing combined diff gate.
- **Index gate:** A local PyMuPDF 1.28.2 rebuild produced 61 profiles, 56 educational courses, 5 limited profiles and 486 chunks, but its SHA-256 did not match the API's pinned `5112242e...` digest, even with LF checkout. The evaluated index was not present locally; live KnowledgeAPI retrieval and Ollama evaluation were NOT RUN. Without the exact artifact the API returns `no_index` or `invalid_index`.
- **Team impact:** Abdullah can now base an Agent adapter on `origin/integration/Ammar` and `data/knowledge/RG08_API_HANDOFF.md`; keep candidate evidence out of student-facing responses. Khaled must supply and verify the authorized evaluated index and investigate the rebuild mismatch. Ammar's Core remains the only eligibility authority. No release to `main` or student-facing approval was made.
- **Next:** Abdullah implements and tests the safe adapter. Khaled coordinates index provisioning and hash reconciliation. Ammar reviews that integration and the outstanding Core/release gates before AM-10.

### 2026-11-27 - AM-20 - Verify and provision Khaled's exact RG08 index

- **Branch:** `integration/Ammar` at `fe83818`, matching `origin/integration/Ammar`; existing roadmap/alignment edits were preserved.
- **Status:** DONE and published for integration review in PR #11; Ammar explicitly approved merging it into `integration/Ammar`. No release to `main` is approved.
- **Change:** Moved the supplied index package outside Git/OneDrive, set user `RG08_INDEX`, verified exact index/selector pins and schema, provisioned `qwen3:4b` plus `intfloat/multilingual-e5-small`, reproduced and explained the rebuild mismatch, and added `RG08_INDEX_VERIFICATION_REPORT.md`.
- **Mismatch result:** Both indexes have identical 486 chunks. Only eight provenance hashes and 60 profile `metadata_sha256` fields differ because `core.autocrlf=true` changed LF source bytes to CRLF. Replacing only those hash fields reproduces the exact evaluated bytes and pinned SHA-256.
- **Tests:** Focused API/pipeline `python -m pytest -q tests/test_rg08_api.py tests/test_rg08_retrieval_first_probe.py` - PASS (47); live English/Arabic and fail-closed routing smoke - PASS; isolated `.venv` `pip check` - PASS; isolated full `python -m pytest -q` - PASS (332); `python -m compileall -q src tests` - PASS. Global Python still has unrelated protobuf/pytest/Pillow conflicts.
- **Handoff:** Abdullah can initialize `KnowledgeAPI` from `RG08_INDEX` and implement the safe Agent adapter. Raw evidence stays internal and all eligibility/prerequisite decisions stay with Core.
- **Publication:** [PR #11](https://github.com/loplop05/Register-Guard/pull/11) targets `integration/Ammar`; final GitHub merge state must be verified after the merge action.
- **Blockers:** The separately named final handoff ZIP was not found; Agent adapter/tests, source authorization, independent evidence review, UI safety, and release audit remain open.
- **Merge:** **DO NOT MERGE TO `main` YET**. This is local integration provisioning, not student-facing approval.
- **Next:** Abdullah implements the adapter and synthetic non-disclosure/Core-routing tests; Ammar reviews before AM-10.

### 2026-12-01 - AM-21 - Review Abdullah PR #12 RG08 Agent adapter

- **Branch/PR:** Clean `integration/Ammar` at `6fe042c`, matching origin; PR #12 head `96cb2ca` targets that exact base and remains open/draft.
- **Status:** REVIEWED and **BLOCKED BEFORE INTEGRATION**. GitHub review `6120670337` requested changes; follow-up comment `7292152240` records two additional exact-head reproductions. No merge, commit, push, or teammate-file edit was performed.
- **Reviewed scope:** Five Abdullah-owned Agent files and two shared synthetic test files (1,132 additions / 34 deletions). No Core, contract, Knowledge, data, requirement, or root-configuration change; merge-tree simulation had no conflicts.
- **Verified safety:** RAG cannot create or override a deterministic Core status. The adapter validates seven-digit ASCII IDs, bounded questions, the exact internal API envelope, and returns only fixed actions/messages; raw evidence, profile context, diagnostic reasons, and exceptions do not enter Agent state or output.
- **Blockers reproduced:** Comparative wording (`مقارنة`) and a second course placed before the selected reference can call KnowledgeAPI for only one course instead of clarifying. A checkpoint without the new private `last_student_message_id` can replay its last HumanMessage on an empty invocation. These contradict the PR's stated multi-course/replay fixes.
- **Tests:** Integration baseline `rtk pytest -q` - PASS (332). PR head focused gate - PASS (215); full suite - PASS (404); `compileall`, `git diff --check`, isolated `.venv` `pip check`, and merge-tree simulation - PASS. The real evaluated index first returned `generation_unavailable` while Ollama was unavailable and the adapter failed closed; after local Ollama startup, the same approved evaluation case returned the fixed safe `review_required` projection with no evidence leak. Live DeepSeek - NOT RUN.
- **GitHub:** PR #12 had no Actions run or prior human review; only Devin Review reported success. The Ammar Python workflow is not present on the integration branch, so local exact-head evidence was required.
- **Team impact:** Abdullah owns the required implementation fix. Khaled's KnowledgeAPI and Ammar's Core/contracts remain unchanged. PR #12 must be re-reviewed at its new exact head before any integration.
- **Merge:** **DO NOT MERGE YET** into `integration/Ammar`; consequently **DO NOT MERGE TO `main`**.
- **Next:** Abdullah fixes the three reproduced boundary cases and reruns the gates. Ammar then refreshes GitHub state, reviews the new diff, reruns exact-head and post-merge regressions, and only then decides on integration.

### 2026-12-02 - AM-21 - Integrate Abdullah PR #12 after re-review

- **Branch/PR:** Refreshed `integration/Ammar` and PR #12. The PR targeted `integration/Ammar`, head `b55ce97` was unchanged, and GitHub reported it mergeable. It was converted from draft, approved at the exact head, and merged as `d2fa01e`.
- **Status:** DONE. The compound-course comparison guard now covers Arabic and English comparison wording and the legacy/empty-checkpoint replay guard is covered by assembled-graph regressions. The deterministic Core remains the only eligibility authority.
- **Reviewed scope:** Seven changed files: five Abdullah-owned Agent files, the Agent handoff, and two shared synthetic test files. No Core, contract, Knowledge, data, dependency, or root-configuration files changed; merge-tree simulation had no conflicts.
- **Tests:** Exact PR head focused Agent/adapter/graph gate - PASS (146); full synthetic suite - PASS (473); interface - PASS (2); special rules - PASS (32); course matcher - PASS (30); `compileall` and PR diff-check - PASS. The post-merge tree reproduced the Agent gate (146), full suite (473), compile, and merge diff-check successfully.
- **Team impact:** Abdullah's RG08 Agent adapter is now available on `integration/Ammar`; Khaled's KnowledgeAPI and Ammar's Core/contracts were not modified. The adapter remains an internal, fail-closed explanation path and does not make eligibility decisions.
- **Merge:** **MERGE READY** for this integration task; PR #12 is merged into `integration/Ammar`. This does not approve release to `main`.
- **Next:** AM-09 remains blocked on UI technology/ownership; then AM-10 release audit after RG08 evidence and source-review gates are complete.

### 2026-12-02 - AM-22 - Close Ammar Core safety findings and reconnect the report boundary

- **Branch:** `integration/Ammar` at `02ed806`; changes are Ammar-owned and currently uncommitted.
- **Status:** DONE locally. The Core now validates malformed direct and nested academic context before evaluation and treats a completed prerequisite with an unreviewed catalog record as unresolved `needs_review`.
- **Files:** `src/contracts.py`, `src/core/checker.py`, `tests/test_core_safety_review.py`, `tests/test_interface_contract.py`, `README.md`, and this roadmap. No Khaled or Abdullah implementation files changed.
- **Input -> processing -> output:** malformed context or unreviewed prerequisite -> deterministic Core safety guard -> structured `needs_review` with a stable condition code, preserved sources, and no unsupported `eligible` result.
- **Tests:** focused Core/special/interface/Agent suite - PASS (108); full `rtk python -m pytest -q` - PASS (485); `compileall` - PASS; `git diff --check` - PASS; isolated `.venv` dependency check - PASS; global `pip check` remains an unrelated environment failure.
- **Team impact:** The frontend can rely on the same `AuditRequest`/`AuditReport` boundary for these failure cases. Khaled's RG08 evidence review, Abdullah's real-runtime Agent smoke, and UI technology/ownership remain separate gates.
- **Merge:** NOT AT A MERGE GATE; local changes need Ammar's normal commit/PR decision. This does not approve release to `main`.
- **Next:** Agree the UI transport/owner for AM-09, then complete the remaining RG08 and release gates before AM-10.

### 2026-12-03 - AM-23 - Restore Core input fail-closed guards

- **Branch:** `integration/Ammar` at `6e92068`; remote fetch succeeded and the working tree was clean before this task.
- **Status:** DONE locally; changes are uncommitted and no commit, push, merge, or teammate-file edit was performed.
- **Change:** Restored validation for completed and desired course-ID containers, rejected unknown completed/request IDs before alternatives, guarded academic-context membership checks against unhashable values, and rejected out-of-range placement scores when no placement rule would otherwise inspect them. Existing placement-specific condition codes and unresolved external-prerequisite details were preserved.
- **Files:** `src/core/checker.py`, `src/core/alternatives.py`, `tests/test_core_safety_review.py`, and this roadmap. No `src/agent/**`, `src/knowledge/**`, or `data/**` files changed.
- **Input -> processing -> output:** malformed/unknown request or academic facts -> deterministic Core validation -> structured `needs_review` or an empty alternative list; valid placement-specific cases keep their existing rule-specific result.
- **Tests:** `python -m pytest -q tests/test_core_safety_review.py tests/test_special_rules.py tests/test_interface_contract.py tests/test_agent_integration.py` - PASS (122); `python -m pytest -q` - PASS (499); `python -m compileall -q src tests` - PASS; Core-scope `git diff --check` - PASS. The full requested diff check still reports existing non-Core whitespace/PDF noise in added documentation and knowledge files.
- **Team impact:** The Core interface remains compatible for Abdullah's Agent adapter; Khaled's Knowledge/data modules were untouched. Malformed direct Core inputs now fail closed without creating unsupported eligibility.
- **Merge:** DO NOT MERGE YET into `main`; local changes are uncommitted, the full diff hygiene gate still has non-Core blockers, and the release audit AM-10 remains open.
- **Next:** Keep AM-09 blocked pending UI ownership/technology, then complete AM-10 release audit after this local change is reviewed and published by Ammar.

### 2026-12-03 - AM-24 - Review and integrate Abdullah PR #13 frontend-safe output handoff

- **Branch/PR:** Refreshed `integration/Ammar` at `0410b3a` and PR #13. The PR targets `integration/Ammar`, head `12ff15a`, remains open/draft, and changes only `src/agent/FRONTEND_OUTPUT_HANDOFF.md` (41 additions). The current branch included AM-23 after the PR base, so the PR head was one commit ahead and one current-branch commit behind.
- **Status:** DONE for local integration. Exact-head review found no ownership, contract, dependency, source-safety, or merge-conflict issue. The PR commit was cherry-picked as `1a874a1`; no teammate source, tests, contracts, data, or root configuration changed.
- **Compatibility:** The handoff correctly documents `build_advisor_graph`, `run_advisor`, `AuditRequest`/`AuditReport`, current-turn Core freshness, safe projected RG08 messages, evidence non-disclosure, seven-digit string IDs, and Arabic RTL/LTR guidance. It does not implement the UI or authorize student-facing evidence.
- **Tests:** `python -m pytest -q` - PASS (499); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS; `git diff --check origin/main...HEAD` - PASS. GitHub head status has only Devin Review success; workflow runs are NOT RUN.
- **Team impact:** Abdullah should update his feature branch from current `origin/integration/Ammar` before further Agent work and still needs the real Agent-to-KnowledgeAPI runtime smoke. UI technology, owner, transport, RG08 source authorization, independent evidence review, blind benchmark, and AM-10 release audit remain open.
- **Merge:** **MERGE READY** for local integration into `integration/Ammar`; PR #13 itself remains an open/draft GitHub PR and was not merged remotely. **DO NOT MERGE TO `main` YET**.
- **Next:** Decide the UI technology/owner/transport, coordinate Abdullah's runtime smoke, complete Khaled's evidence gates, then run AM-10 release audit.

### 2026-12-03 - AM-25 - Prepare Khaled's final RG08 synchronization handoff

- **Branch:** `integration/Ammar` at `9b870a2`, clean and matching `origin/integration/Ammar` after publication of this handoff.
- **Status:** DONE for the Ammar-owned coordination package. Added `docs/KHALED_FINAL_HANDOFF.md` and refreshed `docs/INTEGRATION_GATE_CHECKLIST.md` with finite K-1 through K-4 acceptance criteria and a precise definition of 100% backend readiness for starting frontend integration.
- **Khaled scope:** source authorization, independent human evidence review, blind/held-out benchmark, exact index/environment reproducibility, final RG08 report updates, and verification of focused/full gates. Khaled-owned `data/**` and `src/knowledge/**` files were not changed.
- **Team scope:** Abdullah's runtime smoke and the UI technology/owner/transport decision remain separate readiness checks. Frontend readiness is not student release approval and does not authorize a merge to `main`.
- **Tests:** No runtime code changed. Baseline remains `python -m pytest -q` - PASS (499), `python -m compileall -q src tests` - PASS, and `git diff --check` - PASS from the current published baseline; the documentation changes require the final gate rerun after commit.
- **Next:** Khaled syncs `origin/integration/Ammar`, completes K-1 through K-4, and returns exact evidence. Ammar then verifies the final gate before frontend integration starts.

### 2026-12-03 - AM-26 - Complete live KnowledgeAPI and Agent-adapter smoke

- **Branch:** `integration/Ammar` at `4bdd6a4`, clean and matching `origin/integration/Ammar` before this verification task.
- **Status:** DONE for the direct live RG08 boundary. The exact configured index and local Ollama `qwen3:4b` were used; Khaled-owned KnowledgeAPI/data files were not changed.
- **Live results:** `0114150` -> `evidence_review_pending` with 3 internal evidence items; `0142492` -> `core_only` with no evidence; `0142490` -> `profile_only` with no evidence. All public answers were empty and `student_facing` was false. The Agent adapter returned only `review_required`, `delegate_core`, or `limited_profile` with fixed `action`/`message` fields.
- **Tests:** focused Agent/API suite - PASS (193); full synthetic suite - PASS (499); compile and diff checks - PASS. Full natural-language DeepSeek graph smoke - NOT RUN because `DEEPSEEK_API_KEY` is absent.
- **Next:** Khaled continues K-1 through K-4. If the team requires full production-like graph routing evidence, provide a controlled DeepSeek credential and rerun without printing or committing secrets.

### 2026-12-04 - AM-27 - Review Khaled PR #14 RG08 final delivery

- **Branch/PR:** Remote state refreshed successfully. `integration/Ammar` is clean at `c4422a2`, matching `origin/integration/Ammar`. PR #14 is open, non-draft, mergeable, and targets `integration/Ammar`; head `009ac0e` is `origin/feat/khaled-final-rg08`.
- **Reviewed scope:** Nine files, 113 additions and 7 deletions. Changes are limited to Khaled's `src/knowledge/**` and `data/knowledge/**`, coordinated `docs/**`, and the focused RG08 test. No Core, Agent, UI, contract, dependency, or root configuration changes; no diff-check errors.
- **Verification:** Exact PR-head worktree passed `python -m pytest -q tests/test_rg08_retrieval_first_probe.py tests/test_rg08_api.py` (55), `python -m pytest -q` (507), `python -m compileall -q src tests`, and `git diff --check`. The new selector hash computed from the changed file matches the pinned value `f299e258...512e6`.
- **Review disposition:** Independent human evidence review was skipped at Ammar's request and remains unsatisfied. Student-facing evidence remains disabled. The PR documents fresh Arabic coverage limitations, incomplete DeepSeek graph smoke, and no release approval.
- **GitHub status:** No GitHub Actions workflow run exists for the head; Devin Review is successful; Copilot review could not run because of quota. The PR has not been merged.
- **Merge:** **REVIEW READY for internal integration; MERGE PENDING Ammar's explicit approval. DO NOT MERGE TO `main`.** Skipping human review does not authorize student-facing evidence or release.
- **Next:** If Ammar explicitly approves, merge PR #14 into `integration/Ammar`, refresh the post-merge head, rerun the full regression, and record the merge SHA. Otherwise keep PR #14 open while the release gates remain pending.

### 2026-12-04 - AM-28 - Post-merge backend validation and main release gate

- **Integration:** PR #14 was explicitly approved and merged by Ammar into `origin/integration/Ammar` as `8a80d1b`. The local checkout remains at `c4422a2` with the pre-existing uncommitted roadmap update preserved.
- **Tests on the exact merged remote tree:** interface 3, special rules 32, matcher 30, Agent integration 5, RG08 focused 55, and full synthetic suite 507 all passed. `compileall` passed. The PR-specific diff check passed.
- **Live safety smoke:** With the exact index hash `5112242e...8628bf` and local Ollama `qwen3:4b`, `0114150` returned `evidence_review_pending` and projected to `review_required`; `0142492` returned `core_only` and projected to `delegate_core`; `0142490` returned `profile_only` and projected to `limited_profile`. All public answers were empty and `student_facing` was false.
- **Release blockers:** Independent human evidence review remains skipped; the fresh benchmark is not independently authored; source redistribution rights are not independently verified; full DeepSeek graph smoke is not run because no key is configured; frontend technology/owner/transport are not selected; and `git diff --check origin/main...origin/integration/Ammar` still reports pre-existing trailing whitespace in four metadata Markdown files plus binary PDF noise.
- **Decision:** **INTERNAL INTEGRATION READY. DO NOT MERGE TO `main` YET.** The backend cannot be called 100% frontend/release ready while the listed gates remain open.
- **Next:** Resolve or explicitly record each release-gate exception, then create and review a release PR from `integration/Ammar` to `main`; rerun the final audit before merging.

### 2026-12-04 - AM-29 - Promote backend integration to main

- **Release PR:** Created and reviewed PR #15 from `integration/Ammar` to `main`; the complete diff had no merge-tree conflicts. PR #15 merged successfully as `f3ca81e5`.
- **Scope:** Backend only. PR #14 RG08 changes, Core, Agent, contracts, catalog, tests, documentation, and integration skills are now present on `main`; no frontend implementation was added.
- **Verification on exact `origin/main`:** `python -m pytest -q` passed with 507 tests; `python -m compileall -q src tests` passed; `git diff --check` passed; `origin/integration/Ammar` is an ancestor and has no content diff from `origin/main`.
- **Safety:** Live RG08 boundary smoke was already verified on the merged integration tree: `0114150` -> `review_required`, `0142492` -> `delegate_core`, `0142490` -> `limited_profile`; answers remained empty and `student_facing` remained false. Core remains the only eligibility authority.
- **Disposition:** Backend is merged to `main` as an internal engineering baseline. Human evidence review, full DeepSeek smoke, and source-rights verification remain documented limitations; this merge does not authorize student-facing evidence or official registration claims.
- **API key location:** `src/agent/llm.py` reads `DEEPSEEK_API_KEY` from the process environment or a local project-root `.env` file via `python-dotenv`. Never commit `.env` or print the key.

## Frontend delivery status

- **FE-AM-02:** Visual direction approved in principle. Team design review, the full course-tree interaction review, and accessibility gates remain open.
- **FE-AM-03:** Shared web foundation implemented on `feat/fe-am-03-foundation`; desktop web only. The ten routes, shared shell/state/contracts/mock fixtures, S03/S10, owner placeholders, tests, and startup instructions are available under `frontend/`. This does not implement teammate screens or connect a backend.
- **Integration gate:** Ammar authorized publishing this foundation to `integration/Ammar` so the feature owners can sync and begin independent work. FE-AM-02 team design review and accessibility gates remain open; no merge to `main` is included.

### 2026-12-11 - FE-AM-03 - Build shared web foundation

- **Base and preservation:** Created a separate worktree from refreshed `origin/integration/Ammar` at `eb65385`. Preserved the FE-AM-02 worktree and transferred only approved design references and visual artifacts; inherited cleanup and teammate-owned documentation changes were excluded.
- **Implementation:** Added React + TypeScript + Vite, React Router, CSS Modules and tokens, desktop AppShell, English/Arabic LTR/RTL, ten screen routes, in-memory selections, browser-safe DTOs, fixed DEMO fixtures/mock client, S03/S10, teammate route placeholders, unit tests, and `frontend/README.md` ownership instructions.
- **Backend safety:** Browser resources observed during three actual React screenshots were same-origin only (0 external requests). Mock client returns local fixtures. No academic eligibility computation exists in the frontend.
- **Verification:** `npm run typecheck`, `npm run build`, `npm run test:unit` (5 passed), `npm run lint` (pass with one React Fast Refresh warning), `npm audit` (0 vulnerabilities), and `python -m pytest -q` (507 passed). Desktop screenshots exported at 1440 px in English S03/S10 and Arabic S10. Mobile layout was outside the approved scope. FE-AM-02 accessibility and team review remain open.
- **Team:** Feature ownership folders and routes are reserved for Khaled (S01/S02/S08), Abdullah (S04/S05/S09), and Mohammad (S06/S07). They must begin from the foundation branch after its reviewed merge into `integration/Ammar`.
- **Git status:** Ammar authorized a focused commit and fast-forward publish to `origin/integration/Ammar`. No PR is needed for the requested direct integration update; no merge to `main` is included.

### 2026-12-11 - FE-AM-08/09/10 - Connect the web foundation to project data and deterministic Core

- **Branch/base:** `feat/ammar-live-core-workflow` was created from refreshed `origin/integration/Ammar` at `bc0cabd`. Commit `2bec47a` is pushed to the feature branch and fast-forwarded to `origin/integration/Ammar`. No unrelated or teammate-owned feature files were changed.
- **Data boundary:** Added a local FastAPI service that reads the repository's reviewed pilot catalog and academic rules. Catalog and eligibility endpoints call Ammar's deterministic Core directly; the browser cannot set statuses and no Agent/RAG answer controls eligibility. The dataset is not a university SIS/student-record connection.
- **Frontend boundary:** Replaced production demo fixtures/client with same-origin `/api` requests. Shared app state exposes the real catalog, in-memory selections, live check submission, Core results, loading and error state for feature owners. Teammate screens remain placeholders.
- **Safety:** Course IDs are seven ASCII digits, server DTOs omit raw source refs/evidence, request bodies are validated, no student data is persisted, and documented startup binds API to loopback. Authentication, SIS integration, hosted deployment controls, and FE-AM-02 design/accessibility reviews remain open.
- **Verification:** `python -m pytest tests/test_web_api.py -q` - PASS (5 passed); `python -m pytest -q` - PASS (512 passed); `python -m compileall -q src tests` - PASS; frontend lint/typecheck/unit/build and `npm audit` - PASS (3 unit tests, 0 vulnerabilities; no lint warnings); current React desktop screenshots captured against the running API with 0 external requests and no horizontal overflow at 1440px English/Arabic views; `git diff --check` - PASS after final documentation updates.
- **Modern Web Guidance:** Used its current fetch/security guidance; the API stays same-origin through the development proxy, error messages are sanitized, and user data is not inserted as HTML.
- **Next:** Teammates can sync the updated integration branch. Their screens must consume `useAppState()`/`apiClient`; then conduct end-to-end keyboard/accessibility and result safety review. FE-AM-02 review and accessibility gates remain open.

### 2026-12-11 - AM-30 - Organize shared frontend source folders

- **Base:** Created `feat/ammar-repo-organization` from refreshed `origin/integration/Ammar` at `abccc71`; no teammate UI branches were present in fetched refs.
- **Changes:** Grouped `App.tsx` with its test under `frontend/src/app/` and moved temporary route placeholder files under `frontend/src/app/router/`. Updated imports and the frontend handoff paths. Removed the empty local `src/ui/` and `frontend/src/lib/fixtures/` folders; Git does not track empty directories.
- **Preserved:** Khaled's, Abdullah's, and Mohammad's eight reserved feature folders, FE-AM-02 visual studies, application screenshots, catalog/Knowledge/Agent files, the older separate worktree, and local dependencies.
- **Generated folders:** Automatic approval review rejected recursive removal of ignored `frontend/dist/` and `.pytest_cache/`. They remain local and untracked.
- **Verification:** Frontend lint/typecheck/build passed; unit tests 3 passed; Python regression 512 passed; `python -m compileall -q src tests` and `git diff --check` passed. Commit `a6e2f52` was pushed and fast-forwarded into `origin/integration/Ammar`; `main` was not changed.

### 2026-12-11 - AM-31 - Integrate Abdullah PR #13, then Khaled PR #17

- **Branch/PR state:** Refreshed GitHub and local refs. PR #13 targeted `integration/Ammar`, head `12ff15a`, and changed only Abdullah-owned `src/agent/FRONTEND_OUTPUT_HANDOFF.md`; it was merged first as `c967817`. PR #17 targeted `integration/Ammar`, head `88a14d1`, and changed Khaled-owned frontend feature files plus UI handoff/QA documentation and visual artifacts; it was merged next as `d7d8cce`.
- **Review:** PR #13's exact one-file diff matches the handoff already present on the target from local commit `1a874a1`; its GitHub state was reconciled by merging the PR. PR #17's 81-file diff had no merge-tree conflict, no backend/contracts/dependency/shared-shell changes, and no route registration. Its Advisor defaults to unavailable and validates an optional gateway response before display.
- **Verification:** Combined `integration/Ammar` at `d7d8cce`: `python -m pytest -q` - PASS (512); `python -m compileall -q src tests` - PASS; `git diff --check` - PASS. Exact PR #17 head: `npm ci` - PASS (0 vulnerabilities); `npm run typecheck` - PASS; `npm run lint` - PASS; `npm run test:unit` - PASS (14); `npm run build` - PASS. Local post-merge integration branch matches `origin/integration/Ammar` before this roadmap update.
- **Effect and remaining work:** Core, API contracts, and backend behavior did not change. The new feature screens are not yet mounted in shared routes. AM-09 remains IN PROGRESS for route/public-shell integration, advisor gateway agreement, Khaled/Abdullah/Mohammad screen coordination, and integrated keyboard/accessibility review. The PR's 720px reflow evidence is a proxy, not actual 200% browser zoom. No release to `main` is included.
- **Next:** Continue AM-09 later from the refreshed `integration/Ammar`; keep live Advisor disabled until the browser-safe gateway contract and backend route are agreed and implemented. AM-10 release audit remains pending.

### 2026-12-12 - AM-32 - Prepare Abdullah's shared frontend handoff

- **Branch/base:** Refreshed Git state and fetched successfully. Created `feat/ammar-s04-s05-s09-shared-contract` from clean `origin/integration/Ammar` at `2320161`. Mohammad's agreement to Ammar owning shared UI was confirmed by Ammar. No teammate branch or page files were changed.
- **Shared UI:** Added `@xyflow/react` 13.1.0, `dagre` 0.8.5, and `@types/dagre` 0.7.54. `useAppState()` now supports completed-course add/remove/replace actions, mutually exclusive completed/desired selection, an unknown-by-default academic record with user-entered context and separate exemptions, and selection/context/catalog revision freshness. Late results after an input change are ignored.
- **API/catalog:** The browser state submits canonical `completed_course_ids`/`desired_course_ids`; FastAPI also accepts the earlier `completed`/`desired` names as a compatibility bridge. Added nullable `name_en` to the catalog DTO and English-locale fallback to `name_ar`. Current repository catalog returns `name_en: null`; Khaled must provide reviewed English names before any values are shown.
- **Mobile/handoff:** AppShell has a responsive navigation drawer with Escape close, focus return, and keyboard focus containment. Updated `frontend/README.md` and `docs/frontend/00_MASTER_PLAN.md`. Abdullah still owns S04/S05/S09 components; route registration remains Ammar-owned and is not included.
- **Verification:** `npm run lint`, `npm run typecheck`, `npm run test:unit` (18 passed), `npm run build`, and `npm audit` (0 vulnerabilities) passed. `python -m pytest tests/test_web_api.py -q` passed (7); full `python -m pytest -q` passed (514); compileall and `git diff --check` passed. Browser screenshot and 200% zoom review were NOT RUN because the browser access host was unavailable.
- **Disposition:** At the time of this entry, AM-32 is committed as `7326302`, pushed, and open as PR #18 to `integration/Ammar`; not yet merged or released. Abdullah should sync only after review and integration. AM-09 remains IN PROGRESS; his feature screens, router connection, end-to-end flow, browser accessibility review, and Khaled's English data remain open.

### 2026-12-12 - AM-32 - Merge shared frontend handoff

- **Integration:** PR #18 was merged to `integration/Ammar` at `2d5336006ed8fe83095e30c44e2ae28574254632`; GitHub reports the PR closed and merged. The local integration branch was fast-forwarded to the verified remote merge commit. `main` was not changed.
- **Documentation:** Updated AM-32 and AM-09 status to reflect the integration. Abdullah can now sync his feature branch from `integration/Ammar`.
- **Verification:** `git fetch origin --prune` succeeded; remote integration points to `2d53360`; PR #18 reports `merged: true`. Existing exact-head feature tests are recorded above. No GitHub status checks were registered. Browser screenshots and 200% zoom review remain NOT RUN because the browser access host was unavailable.
- **Next:** Abdullah implements S04/S05/S09 page components and coordinates route hookup with Ammar. Continue AM-09 and complete the outstanding visual/accessibility review.

### 2026-12-12 - AM-33 - Coordinate Abdullah's shared routes

- **Starting point:** Refreshed `integration/Ammar` at `f795162`; working tree was clean. No Abdullah UI branch or open UI PR appeared in the fetched remote refs/open-PR search. S04/S05/S09 paths existed as placeholders.
- **Contract:** Added `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md` with the current route paths, shared state actions, component export proposal, accessibility/data constraints, and explicit decisions for Abdullah to confirm. The current `/workspace/completed` path is preferred over the older `/workspace/courses` proposal.
- **Router change:** S09's `/workspace/course/:courseId` remains directly addressable but is hidden from the primary navigation, matching the course-details drawer/deep-link intent. Actual S04/S05/S09 component imports wait for Abdullah's feature PR.
- **Verification:** Frontend lint, typecheck, unit tests (19 passed), build, and `git diff --check` passed after the route change. At that point browser screenshots and actual 200% zoom review were NOT RUN because the browser access host was unavailable; mobile review is now deferred by the project decision below.
- **Next:** Abdullah confirms the proposed contract and opens a feature-only PR. Ammar reviews its exact head, then imports and wires the page components and runs the integrated API journey/accessibility checks.

### 2026-12-12 - AM-34 - Defer mobile UI to the final stage

- **Decision:** Ammar requested desktop/tablet implementation first and mobile UI as the last project stage. Mobile screenshots and 200% zoom/reflow are not blockers for current feature PRs or starting the FastAPI screen connection.
- **Code:** Removed the mobile menu toggle, off-canvas drawer behavior, overlay, focus trap, and narrow-screen AppShell overrides from the current feature branch. Kept the desktop/tablet sidebar, keyboard navigation, RTL support, and S09 deep link behavior.
- **Documentation:** Updated the master plan, team checklist, Ammar lead guide, Abdullah route handoff, and frontend README. Added AM-35 as the final mobile stage.
- **Verification:** `npm run lint`, `npm run typecheck`, `npm run test:unit` (19 passed), and `npm run build` passed after the shell change; `git diff --check` passed. Mobile screenshot/zoom review is not required in this stage.
- **Next:** Finish desktop/tablet route integration and the FastAPI planner-to-results journey. Do AM-35 last.

### 2026-12-12 - AM-36 - Record After-MVP Figma design source

- **Branch:** Updated documentation on `integration/Ammar`, the user's default working branch. The fetched `origin/After-MVP-Suggested-Design` points to `209a86f`, same as `origin/main`, and was left unchanged.
- **Design handoff:** Added `docs/frontend/08_AFTER_MVP_DESIGN.md` with the supplied Figma link, screen coverage, design-only scope, mobile deferral, and sample-data limitations. Linked it from `docs/frontend/00_MASTER_PLAN.md`.
- **Verification:** Refreshed remote refs successfully; confirmed branch and clean starting tree; `git diff --check` is the documentation change gate. No application code or Figma frames were changed; no test suite was run.
- **Next:** Use the Figma frames as the design reference when planning After-MVP screens. Implement only after the agreed stage gates and explicit branch direction.

### 2026-12-12 - AM-37 - Merge Abdullah PR #19 and wire curriculum routes

- **Merge:** After Ammar's explicit authorization, merged PR #19 into `integration/Ammar` at `299564afffb9ac155561c2660ac494e9198964f4`. No merge to `main` was made.
- **Branch and code:** Created local branch `feat/ammar-pr19-router-integration` from the merge commit. Imported S04/S05/S09 into `App.tsx`, marked those route metadata entries non-placeholder while keeping S09 out of primary navigation, and added an app-level test for the shared S04 → S05 → S09 completion journey and direct detail route. Updated `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md`.
- **Verification:** `npm ci` passed with 0 vulnerabilities; focused app and feature integration tests passed (2 files, 6 tests); full frontend tests passed (9 files, 36 tests); lint, typecheck, build, npm audit, Python pytest (514), Python compileall, and `git diff --check` passed. Build reports a non-blocking chunk-size warning (662.91 kB JS). Local API health returned `ok`; catalog endpoint returned 61 courses. Browser visual smoke was NOT RUN because the browser access host was unavailable.
- **Status:** Router and handoff changes remain uncommitted and unpublished on the local feature branch. `integration/Ammar` now contains PRs #19 and #20; the feature route wiring remains separate. Next: review the local feature diff, then publish it only with explicit authorization; finish browser/accessibility checks when browser access is available.

### 2026-12-12 - AM-38 - Complete Khaled routes and Ammar's FE-AM-02 handoff

- **Branch:** `feat/ammar-am38-design-close` was created in an isolated worktree from `origin/integration/Ammar` at `299564a`; it remains local and uncommitted.
- **Changes:** Mounted Khaled's S01/S02/S08 pages, added a public shell for S01/S02, and updated the FE-AM-02 design handoff. Khaled-owned feature files were not changed; S08 remains unavailable without an agreed safe gateway.
- **Verification:** `npm ci` passed with 0 vulnerabilities; lint, typecheck, build, 38 frontend tests, and `git diff --check` passed. Integrated browser and actual keyboard/screen-reader/200% zoom review were not run.
- **Next:** Route wiring is still a later AM-09 integration step; don't treat this local branch as merged.

### 2026-12-12 - AM-39 - Review and merge Abdullah PR #20

- **Review:** PR #20 targeted `integration/Ammar` from exact base `299564a`, head `f913b9c`; 8 files, 92 additions, 17 deletions, all in Abdullah's curriculum feature/tests and handoff. No dependencies, shared contracts, API, or other owner files changed. No GitHub Actions runs/status checks were registered.
- **Verification:** Exact PR head passed `npm ci` (0 vulnerabilities), frontend lint, typecheck, build, frontend unit tests (40 across 9 files), `python -m pytest -q` (514), compileall, and `git diff --check`.
- **Merge:** After Ammar's explicit request, PR #20 merged to `integration/Ammar` as `6d63c7026f6e6b7224a9e463f7139a68e29537ed`. `origin/integration/Ammar` now points to this merge; `main` was not changed.
- **Local integration:** Fast-forwarded `integration/Ammar` from `2d49e11` to `6d63c70` after checking that its existing dirty files did not overlap PR #20. The roadmap, master-plan, After-MVP, and memory edits were preserved. `main` was not changed.
- **Remaining:** Abdullah's screens still need Ammar's route wiring; desktop/tablet browser accessibility and the FastAPI planner-to-results journey remain under AM-09.

### 2026-12-12 - AM-40 - Review Khaled's RG08 final handoff

- **Branch and PR:** Refreshed `origin/integration/Ammar` at `6d63c70`; PR #14 is closed and merged at `8a80d1b`, with exact head `009ac0e`. `origin/feat/khaled-final-rg08` is an ancestor of integration and has no unique file delta against it.
- **Review result:** K-1 is partial: the 61-record inventory and owner attestation are recorded, but group-level redistribution/student-facing permissions and independent rights-holder verification are not. The authorization register remains in restricted owner backups. K-2 is incomplete because independent human review was explicitly deferred; AI-assisted locator/topic triage does not satisfy the human review gate. K-3 is incomplete because the reused 160-case set is a regression set and the fresh 44-case set was not independently human-authored; status and anchor metrics are not answer-accuracy evidence. K-4 is partial: index/selector/dataset hashes, environment, and prior commands are documented, but exact embedding revision/full model digest and cross-machine reproducibility are missing. Full DeepSeek graph smoke remains unrun.
- **Current verification:** `rtk python -m pytest -q tests/test_rg08_retrieval_first_probe.py tests/test_rg08_api.py` — PASS (55); `rtk python -m pytest -q` — PASS (514); `rtk python -m compileall -q src tests` — PASS; `rtk git diff --check` — PASS.
- **Changes and team impact:** Updated only this Ammar-owned roadmap. No Khaled source/data, KnowledgeAPI, Agent, contracts, or frontend files changed. Current integration remains an internal engineering candidate; do not represent K-1–K-4 or student-facing release as complete.
- **Merge recommendation:** PR #14 is already merged into integration; no new merge is proposed. Do not promote RG08 evidence to student-facing use or `main` until the authorization and independent-review gates are satisfied.
- **Next:** Continue with the separately scoped connected-route integration; return to the Khaled acceptance blockers when authorized source-rights evidence and an independent reviewer/benchmark are available.

### 2026-12-12 - AM-41 - Connect current frontend routes

- **Branch/base:** Created `feat/ammar-connected-routes` from the refreshed `origin/integration/Ammar` at `6d63c70`. PR #19 and #20 were confirmed merged before route work began. Existing AM-37/AM-38 worktrees are based on `299564a` and were left unchanged.
- **Routes:** Mounted Khaled's Landing and Tutorial in a public shell, mounted the Advisor with its explicit unavailable/disabled-send state, and connected Abdullah's CourseTree, CompletedCourses, and CourseDetails pages. S09 stays off primary navigation; S06/S07 remain Mohammad-owned placeholders. Shared completed-course state flows from S04 to S05 and S09.
- **Files:** `frontend/src/app/App.tsx`, `frontend/src/app/router/routes.ts`, `frontend/src/app/App.test.tsx`, `frontend/src/components/layout/AppShell.tsx`, `frontend/src/components/layout/AppShell.module.css`, and this roadmap. No Abdullah/Khaled feature source or API contract was changed.
- **Verification:** Frontend lint PASS; typecheck PASS; unit tests PASS (41 across 9 files); production build PASS with a non-blocking 680.31 kB JS chunk-size warning; `rtk python -m pytest -q` PASS (514); compileall PASS; `git diff --check` PASS.
- **Limitations and team effect:** Advisor live messaging remains disabled without an approved safe gateway. Mohammad's S06/S07 pages are still placeholders. Integrated browser, keyboard/screen-reader, 200% zoom, and FastAPI planner-to-results checks remain NOT RUN. The route feature is local and unpublished; `integration/Ammar` and `main` were not changed.
- **Merge recommendation:** **DO NOT MERGE YET** until desktop/tablet browser accessibility review and the complete planner-to-results API journey are verified, and the S06/S07 destination behavior is coordinated with Mohammad. No PR is open.
- **Next:** Handle the separately requested DeepSeek graph smoke, then continue the remaining AM-09 end-to-end and accessibility gates.

### 2026-12-12 - AM-42 - Run live DeepSeek/KnowledgeAPI graph smoke

- **Branch and setup:** On `feat/ammar-connected-routes` at base `6d63c70`; refreshed remote state successfully. The local `.env` key was checked for presence only and never displayed. `RG08_INDEX` points to a file whose SHA-256 matches the evaluated pin. Local Ollama `qwen3:4b` was available after startup.
- **Live result:** English synthetic request `0114150` passed through DeepSeek, the Agent graph, and the exact KnowledgeAPI. KnowledgeAPI returned internal `evidence_review_pending`; the Agent projected fixed `blocked/review_required` output. The response had empty `checks` and `retrieved_evidence`, and no eligibility claim. Arabic fixture returned `request_understanding_status=needs_clarification`, did not resolve the course, and did not call KnowledgeAPI. It remained safe, but bilingual live graph acceptance is **NOT COMPLETE**.
- **Verification:** Focused Agent graph/adapter/integration tests — PASS (146); `rtk python -m compileall -q src/agent` — PASS. Existing full integration suite from AM-41 remains PASS (514). The DeepSeek key and user query outputs were not printed.
- **Side effect:** Starting Ollama for the local KnowledgeAPI check triggered its updater to download a pending installer; it was not installed. The Ollama process was stopped after the smoke. No repository secret, generated index, or source artifact was added.
- **Team impact:** Updated only this Ammar-owned roadmap. No `src/agent/**`, `src/knowledge/**`, contracts, data, or frontend files changed for the live smoke. Abdullah should review the Arabic request-understanding result; the public Advisor remains disabled.
- **Merge recommendation:** **DO NOT MERGE YET.** The connected routes remain local/unpublished, visual/accessibility and planner-to-results checks remain open, and the live Arabic graph path needs a coordinated fix and rerun.
- **Next:** Coordinate the Arabic request-understanding issue with Abdullah, rerun the bilingual live smoke after his change, then close the remaining K-1–K-3 evidence gates and AM-09 UI checks.

### 2026-12-12 - AM-43 - Finalize Ammar's FE-AM-02 design handoff

- **Branch:** Continued on `feat/ammar-connected-routes`, based on refreshed `origin/integration/Ammar` at `6d63c70`. The handoff worktree's existing route/code changes remain local and unpublished.
- **Changes:** Updated `docs/frontend/06_FE_AM_02_DESIGN_HANDOFF.md` to record FE-AM-02 completion at Ammar's request, settle S05/S06 route labels and Arabic status display wording, capture the S01/S02/S08 route/gateway requirements, and list the integration gates that remain. Corrected the title from draft to completed package. No teammate-owned feature files changed.
- **Verification:** `rtk git diff --check` — PASS. Documentation-only change; no tests were run for AM-43. Earlier AM-41/AM-42 test evidence is recorded in their entries.
- **Status:** Ammar's FE-AM-02 design package is complete. This does not complete AM-09: Mohammad's S06/S07 screens, the FastAPI planner-to-results journey, integrated browser accessibility review, and live Advisor gateway remain open. Khaled's RG08 K-1–K-4 acceptance gaps also remain open.
- **Merge recommendation:** **DO NOT MERGE YET.** The connected-route branch remains local/unpublished and AM-09 integration gates are still open; no PR or merge is proposed here.
- **Next:** Continue one remaining AM-09 gate at a time, starting with the FastAPI planner-to-results journey and coordination for Mohammad's S06/S07 destinations.

### 2026-12-12 - AM-44 - Publish connected routes to Ammar integration

- **Authorization and branch:** Ammar explicitly requested pushing the reviewed changes to `integration/Ammar`. Refreshed `origin/integration/Ammar` at `6d63c70`, verified the feature branch had no committed divergence, and kept `main` untouched.
- **Publication:** Committed the 11-file route, design, memory, and roadmap change set as `9a85ddec9a2304b57447fcbe6785544954b5f1b2`; pushed it as a fast-forward to `origin/integration/Ammar`. Fast-forwarded the local `integration/Ammar` branch to the same commit. No teammate-owned feature source, contracts, dependencies, or Agent/Knowledge source changed.
- **Verification:** Frontend lint PASS; typecheck PASS; unit tests PASS (41 across 9 files); production build PASS with a non-blocking 680.31 kB chunk-size warning; `rtk python -m pytest -q` PASS (514); compileall PASS; `rtk git diff --check` PASS. GitHub Actions returned no push workflow runs for this commit.
- **Effect and remaining gates:** S01/S02/S04/S05/S08/S09 routes now exist on integration; S06/S07 remain placeholders and Advisor sending remains disabled. Planner-to-results API flow, integrated desktop/tablet browser accessibility review, Arabic live graph behavior, and Khaled's RG08 evidence gates remain open. This is not a release to `main`.
- **Merge recommendation:** No further merge is proposed. Keep AM-09 and AM-10 open until their integration and release gates are verified.
- **Next:** Continue AM-09 with the FastAPI planner-to-results journey and coordination for Mohammad's S06/S07 screens.

### 2026-12-12 - AM-45 - Connect Advisor API, gateway, and runtime

- **Branch:** Created `feat/ammar-advisor-api` from clean `integration/Ammar` at `1a9c100` after refreshing origin. AM-45 was later committed and published under AM-46.
- **Change and reason:** Added a safe Agent HTTP boundary, a browser gateway, bounded in-memory conversation IDs, and configuration readiness so S08 can send questions. With Abdullah's approval, a narrow Arabic syllabus phrase now routes through the deterministic Matcher before KnowledgeAPI, avoiding model classification drift for that explicit form.
- **Verification:** Focused Python tests 112 passed; full Python tests 519 passed; frontend tests 42 passed; lint, typecheck, build, Python compileall, and diff check passed. Live Uvicorn returned 61 courses, configured readiness, and an Arabic Advisor `200/review` response. A live English request returned the fixed content review response. A synthetic negative final-semester question exposed an Agent grounding error (`yes`); after the fix, a live Agent and HTTP rerun used `no` and returned Core `ineligible`. The HTTP boundary also suppresses positive conversational claims pending broader grounding review. No RG08 evidence was sent to the browser. The build still reports a non-blocking chunk-size warning.
- **Effect and limits:** Core and Knowledge source, shared contracts, and dependencies were not changed. RG08 content release still needs Khaled's K-1 through K-4 acceptance; broader Arabic request phrasings and browser accessibility remain to review. The feature was published to `integration/Ammar` under AM-46.
- **Merge recommendation:** Integration publication was approved by Ammar under AM-46. **DO NOT MERGE YET** into `main` while AM-09 and the RG08 evidence gates remain open.
- **Next:** Review the AM-45 diff with Abdullah, then complete Mohammad's S06/S07 planner-to-results journey and integrated UI checks.

### 2026-12-12 - AM-46 - Publish Advisor integration

- **Authorization and branch:** Ammar requested the push to `integration/Ammar`. Refreshed origin; local feature head and remote integration shared base `1a9c100`. No open PR targeted `integration/Ammar` at publication time.
- **Review and verification:** Reviewed the 17-file staged diff, including Abdullah-approved Agent routing and grounding changes. No dependency or shared-contract changes, RG08 source/data edits, `.env`, or key pattern were staged. Python pytest passed 519; frontend tests passed 42; lint, typecheck, build, compileall, and diff check passed. The build retains a non-blocking chunk-size warning.
- **Publication:** Committed the feature as `1f8e6d1` and pushed it fast-forward to `origin/integration/Ammar`. `main` was not changed. The documentation record is a follow-up commit on the same integration branch.
- **Team effect and next:** S08 now sends through the local Agent API, while Core remains the eligibility authority. Abdullah should review the Agent diff and broader language grounding; Khaled's RG08 K-1 through K-4 content gates and Mohammad's S06/S07 journey remain open. **DO NOT MERGE YET** to `main`.

### 2026-12-12 - AM-47 - Review PR #21 release gate

- **Branch comparison:** Refreshed `origin`. Local `integration/Ammar`, `origin/integration/Ammar`, and PR #21 head `feat/UI-and-documentation-Mohamed` all resolve to `159b723b5e022bef4e381d4c9a8005ed2147743b`. PR #21 targets `main` at `209a86f`; its 214-file diff is the full integration-to-main promotion. The PR is open and mergeable, but has no reviews, workflow runs, or status checks. Its verification/ownership template remains unchecked.
- **Review and verification:** The route table shows eight implemented screens and two placeholders (S06/S07). Exact current head passed Python pytest (519), frontend unit tests (42), lint, typecheck, production build, Python compileall, `npm audit` (0 vulnerabilities), and `git diff --check`. Production build reports a non-blocking 680.99 kB JavaScript chunk warning. Existing ownership handoffs and prior PR reviews remain individually recorded above; this review did not change teammate source.
- **Team progress metric:** Screen implementation only: Ammar 2/2 (100%), Khaled 3/3 (100%), Abdullah 3/3 (100%), Mohammad 0/2 (0%), total 8/10 (80%). Separately, Khaled's RG08 K-1–K-4 are 0/4 fully accepted (K-1 and K-4 partial); Abdullah's Arabic live-graph acceptance, planner-to-results, and integrated accessibility remain open.
- **Disposition:** **DO NOT MERGE YET** to `main`. AM-09 and AM-10 remain open; specifically, S06/S07, the complete FastAPI planner-to-results journey, desktop/tablet keyboard/screen-reader/zoom acceptance, and RG08 source-rights/independent-review/benchmark/provenance gates are unfinished. No merge, push, or edit to `main` was made.
- **Next:** Coordinate Mohammad's S06/S07 implementation and complete the planner-to-results/accessibility gates; Khaled and authorized reviewers must close K-1–K-4 before the AM-10 release audit.

### 2026-12-12 - AM-48 - Confirm PR #21 is already on Ammar integration

- Refreshed `origin` and confirmed the PR #21 head, `origin/integration/Ammar`, and local `integration/Ammar` all point to `159b723b5e022bef4e381d4c9a8005ed2147743b`. The ahead/behind count is `0/0`; the PR-head-to-integration diff is empty.
- No merge operation was needed to integrate PR #21's changes into Ammar integration. The PR remains open against `main`; no ref or PR metadata was changed.

### 2026-12-12 - AM-49 - Redesign shared top navigation

- **Branch and baseline:** Refreshed origin and created `feat/ammar-top-navigation` from clean `origin/integration/Ammar` at `88a5f6c`. No open PR targeted integration. PR #21 still targets `main` and did not contain Mohammad's Planner/Results screens. Baseline frontend lint/typecheck/build, 42 tests, Python 519 tests and compileall passed. The running API returned 61 catalog courses.
- **Change and reason:** Replaced the 248/220px rail and separate 72px bar with a 64/60px sticky shared header, Planning/More disclosures, mobile navigation, exact EN/AR route states, and a wide workspace variant. Removed the 1024px document minimum and corrected Ammar-owned Overview mobile overflow. S06/S07 remain honest placeholders with localized copy and no developer IDs. No backend, Core, Agent, Knowledge, academic data, provider, contract, or teammate feature code changed.
- **Input → processing → output:** A route and locale choose one set of labels and links; React Router changes the page without remounting shared state; the API still supplies the real catalog and Core results. The browser keeps the same course selection while navigating or changing language.
- **Verification:** Frontend lint/typecheck/build PASS; 49/49 frontend tests PASS; 519/519 Python tests PASS; compileall PASS. Headless Edge measured 82 EN/AR viewport/route/interaction cases with zero document overflow or interaction failures. At 1440px, Overview inner content increased 1081→1224px; Course tree increased 1081→1329px. Sticky, Escape/focus, Enter/Tab, reduced motion, public/mobile menus, locale/back/forward and state preservation passed. Live FastAPI health/catalog, synthetic Core `needs_review`, safe Advisor `review`, and reset 204 passed. Before/after screenshots and measurements are in `frontend/artifacts/screenshots/navigation/`; details are in `docs/frontend/TOP_NAVIGATION_REDESIGN.md`. The build retains a non-blocking 684.29 kB chunk warning.
- **Effect and limits:** Shared navigation now reaches all destinations, but S06/S07 still lack Mohammad's planner/results functionality. Native 200% browser zoom and screen-reader interpretation are unverified because the Windows browser access host blocked Computer Use; 720px reflow passed as a proxy. Khaled's RG08 content gates remain separate. PR #22 was later merged to integration under AM-50; these acceptance checks remain open.
- **Publication:** Commit `eabf056` was pushed to `origin/feat/ammar-top-navigation`. PR #22 was opened from that branch to `integration/Ammar` with the measured evidence and blockers, then merged under AM-50. `main` was not changed.
- **Next:** Coordinate Mohammad's S06/S07 and complete the planner-to-results and native accessibility gates before the release review.

### 2026-12-12 - AM-50 - Merge top navigation PR #22 into Ammar integration

- **Authorization and comparison:** Ammar explicitly requested this merge. Refreshed `origin`; PR #22 remained mergeable at head `3f3339967d2d8e827edb94fe6874246d593abca5` against `origin/integration/Ammar` at `88a5f6c937a6dfd5743c7292444fd1cdbe489b2e`. The head was based directly on the target. PR #21 targets `main` and did not overlap this integration merge. The working tree and PR diff check were clean; no shared contracts, dependencies, backend, academic data, or teammate feature source changed. An independent diff and screenshot spot-check found no navigation-specific blocker. PR #22 had no GitHub workflow runs, status checks, or review comments.
- **Verification and merge:** At the exact feature head, frontend lint, typecheck, all 49 unit tests, and build passed; Python pytest passed 519, compileall passed, and `git diff --check` passed. GitHub reported PR #22 merged into `integration/Ammar` at `62885b8cf011f489d0aaba855a417c5bba1ad3bb`. A fresh fetch confirmed local and remote integration at that SHA. Post-merge navigation tests passed 7/7 and Python pytest passed 519/519. `origin/main` remained `209a86f`.
- **Effect and limits:** The top navigation is now available to teammates on `integration/Ammar`, with existing routes, shared state, catalog, Advisor, and deterministic Core preserved. Native 200% zoom and screen-reader interpretation are unverified; S06/S07 and the complete planner-to-results flow remain open. This is an integration merge, not full design-pack or release acceptance. **DO NOT MERGE YET** into `main` while AM-09, AM-10, and RG08 content gates remain open.
- **Next:** Teammates should sync from `origin/integration/Ammar`. Coordinate Mohammad's S06/S07 and complete native accessibility and planner-to-results checks before release review.

### 2026-12-13 - AM-09 - Implement Ammar's Planner and Results takeover

- **Branch and comparison:** Refreshed `origin`. Created `feat/ammar-planner-results-integration` from clean `integration/Ammar` at `9cd6991`; `origin/main` remains `209a86f`. PR #26 is merged. PR #25 remains open/Draft at `4ba4abd` and does not overlap S06/S07 code, but edits this roadmap. PR #21 still targets `main` from stale `159b723`.
- **Change and reason:** Replaced S06/S07 placeholders with a catalog-backed planner and Core-backed results. Students choose seven-digit course IDs, optionally provide passed hours, final-semester status, per-course approvals, placement scores, and documented exemptions, then submit the shared eligibility request. Results display only the Core's four statuses, reasons, unmet conditions, missing prerequisites, and alternatives. A response-shape check rejects incomplete or mismatched results; a changed plan or failed retry removes prior results. Updated frontend ownership documents after Ammar took over Mohammad's screens.
- **Input → processing → output:** Browser selections and optional self-reported facts → `/api/v1/eligibility/check` → deterministic Core result → S07 cards. No Agent or RAG output sets eligibility.
- **Verification:** Frontend focused planner/results tests 3 passed; full frontend suite 64 passed; typecheck PASS; lint PASS; production build PASS with an existing large-chunk warning. Full Python pytest with Python 3.12 and both requirement files: 528 passed, 15 skipped (PR #25 dependent). Live localhost request through Vite proxy returned HTTP 200 and Core `needs_review` for synthetic `0420101` with unknown final-semester status. Headless Edge desktop 1440px and tablet 768px screenshots of the live Planner showed no visible clipping. `git diff --check` PASS. Native interactive browser/screen-reader/200% zoom review is NOT RUN; the in-app browser tool failed to initialize.
- **Effect and limits:** Only Ammar's shared frontend/router/state, new S06/S07 files, shared tests, and coordinated docs changed. No teammate Agent/Knowledge source or Core logic changed. English names still fall back to Arabic until PR #25 is integrated. Source display remains gated. This feature branch has no commit, push, or PR yet.
- **Merge recommendation:** **DO NOT MERGE YET** into `main`. Complete interactive accessibility and joint PR #25 integration checks, then review the exact diff and obtain Ammar's merge approval. Do not merge stale PR #21 as a substitute.
- **Next:** Finish AM-09 interactive Arabic/keyboard/zoom checks, then coordinate the Citation and Course Context contract and run final Agent/RAG/API/UI tests after Khaled and Abdullah complete their gates.

### 2026-12-13 - AM-09 - Merge Planner and Results PR #27 into Ammar integration

- **Authorization and comparison:** Ammar explicitly requested this integration merge. Refreshed `origin`; PR #27 head `0f5df51` was one commit ahead of target `9cd6991`, mergeable, and had no Core, Agent, Knowledge, dependency, or backend-contract edits. PR #25 remains Draft; its only file overlap is this roadmap. GitHub reported no CI status checks or workflow runs for PR #27.
- **Verification and merge:** Reviewed the 15-file PR diff and ran frontend 64/64 tests, typecheck, lint, build, Python 528 passed/15 skipped, and staged diff check before merging. GitHub merged PR #27 at `985da040c8b659716d046b3727817fa0cc02b24b`. Fast-forwarded the local `integration/Ammar` branch and confirmed it matches `origin/integration/Ammar` (0/0 ahead/behind). Post-merge frontend tests passed 64/64 and Python tests passed 528 with 15 skips.
- **Effect and limits:** S06/S07 now use the deterministic Core API on Ammar integration. This is not a `main` release; PR #25 source approval and final interactive Arabic, keyboard, screen-reader, 200% zoom, and joint integration checks remain open. **DO NOT MERGE YET** into `main`.
- **Next:** Finish AM-09 accessibility review and coordinate the citation/course-context contract and PR #25 source gates before the final release review.

### 2026-12-14 - AM-51 - Carry English-title provenance and review Advisor/source contracts

- **Branch and baseline:** Started on clean `integration/Ammar` at `0760c61`, matching `origin/integration/Ammar`. Refreshed `origin` and confirmed PR #25 is open Draft at `1df6d2f`, based on `0760c61`, and changes 24 files. PR #26 is merged into integration at `9cd6991`. PR #25 has no GitHub Actions runs or commit status checks.
- **Review:** Verified PR #25 no longer changes `AMMAR_CODEX_ROADMAP.md`; the malformed-claim and roadmap findings are marked fixed in the PR description. The English-title classification finding remains open on the PR branch because its catalog loader discards the validated classification. Independently checked the draft sidecar against its review matrix: 61 rows each, 61 unique IDs, all four classifications, zero tuple mismatches. Source and version inconsistencies and approval gates remain unresolved.
- **Change:** Added `EnglishNameClassification` and optional display metadata to the shared Course contract. The Core catalog loader returns names and classifications only as an atomic, complete, validated mapping; missing or malformed sidecars preserve Arabic-only catalog output. The Catalog API exposes both fields together and suppresses both when either is invalid. Eligibility processing does not use the display metadata.
- **Advisor contract decision:** Adopted the request shape with optional/null single-course context validated against seven ASCII digits and Catalog membership, scoped to one Agent invocation. Adopted the optional approved-source response bundle with exact allowlisted citation fields, matching course IDs, 1-10 citations, and all three server-verified approvals. The live API/gateway remain unchanged and continue returning fixed safe review/unavailable output. Student-facing citations stay disabled until the exact evidence version, source rights, independent academic review, release decision, and UI/gateway agreement pass.
- **Verification:** `rtk python -m pytest tests/test_web_api.py -q` — PASS (14). `rtk python -m pytest -q -rs` — PASS (532 passed, 15 skipped; all skips are PR #25-dependent Agent tests because `src.knowledge.rg08_evidence_validation` is absent on integration). `rtk python -m compileall -q src tests` — PASS. `rtk git diff --check` — PASS. The draft PR reports Python 601 passed/0 skipped, frontend 69 passed, typecheck/lint/build/dependency checks passed; those PR-branch results were not rerun on this integration tree.
- **Effect and limits:** Catalog consumers receive paired English label provenance when a complete sidecar is present; bad sidecar data cannot create partial English output or affect Core statuses. No Knowledge, Agent, source data, or frontend owner files were changed. Frontend display of the classification and Course Context/citation transport wiring still require coordinated API/UI implementation. The source-integrity report still records six hash conflicts, four incomplete legacy records, and the stale `0420134` metadata fingerprint; source-use rights and independent review remain pending.
- **Publication and merge recommendation:** Ammar requested changes directly on the existing integration branch; no branch or extra Desktop folder was created. Pushed implementation commit `d6972e0` fast-forward from `0760c61` to `origin/integration/Ammar`; `origin/main` remains `209a86f`. After that push, GitHub compared PR #25 at `1df6d2f` as 7 commits ahead/1 behind the `d6972e0` target and reported `mergeable: false`; the PR body still carries its older 0-behind text. The shared-file changes now overlap `src/contracts.py`, `src/core/catalog.py`, and `tests/test_web_api.py`, so Khaled must sync the branch before re-review. PR #25 remains Draft and **DO NOT MERGE YET**; no merge to `main` is authorized.
- **Next:** Complete UI-owner agreement for Catalog title provenance and wire the approved Advisor request/response shapes only after API, Agent, and UI consumers are synchronized; then run the final joint integration checks. Keep sources and answers disabled pending the evidence and release gates.

### 2026-12-14 - AM-52 - Merge PR #29 and wire the Advisor context contract

- **Branch and review:** Refreshed `origin` on `integration/Ammar`. PR #29 targets this branch and changes only Abdullah's `src/agent/AM51_INTEGRATION_HANDOFF.md`; its API description matches the current request/response shape and keeps proposed fields distinct. The target had not changed that file since the merge base. A local merge-tree check found no conflicts. Merged PR #29 through GitHub at `4e5c8109271e331313c45ced5fb08caf89d4f05b` and fast-forwarded the existing integration branch. No new branch or Desktop folder was created.
- **Contract and implementation:** Approved the single-course `course_context` request shape. Added a strict nested model, Catalog and seven-ASCII-digit validation, per-invocation graph mapping, and safe bilingual clarification before graph execution for malformed or unknown IDs. Omitted and null context preserve current behavior. Added the exact optional `approved_sources` bundle/citation schema, strict fields, matching course IDs, bounded page/excerpt metadata, and credential-free HTTPS URL checks. The runtime does not construct or emit this bundle; null is omitted, so unapproved sources and drafts remain hidden. No frontend gateway/UI or Agent-owned files changed.
- **Input -> processing -> output:** Student question plus optional course ID -> request schema and current Catalog validation -> ephemeral Agent hint for that invocation only -> existing safe review/clarification response. The typed citation bundle is accepted by the response contract only when deliberately constructed; no current runtime path constructs it.
- **Verification:** Focused API suite: 16 passed. Full `rtk python -m pytest -q -rs`: 534 passed, 15 skipped. All skips are PR #25-dependent Agent tests because `src.knowledge.rg08_evidence_validation` is not present on integration. `rtk python -m compileall -q src tests` and `rtk git diff --check` passed. Frontend checks were not run because frontend files and the gateway were unchanged.
- **PR #25 / limitations:** Fresh GitHub metadata shows PR #25 remains open Draft at `1df6d2f`, targets `integration/Ammar`, is seven commits ahead and four behind at the pre-AM-52 comparison, and GitHub reports it non-mergeable. It overlaps `src/contracts.py`, `src/core/catalog.py`, and `tests/test_web_api.py`; the branch must sync and rerun checks. Six hash conflicts, four legacy records, stale `0420134` fingerprint, source-use rights, independent academic review, and held-out evaluation remain blockers. PR #29 is merged; this does not approve source content or enable student-facing citations.
- **Publication and disposition:** AM-52 was completed directly on the existing `integration/Ammar` branch; no new branch or Desktop folder was used. `origin/main` remains `209a86f`. **DO NOT MERGE PR #25 or promote integration to `main` yet.**
- **Next:** Khaled syncs PR #25 with integration and reruns his full suite. Then coordinate UI gateway/S04 enablement and bilingual DeepSeek/Agent/KnowledgeAPI testing after the source and release gates are provided.

### 2026-12-14 - AM-53 - Merge PR #25 into Ammar integration

- **Branch and review:** Refreshed `origin`; PR #25 head `1df6d2fb0a8754e193dddb5bd8b49a0406079442` targets `integration/Ammar` and contains 24 files across Khaled's Knowledge/catalog data, tests, docs, and the disconnected S08 source component. PR #29 was already merged at `4e5c810`. GitHub reported PR #25 non-mergeable, and a local merge-tree showed conflicts only in `src/contracts.py`, `src/core/catalog.py`, and `tests/test_web_api.py`.
- **Conflict resolution and integration:** Merged PR #25 into the existing `integration/Ammar` worktree. Preserved Ammar's stricter `name_en` plus `name_en_classification` atomic loader and shared contract. Combined the real 61-row catalog/provenance checks from PR #25 with the existing malformed-sidecar and Advisor-context tests. No teammate branch was rewritten; no new branch or Desktop folder was created.
- **Safety and release status:** The new Evidence, Semantic, and Release Preparation modules keep technical evidence, model support, academic approval, public source-use authorization, and release approval as separate gates. The `ApprovedSources` view remains disconnected; the API never publishes candidate evidence or prepared drafts. Six source-hash conflicts, four legacy records, stale `0420134` fingerprint, public redistribution approval, independent academic review, and held-out evaluation remain unresolved. This merge is to integration only, not `main` or student enablement.
- **Verification:** `rtk python -m pytest -q -rs` — PASS (607 passed, 0 skipped). `rtk npm --prefix frontend run test:unit` — PASS (69). `rtk npm --prefix frontend run lint` and `typecheck` — PASS. `rtk npm --prefix frontend run build` — PASS with existing large-bundle warning. `rtk python -m compileall -q src tests` and Git whitespace checks — PASS. `rtk python -m pip check` reports environment conflicts in unrelated installed packages (`protobuf`, `pytest`, `pillow`); this PR changes no dependency files.
- **Next:** Obtain authorized source/academic approvals and run the final bilingual DeepSeek/Agent/KnowledgeAPI/UI smoke. Keep citations disabled and do not promote the integration branch to `main` yet.

### 2026-12-14 - AM-54 - Merge PR #30 into Ammar integration

- **Branch and review:** Refreshed `origin`; PR #30 targeted `integration/Ammar` at `730151e` from exact head `7e93cb0`, one commit ahead with no conflict. Reviewed all nine changed files: evidence validation, the reviewer-controlled private held-out workflow, bound citation projection, the integrity report, tests, and handoff docs. No review threads, submitted reviews, GitHub status checks, or Actions runs were present.
- **Merge and files:** Ammar explicitly requested direct integration. GitHub merged PR #30 as `e6674c3`; the existing local `integration/Ammar` branch fast-forwarded to the remote. Files: `data/knowledge/RG08_API_HANDOFF.md`, `data/knowledge/review/rg08_source_integrity_summary.json`, `docs/AM51_RG08_TASK03_COMPLETION.md`, `src/knowledge/rg08_evidence_validation.py`, `src/knowledge/rg08_heldout.py`, `src/knowledge/rg08_release_preparation.py`, `src/knowledge/rg08_source_verification.py`, `tests/test_rg08_evidence_validation.py`, and `tests/test_rg08_heldout.py`. No new branch or Desktop folder was created.
- **Verification:** `rtk python -m pytest -q -rs` — PASS (613 passed, 0 skipped); `rtk python -m compileall -q src tests` — PASS; `rtk git diff --check` — PASS. The PR reports frontend 69 passed and typecheck/lint/build/dependency checks passed; these were not rerun because PR #30 changes no frontend or dependency files. GitHub had no CI checks to verify.
- **Effect and limits:** The `0420134` metadata pin now accepts equivalent LF/CRLF encodings while the regression rejects content drift. Khaled's report records 61/61 PDFs and 486/486 evidence associations checked, with 133 technically verified chunks and 353 blocked. Six PDF hash discrepancies and four incomplete legacy records remain unresolved; no public source is approved. Independent academic/source-use/release decisions and the private held-out reviewer evaluation remain pending. Answers and citations stay disabled; live Advisor/Gateway/S04 acceptance remains for the joint test. `origin/main` remains unchanged; this is integration only.
- **Next:** Run the 24 bilingual joint scenarios after Gateway/S04 and live Advisor configuration are available, complete the authorized source/academic and held-out review, and keep student publication and `main` promotion gated until those checks pass.

### 2026-12-14 - AM-55 - Add Ammar's release-gated Advisor Gateway receiver

- **Baseline and ownership:** Refreshed `origin`; started from clean `integration/Ammar` at `c6d91ee`, with `origin/main` unchanged at `209a86f`. GitHub returned no open PRs. Ammar owns `App.tsx`, the API client, and Gateway adapter. S04 is Abdullah-owned and S08 is Khaled-owned, so neither feature folder was edited.
- **Change:** Added an Advisor route readiness check. The browser only mounts the live Gateway when the backend reports `status: configured` and `content_release: approved`; the current runtime reports `review_pending`, keeping student messaging disabled. Added a strict Router-state receiver for `{ course_context: { course_id } }`; only an exact seven-digit string is forwarded on each request, and the API still validates Catalog membership. Documented the S04 caller shape in `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md`.
- **Files:** `frontend/src/app/App.tsx`, `frontend/src/app/App.test.tsx`, `frontend/src/lib/apiClient.ts`, `frontend/src/lib/advisorGateway.ts`, `frontend/src/lib/advisorGateway.test.ts`, and `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md`.
- **Verification:** `rtk npm --prefix frontend run test:unit` — PASS (73 tests); `rtk npm --prefix frontend run lint` — PASS; `rtk npm --prefix frontend run typecheck` — PASS; `rtk npm --prefix frontend run build` — PASS with the existing >500 kB chunk warning; `rtk git diff --check` — PASS. No Python files changed.
- **Publication and limits:** Pushed directly to the existing `integration/Ammar` branch as `c06d049`; no new branch or Desktop folder. The backend still reports `review_pending`, so the answer and source interface remains closed. The Gateway returns only text; Khaled must coordinate citation rendering before any release state is approved. Abdullah still needs to add the S04 navigation action and confirm it uses the documented state. Source-use rights, independent academic review, six hash discrepancies, four legacy records, and held-out reviewer evaluation remain open; `main` was not changed.
- **Next:** Abdullah adds the explicit S04 course-to-Advisor navigation; Khaled completes S08 citation display/approval coordination; then Ammar leads the bilingual live integration check without enabling student publication before source/release approval.

### 2026-12-15 - AM-56 - Connect approved citation display to S08

- **Branch and related PR:** Refreshed `origin`; active branch `integration/Ammar` was clean at `41b10e4` before this task and matched its remote. PR #31 targets `integration/Ammar` and was opened against that base; it is open Draft at `a226e888579cb756956278450a32e754794ad76a`. Its three-file CourseTree diff is separate from this S08 change. PR #31 has no review yet and remains unmerged.
- **Change:** The Advisor Gateway now carries the optional `approved_sources` field to S08 while dropping unrelated response fields. S08 validates the exact approval bundle before display, rejects invalid citations as part of the answer, and checks that citations match the selected S04 course. Null bundles remain citation-free. The readiness gate remains unchanged.
- **Files:** `frontend/src/app/App.tsx`, `frontend/src/features/advisor/Advisor.tsx`, `frontend/src/features/advisor/Advisor.test.tsx`, `frontend/src/features/advisor/ApprovedSources.tsx`, `frontend/src/features/advisor/sourceBundle.ts`, `frontend/src/lib/advisorGateway.ts`, `frontend/src/lib/advisorGateway.test.ts`, `docs/INTEGRATION_GATE_CHECKLIST.md`, `.codex/memory/IMPLEMENTATION_STATUS.md`, `.codex/memory/KNOWN_ISSUES.md`, and this roadmap.
- **Verification:** Focused Advisor/source tests: 18 passed. Full Python: 613 passed. Full frontend: 78 passed. Frontend lint, typecheck, build, compileall, and `git diff --check` passed. Build reports the existing >500 kB bundle warning.
- **Live smoke:** Local readiness returned `200` with catalog and DeepSeek configured, index verified, and `content_release: review_pending`. One synthetic English and one synthetic Arabic Advisor API request each returned `200/review` with only `conversation_id`, `kind`, and `text`; no citation bundle or evidence fields were returned. No credentials or response text were printed.
- **Limits:** The API runtime does not currently populate `approved_sources`, so no student citation can render. The shared 24-scenario pack was not found in the repository and was not run. PR #31 remains Draft pending its owner confirmation and shared acceptance; source-use authorization, independent academic review, held-out evaluation, and release approval remain open. No student-facing output was enabled.
- **Publication:** S08 changes and this status update are published on the existing `integration/Ammar` branch after final checks; no new branch or project folder was created.
- **Next:** Abdullah completes the bilingual joint scenarios, secures the requested UI-owner confirmation, and moves PR #31 through final review. Then retest S04 → Gateway → API → DeepSeek → LangGraph → KnowledgeAPI → S08; keep release gated until the API citation projection and all source/academic approvals are complete.

### 2026-12-15 - AM-57 - Re-review PR #31 after Abdullah's synchronization

- **Branch and PR:** Refreshed `origin`; active `integration/Ammar` was clean at `e486027` and matched its remote. PR #31 targets `integration/Ammar` at `e486027`, head `bd782bdca6cda565e459f60d961d87a34b6f8897`, 2 commits ahead / 0 behind. The diff contains only `CourseTree.tsx`, `CourseTree.module.css`, and `CourseTree.test.tsx`; no overlap with the S08 citation integration was found.
- **Review:** The S04 link sends only the explicitly selected seven-digit course ID in route state. The PR leaves Advisor readiness/release gating to the existing route. No code-level blocker was found in this preliminary review. UI ownership confirmation and the bilingual 24-scenario joint test are still pending; PR is Draft, has no submitted reviews/comments, and GitHub reports no status checks. **DO NOT MERGE YET.**
- **Verification:** On the exact PR head, focused CourseTree frontend tests passed (23/23), TypeScript typecheck passed, and `git diff --check` passed. This did not run the joint live RAG test or the full application suite.
- **Files changed for this task:** This roadmap and `docs/INTEGRATION_GATE_CHECKLIST.md` only; no product code or teammate branch was changed.
- **Next:** Complete the UI-owner confirmation and bilingual joint scenarios, then review the final PR head. API citation projection remains blocked until the trusted source mapping and release/academic/source-use approval records exist.
- **Follow-up after publishing this status:** Integration advanced to docs-only commit `a573a53`; the refreshed GitHub compare now reports PR #31 as 2 ahead / 1 behind and PR metadata as `mergeable: false`. Local `git merge-tree` produced a conflict-free tree. Keep PR #31 unmerged; Abdullah should sync his branch before final review.

### 2026-12-15 - AM-59 - Run the authorized local AM-51 acceptance API checks

- **Workspace and version:** Refreshed origin. The active workspace branch was `feat/ammar-animated-landing-user-guide` at the same Integration base `0a38a8a`, with unrelated uncommitted UI/artifact changes. It was not switched or edited. The ZIP's combined-test tree `60263fc27fd1d5c11af6e491660097048aa42c88` exactly matched PR #31 head `bd782bdca6cda565e459f60d961d87a34b6f8897`; the API files are unchanged in that PR.
- **Authorization and runtime:** Ammar confirmed use of the already-present pinned index without transfer. Index and selector hashes matched the documented pins; local readiness was configured/catalog available/DeepSeek configured/Knowledge verified with `content_release: review_pending`; sentence-transformers 5.7.0 and Ollama qwen3:4b were present. The loopback server was stopped after the run. No keys, questions, answers, excerpts, evidence, or conversation IDs were written to output.
- **Verification:** Focused Python regression passed (197/197). The API run sent 23 requests for J01-J18; it observed 7 Knowledge calls, 15 technically verified candidates, and 2 calls ending `no_supported_evidence`. All configured replies were review/clarification with only `conversation_id`, `kind`, and `text`; malformed numeric J08 returned the expected 422 detail. J12/J13/J14 were repeated diagnostically to verify conversation-ID relationships; J14's Knowledge-call outcome varied, so it fails acceptance.
- **Disposition:** 14 PASS, 10 FAIL, 0 BLOCKED, 0 NOT RUN. FAIL: J01, J02, J05, J06, J11, J12, J13, J14, J18, J23. J15-J17 returned the expected clarification for missing facts; direct eligibility API matched deterministic Core for synthetic inputs, and direct Knowledge probes returned `core_only` with zero evidence. J19-J22 passed in the focused Python suite. J24 PASS is Khaled's exact-tree browser report, not independently rerun during this task.
- **J02:** The exact broad Arabic input still returns `no_supported_evidence` with zero candidates. The narrower Arabic and English controls have candidates. Keep the input and active selector/index unchanged; evaluate a separately versioned selector candidate with approved criteria and negative controls.
- **Limits and release:** The API route replies safely, but the Agent's expected routing remains inconsistent for J01/J05/J06/J11/J12/J13/J18. Public answers and citations remain disabled; source-use, independent academic, held-out, and release approvals remain pending. No product code or local user change was edited.

### 2026-12-15 - AM-61 - Close Mohammad's PR and refresh Abdullah's PR status

- **PR #21:** Confirmed the open PR belonged to `Mohamad-Emad`, targeted `main`, and changed 214 files. Closed it on GitHub without merging; its source branch was left untouched.
- **PR #31:** Refreshed current metadata. It remained open and Draft, targeted `integration/Ammar`, and contained the three CourseTree files. At the check immediately before this roadmap update, comparison against Integration `05cf173f203b0572192394186fe67bd91973e02c` was 2 ahead / 4 behind. GitHub reported `mergeable=true`; there were no submitted reviews or status checks.
- **Decision:** GitHub's `mergeable` value indicates a technical merge calculation only. The 24-case result remained 14 PASS / 10 FAIL, so keep PR #31 unmerged and keep the student release gate closed.
- **Local state:** No local project file, folder, branch, or contributor branch was changed for this task. All documentation was updated on the existing `integration/Ammar` branch.
- **Next:** Continue AM-60 remediation: Abdullah handles Agent routing failures and Khaled investigates J02 while preserving the active selector/index. Ammar reviews and reruns acceptance after the branch is synchronized.

### 2026-12-15 - AM-62 - Merge Abdullah's S04 Advisor handoff into Integration

- **PR and target:** Ammar explicitly requested merge of PR #31 into `integration/Ammar`. GitHub initially rejected the merge because the PR was Draft. Marked it ready and merged using the unchanged reviewed head `bd782bdca6cda565e459f60d961d87a34b6f8897`.
- **Merge result:** GitHub reports PR #31 closed/merged with merge commit `a1f24b5f61719506effe6df91900c8a5cc13fd74`. A fresh ref comparison confirmed `integration/Ammar` contains that commit.
- **Scope and verification:** The reviewed PR changes only `CourseTree.tsx`, `CourseTree.module.css`, and `CourseTree.test.tsx`; no contract, dependency, Core, Agent, or Knowledge files changed. Historical exact-head verification was 23 focused CourseTree tests plus TypeScript typecheck and `git diff --check`; GitHub reported no CI status checks, and no fresh post-merge test run was performed.
- **Open acceptance and release limits:** The joint 24-case status remains 14 PASS / 10 FAIL. Keep J01, J02, J05, J06, J11, J12, J13, J14, J18, and J23 open for remediation/retest. `content_release` remains `review_pending`; merging does not authorize student answers or citations.
- **Local state:** No local branch switch, local source edit, or Desktop folder was created. This was merged directly on the existing GitHub Integration branch.
### 2026-12-15 - AM-61 - Close Mohammad's PR and refresh Abdullah's PR status

- **PR #21:** Confirmed the open PR belonged to `Mohamad-Emad`, targeted `main`, and changed 214 files. Closed it on GitHub without merging; its source branch was left untouched.
- **PR #31:** Refreshed current metadata. It remains open and Draft, targets `integration/Ammar`, and contains the three CourseTree files. At the check immediately before this roadmap commit, comparison against Integration `05cf173f203b0572192394186fe67bd91973e02c` was 2 ahead / 4 behind. GitHub reported `mergeable=true`; there are no submitted reviews or status checks.
- **Decision:** GitHub's `mergeable` value indicates a technical merge calculation only. The 24-case result remains 14 PASS / 10 FAIL, so keep PR #31 unmerged and keep the student release gate closed.
- **Local state:** No local project file, folder, branch, or contributor branch was changed for this task. All documentation was updated on the existing `integration/Ammar` branch.
- **Next:** Continue AM-60 remediation: Abdullah handles Agent routing failures and Khaled investigates J02 while preserving the active selector/index. Ammar reviews and reruns acceptance after the branch is synchronized.

### 2026-12-15 - AM-62 - Merge Abdullah's S04 Advisor handoff into Integration

- **PR and target:** Ammar explicitly requested merge of PR #31 into `integration/Ammar`. GitHub initially rejected the merge because the PR was Draft. Marked it ready and merged using the unchanged reviewed head `bd782bdca6cda565e459f60d961d87a34b6f8897`.
- **Merge result:** GitHub reports PR #31 closed/merged with merge commit `a1f24b5f61719506effe6df91900c8a5cc13fd74`. A fresh ref comparison confirmed `integration/Ammar` contains that commit.
- **Scope and verification:** The reviewed PR changes only `CourseTree.tsx`, `CourseTree.module.css`, and `CourseTree.test.tsx`; no contract, dependency, Core, Agent, or Knowledge files changed. Historical exact-head verification was 23 focused CourseTree tests plus TypeScript typecheck and `git diff --check`; GitHub reported no CI status checks, and no fresh post-merge test run was performed.
- **Open acceptance and release limits:** The joint 24-case status remains 14 PASS / 10 FAIL. Keep J01, J02, J05, J06, J11, J12, J13, J14, J18, and J23 open for remediation/retest. `content_release` remains `review_pending`; merging does not authorize student answers or citations.
- **Local state:** No local branch switch, local source edit, or Desktop folder was created. This was merged directly on the existing GitHub Integration branch.

### 2026-12-15 - AM-63 - Implement the animated Landing page and interactive guide

- **Branch and comparison:** Created `feat/ammar-animated-landing-user-guide` from `integration/Ammar` at `0a38a8a`; `origin/main` remains `209a86f`. Refreshed `origin/integration/Ammar` to `33946ab`, seven commits ahead. The intervening diff changed the roadmap and Abdullah's three CourseTree files; no Landing, Tutorial, shared-shell, or app-test source file overlapped. PR #31 was merged separately into integration at `a1f24b5`.
- **Change:** Implemented the requested S01 premium animated landing page and S02 six-step interactive guide in English and Arabic. The guide's practice choices stay local to the component; it does not call eligibility or Advisor APIs. Motion respects reduced-motion settings. Fixed a 320px Arabic shared-header overflow and updated the landing route assertion.
- **Files:** `frontend/src/features/landing/**`, `frontend/src/features/tutorial/**`, `frontend/src/components/layout/AppShell.module.css`, `frontend/src/app/App.test.tsx`, plus screenshot and browser QA artifacts in `artifacts/screenshots/ammar-landing-tutorial/`.
- **Verification:** Focused Landing/Tutorial tests: 12 passed. Full frontend suite: 83 passed across 13 files; lint, typecheck, production build, and Python suite (613 passed) passed. `git diff --check` passed. Custom Edge QA covered 320–1920px in EN/AR (28 captures), with no overflow; RTL, reduced motion, keyboard progression/focus, reset/skip/finish, and no practice API calls passed. Screenshots are in `artifacts/screenshots/ammar-landing-tutorial/`.
- **Harness note:** The older `frontend/scripts/navigation_qa.py` matrix reported one `shared-state` failure because its selector expects a removed CourseTree DOM pattern. Its overflow matrix passed; the current DOM was separately tested through the live synthetic planner-to-results flow. Treat the legacy interaction failure as a stale harness, not a passed check.
- **Effect and limits:** The shared router and app state were preserved. The Landing's illustrative course-tree visual contains no student or eligibility data. Advisor release gates and Core authority remain unchanged. This responsive work does not close the broader AM-35 zoom/reflow and accessibility gate.
- **Status and merge:** DONE and merged locally into `integration/Ammar`. Feature commit `d93d663` was synced with the latest integration commit `33946ab`; local integration includes merge commit `25588da` and a docs-only status follow-up. No push or PR was created for AM-63. `main` remains unchanged.
- **What Ammar learned:** The guide's practice state exists only while its component is open, so it cannot alter a student's saved plan or eligibility result. Reduced-motion users get the same content without animated movement.
- **Next:** Complete AM-60 acceptance remediation and AM-35 integrated accessibility/zoom review. Keep AM-58 citations gated on trusted evidence approvals.
### 2026-12-15 - AM-64 - Merge Abdullah's AM60 remediation and run regressions

- **Branch and PR:** Refreshed GitHub before merge. PR #32 was open Draft, targeting `integration/Ammar`, head `53205b275bc9957f91c309874e66342cbec11537`, and 1 commit ahead / 4 behind. Integration additions since the PR base were Ammar's Landing/Tutorial and documentation/artifacts, with no overlapping PR files. At Ammar's explicit request, marked the PR ready and merged using a merge commit.
- **Merge result:** PR #32 closed as merged at `c18d37312bef92a52c6333ccafee17dff4cdc52f`. Fast-forwarded the clean local `integration/Ammar` checkout to the merged remote commit; no local feature branch or folder was created.
- **Files:** `src/agent/request_understanding.py`, `tests/test_agent_knowledge_graph.py`, and `tests/test_web_api.py`.
- **Verification on merged Integration:** Focused Agent/API command — 138 passed; full Python suite — 623 passed; `rtk git diff --check` — passed. GitHub has no CI statuses on the merge commit. Frontend tests and live RAG acceptance were not rerun for this backend merge.
- **Acceptance and release:** The previous live acceptance baseline was 14 PASS / 10 FAIL. PR #32 addresses local Agent/API cases, but J18/J23 live Knowledge correlation and J02 selector behavior remain unverified after merge. `content_release` stays `review_pending`; student answers and citations stay gated.
- **Next:** Run the authorized live bilingual 24-case acceptance with the pinned environment. Khaled owns J02; Abdullah fixes any live Agent regressions; Ammar records the results and keeps release disabled until source, academic, and rights approvals are complete.

### 2026-12-15 - AM-65 - Run the local Integration application

- **Branch and files:** Used the clean `integration/Ammar` checkout at `bc65f74`. No product file, dependency, or environment setting was changed. No folder was created.
- **Services:** Started FastAPI at `http://127.0.0.1:8000` and Vite at `http://127.0.0.1:5173`. Both remain running in the active session.
- **Smoke checks:** `/api/v1/health` returned 200; `/api/v1/catalog` returned 61 courses; Vite served `/`, `/how-it-works`, `/workspace`, `/workspace/tree`, `/workspace/completed`, `/workspace/advisor`, `/workspace/course/0114150`, `/workspace/planner`, and `/workspace/results` with HTTP 200; Vite's same-origin API proxy returned health OK. Synthetic Core eligibility returned `needs_review` when no completed courses were supplied.
- **Advisor and release gate:** Readiness is `configured`, catalog `available`, DeepSeek `configured`, Knowledge `verified`, but `content_release` is `review_pending`. English explicit syllabus and exact UTF-8 J02 Arabic request each returned HTTP 200 `review`; public response keys were only `conversation_id`, `kind`, and `text`; no `approved_sources` was populated. The browser Advisor gateway remains disabled by the release gate.
- **Regression:** Focused Agent/API 138 passed; full Python 623 passed; frontend unit suite 84 passed; `git diff --check` passed. Typecheck, lint, production build, full live 24-case acceptance, and visual browser inspection were not run in this startup task.
- **Limits:** The previous pre-PR #32 live acceptance baseline remains 14 PASS / 10 FAIL. This smoke run does not resolve J02 evidence acceptance, real J18/J23 Knowledge trace correlation, source rights, academic/held-out approval, or publication authorization.



### 2026-12-15 - AM-60 - Merge the isolated J02 selector review package

- **Branch and source:** `integration/Ammar` was clean at `ee692fe5047de94112ce61f643857d29eb376bf6`. The named Khaled feature branch and a matching GitHub PR were not available after `git fetch origin --prune` and GitHub branch/PR searches. Imported the exact eight ZIP entries on isolated branch `review/am60-selector-zip-import` at `bf904d7` and merged locally as `a5c7329396b80b3ee8551dce13583ba96d56de5c`.
- **Files:** `docs/AM51_JOINT_ACCEPTANCE.md`, `data/knowledge/evaluation/**` (four files), `src/knowledge/rg08_am60_evaluate.py`, `src/knowledge/rg08_am60_experiment.py`, and `tests/test_rg08_am60_experiment.py`.
- **Review and effect:** The experiment retries only a single recognized course-overview question after a baseline relevance rejection, reuses the same retrieval pool and original question, applies the unchanged review and technical evidence validation, and keeps the result internal. Production KnowledgeAPI has no import of the experiment. No active selector/index, contract, dependency, Agent, Core, or frontend file changed. The packaged paired result is non-independent; it reports 20/25 to 23/25, J02 3/3, Arabic positives 2/7 to 5/7, English positives 5/5, and unsupported controls 0/6 accepted. Its final configured live acceptance is 24 BLOCKED.
- **Tests:** Focused experiment tests: 23 passed; full Python suite on merged Integration: 646 passed; `rtk python -m compileall -q src tests` passed; `rtk git diff --check origin/integration/Ammar...HEAD` passed. `rtk python -m pip check` failed at both the original base and merged tree due to existing environment conflicts involving protobuf, pytest, and pillow; the project dependency files are unchanged. Frontend checks were not run because no frontend files changed.
- **Merge:** Merged locally into `integration/Ammar`; `origin/integration/Ammar` remains at `ee692fe`. No push or PR was created. The import branch is a local archive import, not Khaled's original Git branch.
- **What Ammar learned:** A technically verified internal candidate can be produced without enabling publication, but the development benchmark is not independent and does not pass the live 24-case gate.
- **Next:** Complete the authorized live 24-case acceptance and independent wider/held-out review. Keep the active selector/index unchanged until those gates pass.

**Always check, then explain, then change, then test, then explain again.** Ammar remains the final merge decision-maker.

### 2026-12-15 - AM-66 - Restore local startup and verify Integration

- **Branch and comparison:** Refreshed `origin`. The active branch is `integration/Ammar` at `b15bec7`, clean before this task and three commits ahead of `origin/integration/Ammar` at `ee692fe`. PRs #31 and #32 are merged. The AM60 J02 package remains a local experimental import; no push or new merge was performed.
- **Files and reason:** Updated `frontend/README.md` with explicit Python 3.11 `.venv` install/start commands and corrected stale Planner/Results and route-ownership notes. This avoids installing requirements into a different global Python than the one used to start the API. Updated this roadmap with the task status and results. No application source or dependency manifest changed.
- **Runtime:** Installed the already-declared `requirements.txt` packages into the existing `.venv`; no new dependency was added. FastAPI health returned HTTP 200, catalog returned 61 courses, the Vite page and same-origin API proxy returned HTTP 200, and Advisor readiness reported `configured` with `content_release: review_pending`. FastAPI and Vite remain running in the current local sessions.
- **Verification:** Python tests: 646 passed, 0 skipped. Frontend unit tests: 84 passed. Typecheck, lint, production build, `compileall`, virtual-environment `pip check`, and `git diff --check` passed. Build reports the existing 748.21 kB JavaScript chunk warning. The CourseTree route loaded in Edge, but the tool detected concurrent user input before a course click; interactive selection is **UNVERIFIED**.
- **Effect and limits:** The local app is available at `http://127.0.0.1:5173` with its API at `http://127.0.0.1:8000` while both sessions run. Advisor publication stays gated at `review_pending`. The prior 24-case baseline remains 14 PASS / 10 FAIL; this startup task did not rerun live acceptance. No teammate-owned source was changed.
- **Merge recommendation:** No new product-code merge is proposed. Keep `main` release **DO NOT MERGE YET** until AM-60 acceptance, source rights, independent evidence review, and AM-09/AM-35 UI gates close. The three local commits remain unpublished.
- **Next:** Ammar coordinates the authorized live 24-case acceptance and desktop accessibility review. Khaled completes independent J02/held-out evaluation and source-use/provenance approvals without activating the experimental selector. Abdullah verifies the live Agent routing cases, full J23 HTTP behavior, and the CourseTree click/selection behavior in his feature code. The team records the joint result before AM-10 release audit.

### 2026-12-15 - AM-67 - Review and merge Khaled PR #33

- **Authorization and refs:** Ammar requested the merge. Refreshed `origin` before review and before merging. PR #33 was open, non-Draft, mergeable, based on `integration/Ammar` at `a946ace9ce883b3b00bd00335521dcb082da61c9`, and pointed to Khaled head `3892551b1b7a7536bf17c9bb1e9ad27f48a7564c`. It changed 10 files; there were no GitHub CI statuses, review submissions, or review threads at merge time.
- **Review:** Inspected the KnowledgeAPI and selector changes, adoption tests, evaluator scoring change, result record, handoff, and joint acceptance update. The KnowledgeAPI calls the bounded recovery only after the existing relevance review rejects a recognized standalone overview. Recovery reuses the same course-scoped retrieved IDs, the existing reviewer, and the existing technical validator; failed, unsupported, invalid, or unavailable recovery preserves the rejection. The API still returns only `evidence_review_pending`, keeps evidence non-public, and does not change eligibility. The index pin is unchanged; the selector pin matches the new file. No Core, Agent, contract, frontend, or dependency manifest changed. The evaluation record has scenario metrics and IDs, no credential/email patterns, no evidence excerpts, and marks student answers/citations false.
- **Merge:** GitHub reports PR #33 closed/merged with merge commit `0f59cfa16517e611768afbbb97f8091ea402a735`. Fast-forwarded the clean local `integration/Ammar` checkout. Verified local and remote Integration refs match, and the merge tree matches the reviewed PR head tree. `main` was not changed.
- **Verification:** On the exact isolated PR tree, relevant KnowledgeAPI/adoption tests passed 49/49 and the full Python suite passed 654/654 with zero skips. After merge, full Python passed again: 654 passed. Frontend suite: 84 passed; typecheck and lint passed; production build passed with the existing 748.21 kB chunk advisory. `compileall`, project `.venv` `pip check`, and merge `git diff --check` passed. No CI status was published by GitHub.
- **Local runtime after merge:** Restarted the API so it loaded the merged KnowledgeAPI. Health, catalog, readiness, and the Vite API proxy returned HTTP 200. Readiness reports catalog available, Knowledge verified, DeepSeek configured, and `content_release: review_pending`. No Advisor message was sent during this smoke check.
- **Acceptance and release:** The PR's recorded joint result is 5 PASS, 0 FAIL, 19 BLOCKED; during that run, configured DeepSeek HTTP was unavailable (22 HTTP 503 and one structural J08 HTTP 422). This task's later local readiness check reports DeepSeek configured, but no Advisor messages or full 24-case run were sent here. Independent academic/source review, source-use/display authorization, CourseTree pointer verification, and release-owner approval remain open. Keep `content_release: review_pending`; do not merge Integration into `main` or expose evidence/citations.
- **Next:** Ammar and Abdullah run the authorized configured J01–J18 HTTP acceptance, correlate J23, and verify Core parity for J15–J17; Abdullah follows up on the CourseTree pointer issue. Khaled supports the pinned runtime and completes independent bilingual/source review and authorization. The team records the joint result before AM-10 release audit.

### 2026-12-15 - AM-68 - Review PR #34 and verify CourseTree in Edge

- **Branch and PR:** Active branch is `integration/Ammar` at `0f59cfa16517e611768afbbb97f8091ea402a735`, synced with `origin/integration/Ammar`. Refreshed origin and GitHub. PR #34 is open, non-Draft, mergeable, and targets `integration/Ammar`; head `f95e8d6978f9d7e573bd6f3f712d3e574adb15f4` is 1 commit ahead and 2 behind the current Integration tip. GitHub reports no Actions runs, submitted reviews, or review threads.
- **Diff and ownership:** The exact patch changes only Abdullah-owned `CourseTree.browser.mjs`, `CourseTree.test.tsx`, and `CourseTree.tsx`. It adds mouse pointer-down selection for graph nodes to avoid React Flow movement swallowing the final click while preserving search centering and keyboard/touch click behavior. There is no overlap with the merged PR #33 Knowledge files. No contract or dependency change.
- **Verification:** Exact PR tree frontend tests: 84 passed across 13 files; typecheck, lint, production build, and `git diff --check` passed. The build reports the existing 748.51 kB JavaScript chunk advisory. Manual Microsoft Edge verification against the isolated PR preview passed in English and Arabic: selected 0101221 and 0114150, changed desired selection (then restored the temporary selection to zero), confirmed the selected detail panel follows the new node, and opened `/workspace/course/0114150` showing that course in both locales. Python tests and the PR's headless Chrome runner were not run in this task; this is a frontend-only diff and the Edge interaction was checked directly.
- **Result and limits:** The reported pointer regression is independently confirmed in Edge on the isolated PR code, but not yet on the shared Integration build. The PR base is behind current Integration and GitHub has no current CI or review record. No merge, commit, push, or feature-branch update was made. Keep the review recommendation **DO NOT MERGE YET** until Abdullah syncs the branch to current Integration and the refreshed exact-head checks are reviewed. The existing shared AM60 result remains 5 PASS / 0 FAIL / 19 BLOCKED; this task did not rerun the 24-case HTTP/DeepSeek acceptance.
- **Next:** Abdullah updates PR #34 from the latest `origin/integration/Ammar` on his own branch and reports refreshed tests. Ammar rechecks the resulting PR, then decides whether to merge. After integration, Ammar and Abdullah run the configured shared HTTP/DeepSeek cases, including J18 and full J23. Khaled continues independent source and bilingual review. Keep `content_release: review_pending` until all release gates pass.

### 2026-12-15 - AM-69 - Record department authorization for project-scope materials

- **Confirmation:** Ammar states that the AI department and its head have approved the project and authorized use of course materials, course identifiers, and related information within the project scope. This entry records Ammar's confirmation and its stated scope; it does not claim independent evidence-quality review or student-facing release approval.
- **Branch and PR:** Active `integration/Ammar` and `origin/integration/Ammar` are synced at `2b5e0b7fa94224c877484eef16036880e2329a3d`; the checkout was clean before this documentation update. Refreshed PR #34 is open at `f95e8d6978f9d7e573bd6f3f712d3e574adb15f4`, 1 ahead / 3 behind, with `mergeable: false` and no Actions runs, reviews, or review threads.
- **Effect and limits:** Project-scope source-use permission is confirmed. Independent human evidence review, held-out evaluation, technical acceptance, and final release approval remain separate. Keep the Advisor release gate closed until those checks are complete.
- **Files:** Updated the Ammar roadmap, engineering status/known-issue/session memory, and integration gate checklist. No product code, Khaled-owned files, Abdullah's branch, or GitHub state changed.
- **Verification:** `rtk git diff --check` passed. Tests were not run because this task only records the user's authorization statement and updates project documentation.
- **Next:** Khaled records the department confirmation and project-scope authorization in his K-1 handoff, then completes independent and held-out evidence review. Abdullah syncs PR #34 from current Integration and refreshes its checks. Ammar reviews the updated PR and coordinates the blocked live HTTP/DeepSeek cases before deciding on integration or release.

### 2026-12-15 - AM-70 - Review and merge Abdullah PR #34

- **Authorization and review:** Ammar explicitly authorized merging PR #34 directly into `integration/Ammar`. Refreshed GitHub before merge; the PR was open, non-Draft, mergeable, targeted Integration, and pointed to head `0391ef079c2424f177188811c7031c7cfd679c5f`. The reviewed diff changed only `CourseTree.browser.mjs`, `CourseTree.test.tsx`, and `CourseTree.tsx`.
- **Merge result:** GitHub merged PR #34 as `b0b2bae5ba7f6d5b698bac321467d965beee3349`. After fetching, local `integration/Ammar` fast-forwarded to and matches `origin/integration/Ammar` at that commit. PR #34 is closed/merged.
- **Verification:** On the exact PR head, frontend unit tests passed 84/84; lint, typecheck, production build, and `git diff --check` passed. Build retained the existing 750.27 kB JavaScript chunk advisory. Manual Edge mouse clicks on Completed and Desired updated the counts in English and Arabic, and the temporary selections were cleared. The automated Edge and Chrome browser runner both stopped at `checkKeyboard` with `could not focus input[type=checkbox]`, before mouse, pan, or zoom automation; keyboard automation is unverified and Abdullah should investigate the harness/product focus behavior.
- **Effect and limits:** The merge restores CourseTree pointer interactions and Completed/Desired controls in the shared app. No Core, Agent, Knowledge, API contract, or dependency files changed. Python and full Agent/DeepSeek/24-case acceptance were not run. The latest shared acceptance remains 5 PASS / 0 FAIL / 19 BLOCKED; `content_release` remains `review_pending`, and this Integration merge does not promote to `main`.
- **Files changed for this task:** The three reviewed CourseTree files entered through PR #34. Local documentation updates are this roadmap, `.codex/memory/IMPLEMENTATION_STATUS.md`, and `.codex/memory/SESSION_LOG.md`.
- **Next:** Abdullah investigates the checkbox keyboard-focus runner failure and confirms keyboard behavior. Khaled and Abdullah coordinate the full shared HTTP/DeepSeek acceptance, including J18 and J23. Ammar coordinates the 24 scenarios and keeps the release gate closed until the remaining source, academic, accessibility, and acceptance gates pass.

### 2026-12-16 - AM-71 - Review and merge Khaled PR #35

- **Branch and PR:** Refreshed GitHub. PR #35 targeted `integration/Ammar`, was open and non-Draft, and pointed to head `0040200e664d693f659866ffc3e5de1cb155a6b3`. The branch changed eight files: seven Markdown handoffs/reviews and the 61-course source-integrity JSON register. It changed no runtime module, contract, dependency, Agent, Core, or frontend code. GitHub had no Actions runs, status checks, reviews, or review threads.
- **Review:** Confirmed project-use authorization remains distinct from source-specific/public redistribution, academic review, and student release approval. The register still marks public source authorization unverified, academic release approval none, and external cloud transfer/publication not approved. A structural comparison confirmed all pre-existing technical/source integrity fields were unchanged and all 61 course entries carry the project-use attestation. The recorded index fingerprint matched the provisioned index; the selector fingerprint matched the active selector.
- **Merge result:** GitHub closed PR #35 as merged at `2026-12-15T20:59:47Z` (2026-12-15 23:59:47 Asia/Amman), commit `ed306dacf3223f9726a254c47fe1b6467a37dd37`. Local `integration/Ammar` fast-forwarded and matches `origin/integration/Ammar` at `ed306da`. `origin/main` remains unchanged.
- **Verification:** Knowledge source/held-out/evidence tests: 55 passed. Full Python regression: 654 passed, 0 skipped. `git diff --check` passed. Index SHA-256 matched `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`; active selector SHA-256 matched `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`. No frontend checks were run because PR #35 changed no frontend files. The PR author's 85 focused-test and documentation-link results were not independently reproduced here.
- **Team evidence and remaining gates:** Khaled's PR supplies the K-2 review protocol and K-3 122-profile-language held-out workflow; independent judgments, reviewer-authored frozen questions/key, and their execution remain pending. Khaled's later PR #34 comment reports Edge 160/160 clicks across both languages, pan/zoom, selection/details, S09/Advisor routing, zero unauthorized Advisor POSTs, and 23 focused CourseTree tests; this is collaborator-reported evidence. The earlier automated checkbox-focus limitation remains open for keyboard automation. Shared DeepSeek/HTTP acceptance remains 5 PASS / 0 FAIL / 19 BLOCKED, and `content_release` remains `review_pending`.
- **Next:** Khaled completes independent K-2 judgments and the reviewer-controlled K-3 freeze/run when the independent reviewer supplies inputs. Abdullah and Ammar run the configured joint HTTP/DeepSeek scenarios including J18/J23 and verify keyboard interaction. Ammar coordinates remaining rights, academic, accessibility, and acceptance gates before the AM-10 release audit. Do not promote to `main` or enable student-facing answers yet.

### 2026-12-16 - AM-72 - Record Abdullah's initial nine-case live acceptance

- **Source and scope:** Verified Abdullah's comment on [PR #32](https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7749668505), posted 2026-12-16 at 00:00:40 Asia/Amman. This records the collaborator's live report; no runtime was run by Ammar in this task.
- **Result:** Initial required subset: 3 PASS / 0 FAIL / 6 BLOCKED. J05, J06, and J11 passed over HTTP. J01, J12, J13, J14, J18, and J23 were blocked because the tested API environment did not have `RG08_INDEX`, `qwen3:4b`, or `sentence-transformers`. FastAPI returned the expected safe response kinds/public fields; J12 used a separate conversation, J13/J14 reused the expected conversation, and J14 did not restore omitted context. The separate DeepSeek connectivity check passed; that does not verify the full Agent-to-Knowledge path. J23 remains unverified end to end.
- **Effect and limits:** No production code changed. The full joint 24-case result remains 5 PASS / 0 FAIL / 19 BLOCKED. Keep credentials and the pinned index in authorized custody. `content_release` remains `review_pending`.
- **Files:** Ammar roadmap, implementation status, known issues, session log, and integration gate checklist only.
- **Next:** Ammar and Khaled schedule the authorized shared runtime with the pinned index, Ollama model, and compatible embedding dependency. Abdullah reruns all six blocked cases, correlates J23 through HTTP, LangGraph, KnowledgeAPI, and public response, then the team repeats the full 24 scenarios. Do not promote to `main` until acceptance and release gates pass.

### 2026-12-16 - AM-73 - Publish the final team closeout plan

- **Branch and scope:** Refreshed `origin`; `integration/Ammar` and its origin are at `7507e3f`, `origin/main` is `209a86f`, and GitHub has no open PRs. No source or teammate-owned code was changed.
- **Current evidence:** PRs #32 through #35 are merged. The latest full 24-case result is 5 PASS / 0 FAIL / 19 BLOCKED; Abdullah's separate nine-case subset is 3 PASS / 0 FAIL / 6 BLOCKED. J02's wider evaluation reports 3/3 PASS, but live joint acceptance is still required.
- **Plan:** Assigned Ammar the shared acceptance/UI/release coordination; Khaled the pinned Knowledge runtime, J02 verification, source and K2/K3 coordination; Abdullah the blocked cases, J18/J23 trace, and CourseTree keyboard follow-up. Independent K2/K3 reviewer actions are listed separately.
- **Files:** `TEAM_PARALLEL_ALIGNMENT.md`, `AMMAR_CODEX_ROADMAP.md`, `.codex/memory/IMPLEMENTATION_STATUS.md`, `.codex/memory/KNOWN_ISSUES.md`, `.codex/memory/SESSION_LOG.md`, and `docs/INTEGRATION_GATE_CHECKLIST.md`.
- **Verification:** `git diff --check` is the only check run for these documentation changes; no application tests were run or claimed. Keep `content_release: review_pending`; no commit, push, merge, or `main` release was made.
- **Next:** Bring the authorized runtime online, rerun the blocked cases and all 24 scenarios, finish independent evidence review and UI/accessibility gates, then conduct AM-10.

### 2026-12-16 - AM-74 - Record Knowledge readiness and the DeepSeek blocker

- **Source:** Verified Khaled's PR #32 comment at https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7750503890. The report is on `integration/Ammar` at `d380ef8`; the local checkout and origin match, and the working tree was clean before this documentation update.
- **Knowledge result:** Pinned index and selector matched; Python 3.11.15, sentence-transformers 5.7.0, local E5 486 x 384, Ollama 0.40.22 with `qwen3:4b`; Catalog 61/61; focused Knowledge/API/Agent/held-out tests 159 passed. Direct KnowledgeAPI and local LangGraph J02 returned three verified private excerpts; local J18 returned zero candidates and `no_supported_evidence`.
- **HTTP limit:** Shared readiness reports `deepseek=missing`; 11 targeted requests returned 503 `detail`. J23 safe projection was checked locally, but full HTTP-to-Knowledge correlation and a new 24-case run are not verified. Previous full 24-case disposition remains 5 PASS / 0 FAIL / 19 BLOCKED.
- **Next:** Ammar configures the already-authorized DeepSeek setting in the approved runtime. Abdullah then runs the blocked HTTP cases and the full 24-scenario matrix; Khaled verifies Knowledge traces and locators. Independent K2/K3 inputs and source-specific publication rights remain separate.
- **Files:** `TEAM_PARALLEL_ALIGNMENT.md`, `AMMAR_CODEX_ROADMAP.md`, `.codex/memory/IMPLEMENTATION_STATUS.md`, `.codex/memory/KNOWN_ISSUES.md`, `.codex/memory/SESSION_LOG.md`, and `docs/INTEGRATION_GATE_CHECKLIST.md`. No source code, index, selector, credential, or release setting changed.
- **Verification:** `rtk git diff --check` passed; no application tests were run for this documentation-only update. No commit, push, or merge was made.

### 2026-12-16 - AM-75 - Start configured HTTP smoke on Integration

- **Branch and runtime:** Refreshed `origin`; `integration/Ammar` and origin are at `5cb389a`, `origin/main` is `209a86f`, and GitHub has no open PRs. Existing loopback API readiness was configured with Knowledge verified and DeepSeek configured; health was HTTP 200 and Catalog had 61 courses.
- **Requests:** Sent 11 synthetic HTTP requests using the acceptance manifest: J01-J04, J18, and the two-input sequences J12-J14. All 11 returned HTTP 200 and exactly `conversation_id`, `kind`, and `text`. J12 used a different new conversation on its second input; J13 reused the same conversation for review/review; J14 reused the conversation but clarification followed omitted course context. All output was summarized without saving response text or IDs.
- **Limits:** No test-only Knowledge observer was attached to the existing service. This verifies HTTP availability and safe projection only; it does not verify Knowledge call counts or complete J23 correlation. No new 24-case disposition is claimed; prior 5 PASS / 0 FAIL / 19 BLOCKED remains current. `content_release` remains `review_pending`.
- **Files:** `TEAM_PARALLEL_ALIGNMENT.md`, `AMMAR_CODEX_ROADMAP.md`, `.codex/memory/IMPLEMENTATION_STATUS.md`, `.codex/memory/KNOWN_ISSUES.md`, `.codex/memory/SESSION_LOG.md`, and `docs/INTEGRATION_GATE_CHECKLIST.md`.
- **Verification:** `rtk git diff --check` passed. No source code, credentials, index, selector, or release settings changed; no commit, push, or merge was made.
- **Next:** Abdullah runs the test-only observer and correlated route cases, then the full 24-scenario matrix; Khaled verifies Knowledge observations.

### 2026-12-16 - AM-76 - Run configured local layered acceptance

- **Branch and runtime:** Refreshed `origin`; `origin/integration/Ammar` is `5cb389a`, `origin/main` is `209a86f`, and no open PRs were found. Created local branch `codex/am76-configured-acceptance` from Integration. The existing ignored `.env` supplied the authorized setting; started FastAPI and Vite on loopback and used the existing local Ollama model. Readiness was `configured` / `deepseek=configured` / `knowledge=verified` / `content_release=review_pending`; Catalog returned 61 courses. Local Ollama reported 0.40.3 versus Khaled?s reported 0.40.22; `qwen3:4b` worked, but align versions on the shared rerun. No credential value was printed.
- **Observed API cases:** Exercised all J01-J18 request bodies through the test-only observer. J01-J04 and supported J13/J14 turns returned three technically verified internal candidates; J18 returned zero. J05-J08/J10/J11 clarified without Knowledge, with malformed numeric J08 returning 422 and only `detail`. J09/J12-J14 conversation behavior matched. J15-J17 clarified without Knowledge; direct Knowledge returned `core_only`, and a synthetic Core adapter matched the direct eligibility HTTP endpoint for outcome fields. One J12 attempt transiently returned `retrieval_error`; a repeated observed request passed with three verified candidates.
- **Other scenarios:** J19 reached Knowledge over HTTP: three internal candidates, zero technical passes, and safe public fields. J20 returned `no_index`, `invalid_index`, and `generation_unavailable` with empty evidence and `student_facing=false`. J21/J22 synthetic fixture checks passed. J23 correlated required live Knowledge calls with the allowlisted public schema. J24 passed in headless Chrome in English and Arabic: selected `0114150` by Enter, correct Advisor route context, Arabic RTL, disabled composer/Send, no transcript/citation cards, and zero message POSTs.
- **UI follow-up:** The separate `CourseTree.browser.mjs` script failed its checkbox-focus assertion after pointer selection in both headless Chrome and Edge. A separate browser check confirmed checkbox focus works after search/Enter selection. This exact difference needs review by the UI owner alongside Khaled's reported Edge interaction results.
- **Verification:** Focused Python 207/207; RG08 API 18/18; frontend 84/84. No application test suite outside those focused modules, typecheck, lint, or build was rerun because no product code changed. `rtk git diff --check` is required after this docs update.
- **Limits and ownership:** All 24 IDs have local checks at the layers specified in the acceptance plan, but the sanitized results file is Khaled-owned and was not changed. The last official 24-case total remains 5 PASS / 0 FAIL / 19 BLOCKED until Khaled records this run and the team signs off. No source code, tests, index, selector, credential, or release setting changed. No commit, push, merge, or promotion occurred. Keep `content_release=review_pending`.
- **Next:** Khaled records the matrix; Abdullah and the confirmed UI owner reconcile the checkbox-focus sequence; independent reviewer and source owners close K2/K3 and source rights; Ammar coordinates final review and AM-10.

### 2026-12-16 - AM-77 - Integrate reviewed PRs and close technical acceptance gaps

- **Branch and PR review:** Refreshed `origin`; reviewed Abdullah PR #36 at `888199e` and Khaled PR #37 at `03461b4` separately. PR #36 changed only CourseTree browser/CSS focus behavior and passed 84 frontend tests, typecheck, lint, build, and the real CourseTree browser probe in Chrome and Edge. PR #37 changed only three Knowledge-owned result/handoff files; full Python 654 passed, JSON/diff checks passed, and it preserved the official 5 PASS / 0 FAIL / 19 BLOCKED pending adoption. Merged #36 and #37 into `origin/integration/Ammar` as `f3df7dc` and `8fc2c8c`; brought their current Integration tree into a separate `feat/ammar-release-closeout` branch without editing `main` or teammate branches.
- **Configured run:** The test-only observer used the checked-in synthetic J01-J18 manifest over loopback. All 23 request slots completed; it recorded 10 KnowledgeAPI calls, 10 retrievals, 12 selector calls, 12 reviewer calls, and 4 recovery model calls. J01-J04 and J18 were correlated for J23; J01-J04 produced three technically and locator-verified internal candidates each, while J18 produced zero. Public successful responses contained only the allowed `conversation_id`, `kind`, and `text`; malformed J08 returned only `detail` with HTTP 422. A fresh J12 first turn passed with three verified candidates; the historical AM-76 transient failure remains documented separately. The sanitized report includes no response text, IDs, prompts, evidence, or credentials.
- **Controls and UI:** Direct J19 excluded-source check produced three internal candidates, all technically rejected; J20 missing/invalid-index and unavailable-generator checks returned no evidence or student answer. Configured API fallback without Knowledge returned safe public fields. J21/J22 focused fixtures/API: 87 passed. The live synthetic Planner-to-Results-to-gated-Advisor journey passed in English and Arabic with Core `needs_review`, stale result suppression, exact course context, zero Advisor POSTs, and no public citations. A 2px overflow in the CourseTree header at 320px was fixed by wrapping its header only on narrow screens. Headless Edge measured 144 route/language/viewport cases with zero document overflow and zero interaction failures.
- **Verification:** Full Python 654 passed; frontend 84 passed; lint, typecheck, build, and Python compileall passed. The build retains the existing large-chunk advisory. Ollama CLI and server were both 0.40.3, versus Khaled's 0.40.22; the `qwen3:4b` digest matched. No Core, Agent, Knowledge production logic, index, selector, model, credential, or release setting changed.
- **Release decision:** **DO NOT MERGE YET** into `main`. PR #37 formally records AM-76 but its new result is not yet adopted by the team; independent K2 judgments and reviewer-authored K3 cases/key/execution have not been supplied. Native 200% browser zoom and screen-reader review remain unverified because the browser access host was unavailable; viewport/reflow automation is a proxy only. `content_release` remains `review_pending`, so student-facing RG08 answers and citations are still disabled. Proceed with the remaining human review and final AM-10 audit before an explicitly approved release PR.
- **Integration publication:** Pushed the closeout branch and opened PR #38 against Integration. GitHub found no merge conflicts; its exact head was `16e64b6`. No GitHub CI check appeared on that head; the Copilot review request returned a quota message, so the local full test and browser record was used for this Integration review. Merged PR #38 as `c3c78e7` and fetched origin. The merged Integration tree has no content difference from the tested feature head. `main` remains unchanged.
- **Final record:** Refreshed roadmap, alignment, implementation status, session log, and Integration gate after PR #38 merged. `git diff --check` passed for these documentation edits; application tests were not rerun because no application file changed after the verified Integration merge.

### 2026-12-16 - AM-78 - Publish and verify the scoped GitHub Pages course demo

- **Authorization and scope:** Ammar requested a `main` merge and GitHub deployment for a course presentation and selected a static GitHub Pages demo after the Python-hosting limit was explained. The public demo supports one desired course with no completed courses or additional academic facts; all other eligibility requests fail with an explicit message. Advisor messaging and RG08 citations remain disabled, and no official registration claim is added.
- **Implementation:** Added a deterministic Core-to-public-JSON export for all 61 pilot courses, a separate Pages API adapter, HashRouter with `/Register-Guard/` asset base, a bilingual scope banner, and a main-branch GitHub Pages workflow. The full local FastAPI workflow remains separate. Only the generated public API shape is deployed; no source refs, private evidence, credentials, or live backend are included in the Pages artifact.
- **Local verification:** Python 654 passed; frontend 86 passed; lint, typecheck, Pages build, compileall, workflow YAML parse, and diff check passed. The actual built Pages preview passed English/Arabic 320px Edge checks for catalog, saved Core result, no API request, and gated Advisor. The existing build-size advisory remains.
- **Deployment recovery:** The initial Actions run `49681391628` stopped during collection because seven RG08 tests import `pymupdf`/`fitz` while root requirements omitted PyMuPDF. Added `pymupdf==1.28.2`, matching the evaluated runtime. PR #43 merged this fix at `2d578e7`; Actions run `49683410256` passed dependency install, 654 Python tests, Core export, frontend build, artifact upload, and Pages deploy.
- **Live verification and limits:** `https://loplop05.github.io/Register-Guard/` returned HTTP 200. Its JavaScript/CSS assets and both public JSON files returned HTTP 200; catalog and all 61 saved Core results matched the local generated snapshots. The demo remains static: it has no live Python API or Advisor, and this publication does not close independent K2/K3, team adoption, source-specific publication approval, or accessibility gates for broader student-facing use.
- **Documentation follow-up:** Updated the task status and project records on `docs/ammar-am78-pages-deployment-record`, based on current `origin/main`. Documentation-only checks: `git diff --check`; no application tests rerun for this record update.

### 2026-12-19 - AM-80 - Merge PR #53 and record final Integration status

- **Branch and PR review:** Refreshed `origin`; the local `integration/Ammar` fast-forwarded to `4130696`, and `origin/main` remains `db11eaf`. PR #53 targeted Integration at base `ebfeaa7` from exact head `122b194`; GitHub reported it mergeable. The 55-file diff changes Advisor/Knowledge behavior and evaluation/metadata assets; it adds one alias for existing course `0125220` and does not alter course definitions or prerequisite rows. PR #53 merged with a merge commit as `4130696`. After merge, GitHub showed no open PRs.
- **Branch review:** GitHub confirms PRs #45–#50 are already merged into Integration. Ammar's older Core-validation branch was compared separately: current Integration already rejects malformed course ID containers and preserves the stricter verified-completion filter; applying its stale implementation would weaken that filter. Abdullah's old Agent branch contains explicitly unreviewed course/prerequisite candidates, so it was not integrated. `feat/ui-ammar-design-system`, `feat/ammar-ui-director-skill`, and `feat/ammar-doc-cleanup` have no open PR; their stale UI/documentation changes need separate review before any future integration.
- **Verification:** On an isolated checkout of exact PR head `122b194`, Python 3.11.8 `pytest -q` passed: **846 passed in 31.26s**. `python -m compileall -q src tests` and `git diff --check` passed. GitHub reported no CI runs/status checks, submitted reviews, or review threads. The PR author's 97 frontend tests, lint/typecheck/build, and Edge results were not rerun here; no frontend files changed in #53.
- **Safety and limits:** The public API allowlist remains `conversation_id`, `kind`, and `text`; eligibility remains Core-owned; `content_release` remains `review_pending`. Scans of the added evaluation/metadata files for common credential and contact patterns found no matches. The full personalized browser journey and a full rerun of the 1,375-case integrated evaluation after the correction remain outstanding; independent source/K2/K3 and accessibility gates remain open. Do not promote this Integration snapshot to `main` yet.
- **Files:** `AMMAR_CODEX_ROADMAP.md` only for this closeout record; PR #53 supplied the application/data changes.
- **Documentation follow-up:** PR #54 published the status record to Integration as `62eec00`; local `integration/Ammar` was fast-forwarded afterward.
- **What Ammar learned:** A merge into Integration proves the reviewed change is integrated, not that academic content is approved for students. The Core validation already on Integration is stricter than the old branch version, so the stale commit should not be copied over it.

### 2026-12-19 - AM-81 - Align migration branch and verify baseline

- **Branch alignment:** Refreshed `origin`; `feat/openai-migration` fast-forwarded from `db11eaf` to `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640`, the current `origin/integration/Ammar` tip. The three supplied architecture documents were preserved and moved to lowercase `docs/architecture/`. No production AI source changed.
- **Python baseline:** `.venv/Scripts/python.exe -m pytest -q` on the exact aligned tree passed: **846 passed in 15.02s**.
- **Frontend baseline:** Workspace `npm ci` could not unlink `frontend/node_modules/@esbuild/win32-x64/esbuild.exe` because an active Vite process held it; the process was not stopped. Installed 168 lockfile packages with 0 vulnerabilities in an isolated temporary snapshot. The first snapshot omitted root plan CSVs and produced three `ENOENT` failures; after including `data/plan/courses.csv` and `data/plan/prerequisites.csv`, the suite passed **97/97**. Lint and typecheck passed. Production build passed with the existing >500 KB bundle warning. `frontend/package-lock.json` was unchanged.
- **Provider verification:** Existing `.venv` has Python 3.11.8, `openai==3.60.0`, `langchain-openai==1.8.5`; package metadata confirms `openai>=2.45.0` compatibility. The installed SDK types include `gpt-6-luna` for Responses. Official docs confirm Responses API, function calling, structured outputs, and `none`/`medium` reasoning. No API call was made.
- **Integrity and blockers:** Frozen index/selector hashes were recorded in `docs/architecture/ARCHITECTURE_LUNA.md`; candidate remains inactive. No PRs are open. Agent and Knowledge source edits require owner coordination under AGENTS.md. Live evaluation remains blocked pending secure credentials and Ammar's explicit approval; the total approved cap is $5.
- **Next:** Complete the Ammar-owned shared provider/API/documentation work; request Abdullah/Khaled coordination before their source changes; keep the task in progress until local gates and the separately approved live evaluation pass.

### 2026-12-19 - AM-81 - Pin verified Luna client dependencies

- **Branch and ownership:** On `feat/openai-migration`, based on Integration commit `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640`. This configuration/documentation slice changes only Ammar-owned root files. The refreshed owner branches have no changes to these files; no open PRs were found.
- **Changes:** Added direct pins for `openai==3.60.0` and `langchain-openai==1.8.5` to `requirements.txt`; documented that dependency installation and tests make no provider request and require no API key in `README.md`. Left the DeepSeek dependency and all production AI call sites unchanged while owner coordination remains pending.
- **Verification:** `.venv/Scripts/python.exe -m pip check` reported `No broken requirements found.` Installed versions match the pins; the installed LangChain bridge requires `openai>=2.45.0`. `rtk git diff --check` passed. No application tests were rerun for this dependency/documentation-only commit; the full baseline results above remain the verified application baseline.
- **Commit:** `e957a04f8a64da331b3f2f5efe974e0afd6fdaee` (`build: pin OpenAI migration dependencies`). No push, merge, deployment, or provider call occurred.
- **Next:** Continue the Ammar-owned API/config slice while awaiting explicit Agent and Knowledge owner coordination. No production cutover until the shared provider and all integrations are ready and tested.

### 2026-12-19 - AM-81 - Implement local Luna runtime and prepare evaluation

- **Baseline and coordination:** Worked on `feat/openai-migration`, aligned to `origin/integration/Ammar` at `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640` with PR #53. Ammar confirmed coordination with Abdullah and Khaled before edits in their owned Agent and Knowledge source.
- **Implementation:** Added one shared Responses API provider boundary for fixed GPT-6 Luna, backend credentials, stage reasoning, bounded input/output, the 30-second request deadline, one transient retry, normalized errors, usage/prompt/evidence accounting, and conservative evaluation reservations. Split Advisor lookup routing (`none`) from final drafting (`medium`); kept structured classification/extraction and Knowledge generation/recovery at `none`. Added additive OpenAI readiness fields while preserving the message API contract and deterministic Core authority. KnowledgeAPI now injects the shared generator through frozen callbacks; the pinned selector was not edited.
- **Evaluation preparation:** Added a synthetic-only J01-J18/Advisor suite and local evaluator. It requires an authorization flag and process credentials, caps spend at $5, records each request and retry, and writes sanitized reports outside the repository. The no-authorization guard was exercised; no OpenAI API request was made.
- **Verification:** Python 3.11.8 full suite: **873 passed in 13.67s**; `compileall`, `pip check`, and `git diff --check` passed. Frontend lockfile suite: **97 passed**; lint, typecheck, and production build passed. The build retains the existing 763 KB chunk warning. Runtime index SHA256 remains `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`; selector SHA256 remains `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`.
- **Commits:** `71eb23db0a62ce84e6030b995058ad3e41fae0f7` shared provider/API; `04b5567db215c666957635dbec413cbcb1a09c2f` Agent split; `c9edab0cefe5b5e0b06e6344fcf9535959a86570` Knowledge integration; `07223ca2263b3d234ebd58e32fdeab283a0de369` synthetic evaluator. Documentation closeout is in the final local commit for this task.
- **Open gates:** Live Luna quality and grounding review remain unrun because Ammar has not approved paid calls. Provider retention/university approval for real student data and release/cutover gates remain outstanding. No push, merge, or deployment occurred. **DO NOT MERGE YET.**

### 2026-12-19 - AM-82 - Review unified Luna evaluation prerequisites

- **Branch/PR snapshot:** Fetch/prune succeeded. Active `feat/openai-migration` is `6d3cd89`; `origin/integration/Ammar` is `de1343c`; `origin/main` is `db11eaf`. Refreshed GitHub shows PR #56 QA Agent (`8e86751`), #57 LA cases (`abab472`), and #58 LR cases (`9313af9`), all open against Integration and marked mergeable. No PR for the local migration branch was found. The working tree had only the pre-existing AM-82 roadmap changes.
- **Case inventory:** Reviewed LA01-LA40 in PR #57 and LR01-LR40 in PR #58. LA spans bilingual Advisor interactions, Core/status handling, ambiguity, context, safety, and provider faults. LR is balanced 10 each English, Arabic, Jordanian Arabic, and mixed; LR33-LR40 are P0, with LR39 mock-only. Kept original IDs. Semantic overlaps are grouped in the AM-82 plan; no exact cross-proposal prompt duplicate was identified.
- **Harness/QA coverage:** The local Luna manifest includes J01-J24 plus three Advisor graph cases, but the script executes only J01-J18 and three graph cases (30 joint runs and 9 graph runs at its configured repetition counts). Critical J repetitions are J01-J04, J13, J18 and the three graph cases. J19/J20/J21/J22/J24 are fixture-only and J23 is outside the live loop. The QA Agent in PR #56 has 31 synthetic project-rule fixtures plus five inventory/alternative/runner checks, removes provider credentials from child environments, and is not an academic or provider-quality certificate. The historical 133-case local Qwen RAG report is not a Luna benchmark.
- **Acceptance gaps:** Freeze exact per-case route/call expectations, Core snapshots, source anchors, language and claim checks, and 0-2 human scoring before execution. Current LA scoring lacks thresholds; current harness omits LA/LR, accepts generic outputs for several J cases, does not review answer claims, requires a model call for every critical J even where deterministic routing may be expected, waits only 3 seconds for ledger completion, and uses a 35-second HTTP timeout against a 30-second request deadline. Record evaluator/case-manifest revision and artifact hashes per run. LR source anchors still need owner/independent validation; `content_release` stays `review_pending`.
- **Duplicates and critical runs:** Preserve LA/LR IDs and report their links to J and QA cases as semantic overlap rather than deleting them. Proposed live triplicates: existing J01-J04/J13/J18 and the three Advisor graph cases; LR33-LR38 and LR40; LA33/LA34 for distinct user-injection/restricted-source surfaces when they actually invoke generation. LR39 is three zero-cost mock runs. LA provider-fault cases LA35-LA37 and Core-only boundaries remain mocked/deterministic, respectively.
- **Core spot-check:** Synthetic local Core calls matched project outputs for LA01/14/15/16-19/21-22/27-28/33/38/40 and LR23/24/26; statuses include eligible, ineligible, already_completed, and needs_review as recorded in the AM-82 review. This is project Core evidence, not independent academic approval. No test suite was run.
- **Budget:** Repo maximum reserve for a full route + evidence selection + Knowledge generation + overview recovery + final draft is $0.041624 per attempt; one retry at every stage doubles that to $0.083248. The 80 cases with nine proposed new critical cases triplicated require 98 scenario paths ($4.079152 at the all-stage maximum, without retries). Adding the existing 39 harness scenario runs yields 137 paths ($5.702488 before retries; $11.404976 if every stage retries). The exact path forecast depends on frozen routing and stage usage; no exact duplicate prompts were identified. Enforce one shared $5 actual/reserved ledger; prioritize criticals, stop before a reservation breach, and label any incomplete required case BLOCKED. Increase the approved cap if the complete critical set cannot fit; do not relax criteria.
- **Disposition:** AM-82 planning is complete and awaits Ammar's approval; paid evaluation and implementation remain separate future tasks. Only `AMMAR_CODEX_ROADMAP.md` and `docs/evaluation/AM82_UNIFIED_LUNA_EVALUATION_PLAN.md` changed. No application, prompt, Core, Knowledge, index, selector, candidate-index, or teammate-owned files changed. No tests, paid requests, merge, push, or deployment occurred.
- **Next:** Ammar reviews this plan. After approval, freeze the case manifest and stage ledger, obtain source-use/K2/K3 and release approvals, implement the unified evaluator on an approved branch, and seek a separate explicit approval before any live paid requests.

### 2026-12-19 - AM-81 - Final Integration, Stabilization & Project Delivery

- **Branch and Integration:** Refreshed origin/prune. `origin/main` remains `db11eaf`; `origin/integration/Ammar` is `5bd3fa6`. Reviewed PRs #56, #57, and #58 separately and merged them into Integration as `698d257`, `8499799`, and `5bd3fa6`. Merged the refreshed Integration tip into `feat/openai-migration` as local commit `b591099`; the feature branch is 7 commits ahead of its origin. No migration PR was published and `main` was not changed.
- **Verification:** Full Python suite: 909 passed, 0 skipped; Core: 118 passed; Agent/API integration: 92 passed; QA suite: 36 passed. Frontend: 97 passed; lint, typecheck, production build, compileall, pip check, and `git diff --check origin/main` passed. The build reports the existing 763.26 kB JavaScript chunk advisory. The Windows QA runner exits blocked at frontend stages because Python `subprocess` cannot launch `npm.cmd`; direct npm frontend checks passed.
- **Browser and runtime:** In isolated local Chrome, English/Arabic navigation, guide, CourseTree, Planner, deterministic Results, and course details were checked with synthetic selections. The Advisor stayed disabled with credentials and RG08 index removed; no provider call occurred. The final selection summary was 0 completed / 0 desired / 0 exempted. Local health returned 200; readiness remained safe with missing provider credentials, Knowledge missing, messaging disabled, and `content_release=review_pending`. Both test servers were stopped.
- **Artifact integrity:** The configured evaluated index and active selector both match their frozen hashes; `KnowledgeAPI` remains active and the recovered candidate API is not selected. No index, selector, credentials, or release setting changed.
- **Gates and disposition:** Ammar authorized up to $5 for synthetic evaluation, but no paid request was made. The evaluator can send retrieved source content externally; that transfer still lacks explicit source approval. Independent K2/K3 results, team/manual acceptance, live quality/grounding review, and release approval are also outstanding. **DO NOT MERGE YET**; keep AM-81 open and `content_release=review_pending`.
- **Files and follow-up:** This closeout updates the roadmap and engineering memory/issue logs and removes whitespace-only findings from two Ammar-owned evaluation documents. No direct production code changed during closeout; the merged QA/evaluation PRs supply shared QA and case files. Next, obtain the source, academic, and team approvals, then run only the approved synthetic suite within the shared cap and review its evidence before proposing an Integration PR or release.

### 2026-12-19 - AM-81 - Safe synthetic runtime validation

- **Provider and Advisor:** The existing ignored `.env` supplied the backend-only OpenAI credential; the key was not printed or exposed to Vite. A bounded GPT-6 Luna Responses API call succeeded with 45 input and 48 output tokens (estimated $0.0000285); the Advisor classifier succeeded on only public cue words with 101 input and 13 output tokens (estimated $0.0000166). Each direct validation had a $0.01 hard cap. The loopback Advisor API also returned HTTP 200 for two synthetic messages: one `answer`, one safe `review`. `RG08_INDEX` was empty; no RG08 evidence, private records, or academic source content was sent to the provider.
- **Core and app availability:** Vite returned HTTP 200 at `http://127.0.0.1:5175/`; the backend health/catalog were available through the Vite proxy. A synthetic local eligibility check processed one desired course from the 61-course pilot catalog and returned the Core status `eligible`; this is project-pilot behavior, not an official registration decision. Backend URL: `http://127.0.0.1:8000/`.
- **Gates and coordination:** `RG08_INDEX` is intentionally empty; readiness reports OpenAI configured, Knowledge missing, and `content_release=review_pending`. No full RG08 live acceptance was run. Coordination comments are pending Abdullah's response on the Windows `npm.cmd` runner and Khaled's confirmation of source-transfer authorization, approved Knowledge fixtures, and K2/K3 review status. The app remains available for synthetic manual checks; do not enter real student records or restricted source content.
- **Disposition:** Live synthetic-provider validation passed without changing product code, indexes, selectors, or release settings. Keep AM-81 open and **DO NOT MERGE YET** until the mandatory source, independent review, team, QA, and release gates pass.

### 2026-12-19 - AM-81 - Windows aggregate QA runner fix

- **Fix:** In shared QA code, Windows `npm` stages now run through `%COMSPEC% /d /c`, which launches the `npm.cmd` shim. Added focused coverage for Windows and non-Windows command construction. No product or teammate Agent code changed.
- **Verification:** Focused runner tests: 4 passed. `python -m tests.qa --fresh`: QA 38, Core 118, Agent/API integration 92, full Python 911, frontend unit 97, lint, typecheck, and build all passed. Browser stage was `NOT_RUN`; no manual gate was marked passed by the runner.
- **Disposition:** The `npm.cmd` portability defect is resolved and verified in the local feature checkout. It is not yet in Integration or published as a PR. The external RG08 source, K2/K3, team/manual, and release gates remain open, so keep **DO NOT MERGE YET** for final cutover.

### 2026-12-19 - AM-81 - Live acceptance follow-up and provider compatibility

- **Branch and PR state:** Refreshed origin/prune. Active `feat/openai-migration` is at `a7deb0f` with three commits ahead of its remote and uncommitted evaluation/provider/documentation updates. `integration/Ammar` is `34501cf`; `main` remains `db11eaf`. PRs #56, #57, and #58 are integrated at `698d257`, `8499799`, and `5bd3fa6`; Abdullah's Windows runner PR #59 is merged as `34501cf`. No migration PR has been published.
- **Owner coordination and authorization:** Ammar confirmed authorization for all academic sources currently included, RG08 processing, OpenAI transfer, synthetic evaluation, and release within the project scope. This permission is recorded in the migration document and does not substitute for K2/K3 reviewer evidence. Abdullah was contacted about the Agent structured-output failure; Khaled was contacted about J01/J18 semantics and Knowledge review. No owner response was present at the latest comment check.
- **Live synthetic evaluation:** The suite produced 39 result rows and completed all 27 configured critical repetitions across 24 provider calls. Settled evaluator cost was `$0.0224195`; with the `$0.20` prior-usage reserve, its aggregate bound was `$0.2224195`. A later independent synthetic function-calling smoke returned the requested JSON after 1 call (131 input / 19 output tokens, `$0.0000226`); the updated conservative aggregate bound is `$0.2224421` of `$5`. No real student facts were sent.
- **Actual outcomes:** Public contract, request-worker completion, evaluation-budget, and configured run-count gates passed. Expected response kind failed for J01 run 2 and all three J18 runs; those responses were `unsupported` where the manifest expects `review`. The Advisor graph cases failed 9/9 with invalid structured classification requests and missing token usage. `advisor_core_grounding`, `critical_scenarios_made_model_calls`, and `model_usage_reported` therefore failed. A LangChain invalid-schema warning recommended `function_calling`; changing the shared provider boundary from JSON schema mode to function calling passed the focused compatibility smoke, but the Agent-owned direct call sites still need owner review and fresh graph validation. This run is not full RG08 live acceptance.
- **Index and citation check:** Evaluated index and selector hashes remain `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` and `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`. All seven distinct evidence IDs in the sanitized live ledger resolve to frozen-index chunks with course, section, source-page, and active-PDF-hash metadata. The grounding gate failed; no claim-level or independent academic citation acceptance is claimed. Candidate index remains inactive.
- **Local checks and runtime:** Focused OpenAI/evaluator tests: 30 passed. Full Python suite after the shared-provider change: 916 passed, 1 skipped in 23.27 seconds. Fresh Windows aggregate/browser QA after PR #59 and before the shared-provider adjustment passed its QA, Core, Agent/API, Python, frontend, lint, typecheck, build, and browser stages. Frontend HTTP returned 200; `/api/v1/health` returned `ok`; readiness reports `openai`, `gpt-6-luna`, Knowledge verified, messaging available, and `content_release=review_pending`. Manual app URLs remain `http://127.0.0.1:5175/` and `http://127.0.0.1:8000/`.
- **Documentation/dependencies:** Reviewed and updated the six existing AM-81/AM-82 status documents; recorded the confirmed permission without converting it into reviewer sign-off. Removed the unused `langchain-deepseek` requirement; no Ollama package was declared for the production runtime. `pip check` returned `No broken requirements found`; the final diff check and owner coordination were still pending when this entry was written.
- **Disposition:** **DO NOT MERGE YET.** Resolve the remaining Agent structured-output and J01/J18 acceptance failures, rerun the affected live checks within the shared cap, and obtain genuine K2/K3 and team acceptance. Source/provider authorization and the Windows npm runner are resolved. Keep `content_release=review_pending` and do not cut over to `main` while mandatory gates remain open.

### 2026-12-20 - AM-81 - Final safe closeout checks

- **Repository and coordination:** `git fetch origin --prune` and the GitHub refresh succeeded. `feat/openai-migration` remains at `a7deb0f`, three commits ahead of its remote; `integration/Ammar` remains `34501cf`; `main` remains `db11eaf`. PRs #56–#59 are merged to Integration; there is no open migration PR. No new replies appeared on the Abdullah and Khaled coordination threads.
- **Runtime:** Frontend returned HTTP 200 at `http://127.0.0.1:5175/`; frontend-proxied and direct backend health returned `{"status":"ok","catalog":"available"}`. Readiness reports OpenAI configured (`gpt-6-luna`) and Knowledge verified. Messaging is `available` through the frontend proxy; direct backend readiness reports `access_required` without the frontend-origin context. Both surfaces report `content_release=review_pending`.
- **Local verification:** Fresh OpenAI/evaluator tests: **30 passed in 3.16s**; full Python suite: **916 passed, 1 skipped in 26.25s**; `compileall` passed; `pip check` returned `No broken requirements found`; final `git diff --check` passed after removing one trailing-space formatting issue. No new API calls were made during these closeout checks.
- **Disposition:** The latest live synthetic result remains bounded by the conservative `$0.2224421` of `$5` usage estimate. The same four acceptance gates remain failed, and independent K2/K3 evidence plus manual screen-reader/200% text-zoom verification remain unverified. `content_release=review_pending`; **DO NOT MERGE YET** to Integration or `main` until the actual Agent/Knowledge owners resolve or adjudicate their findings and all required technical and review gates pass.

### 2026-12-20 - AM-81 - Unified synthetic matrix and final QA

- **Branch and PR state:** Refreshed `origin`. `feat/openai-migration` is `f74da87`, matching `origin/feat/openai-migration`; it is 16 commits ahead and 0 behind `origin/integration/Ammar` (`34501cf`). `origin/main` remains `db11eaf`. PRs #56–#59 are merged into Integration; GitHub reports no open PRs. PR #57 and #58 each have zero submitted reviews. The worktree contains uncommitted changes. No commit, push, migration PR, merge, or deployment was made.
- **Provider compatibility:** The strict JSON-schema path rejected the dynamic academic-context map schema. GPT-6 Luna's strict Structured Outputs requires `additionalProperties: false` for object schemas, so the shared Luna helper now uses function-calling structured output consistently. The Agent/API structured call sites use that helper; deterministic Core authority and index/selector files were not changed. The J01 and three Advisor-graph focused live cases passed their bounded acceptance gates.
- **Unified matrix:** LA01–LA40 and LR01–LR40 completed all 100 required scenario runs. The report records 123 provider calls and `$0.026223` settled; its initial conservative aggregate bound was `$0.556223` of `$5`. Eight targeted LR diagnostics added `$0.00160812`. The evaluated index and selector stayed byte-identical; the candidate index remained inactive. The reviewer-facing summary is in `docs/review/AM81_SANITIZED_LIVE_REPORT.md`; raw diagnostic output remains local.
- **Acceptance findings:** Automated public-schema, worker-completion, session-isolation, academic-payload, Knowledge privacy-boundary, artifact, usage, and budget checks passed. All 72 live Knowledge queries returned no student-facing text and passed the course-scope boundary. They produced 49 `no_supported_evidence`, 12 `evidence_review_pending`, 6 `profile_only`, and 5 `core_only` statuses. Multiple expected-support LR cases abstained. LR01 varied between abstention and `evidence_review_pending`; one follow-up selected three passages and received an accepted relevance review. Claim-level grounding therefore remains unapproved. `content_release=review_pending`; PR #57/#58 lack independent K2/K3 evidence.
- **Local verification:** Project `.venv` full suite: **938 passed, 1 skipped**. The skip is `tests/qa/test_npm_command.py:24`, which exercises Linux executable invocation; Windows-specific command tests passed. Project `.venv` `pip check`, compileall, and `git diff --check` passed. Fresh aggregate QA reported QA 39 (1 platform skip), Core 118, Agent/API 92, Python full 939 (1 skip), frontend 97, lint, typecheck, and build all passed. Its browser stage was blocked because the active app already occupied ports 8000/5175. The direct CourseTree real-Chrome regression passed against those services, including pointer and keyboard operation, focus indicators, and English/Arabic at 1024px and 1440px. Screen-reader and 200% text-zoom checks remain unverified. The system Python `pip check` found unrelated installed-package version conflicts; the project `.venv` is clean.
- **Documentation/dependencies:** Updated the AM-81/AM-82 evaluation and migration records, current Advisor setup guide, and old RG08/Agent runbooks to label Ollama/DeepSeek setup as historical. `requirements.txt` declares no DeepSeek or Ollama package. The current provider remains GPT-6 Luna only; no alternate production fallback was added.
- **Disposition and next task:** **DO NOT MERGE YET.** Complete independent K2/K3 review, adjudicate LR abstention and grounding findings, and verify the outstanding screen-reader/zoom accessibility gates before publishing a migration PR. Keep all academic responses behind `review_pending` until the owners record approval.

### 2026-12-20 - AM-81 - Publish recovery candidate and reviewer packages

- **Branch and PR:** On `feat/openai-migration`, the verified technical recovery commit `ebb1b346f2150a92b3fabef4a3f62cd4fcace575` was pushed. Draft PR [#60](https://github.com/loplop05/Register-Guard/pull/60) targets `integration/Ammar` at `34501cf`; this follow-up records the PR link. The final PR-head SHA is included in Abdullah's and Khaled's reviewer comments so each can verify it against GitHub before scoring.
- **Review materials:** Added the sanitized aggregate live report and independent reviewer packages under `docs/review/`. PR #60 requests Abdullah (`abdullahabutaleb`) and Khaled (`khaledAlzeer`); each package covers exact candidate verification, live outcomes, K2/K3 criteria, manual scenarios, and pass/fail thresholds. No credentials, student data, raw source excerpts, evidence IDs, hashes, or local report paths are in these packages.
- **Grounding update:** The focused LR rerun used 45 provider calls across 19 selected runs and settled `$0.00921437`; conservative shared-budget bound is `$0.74160512` of `$5`. LR33/LR34/LR35/LR38 abstained in all three repetitions, LR40 abstained in all six course-scoped queries, and LR36 changed from three abstentions to three internal review candidates. LR01's latest selected candidate was rejected after an earlier accepted review. These positive-coverage and repeatability findings remain for independent source/locator adjudication; no evidence check was weakened.
- **Accessibility and local checks:** Arabic reflow at 200% zoom, accessible control names, and visible keyboard focus were verified in Edge. Narrator speech remains unverified because the UI bridge cannot inspect its higher-integrity process or capture computer audio. The final Python run passed **938 tests with 1 platform skip**; compileall, project `.venv` pip check, secret-marker scan for the sanitized report, and diff check passed.
- **Disposition:** **DO NOT MERGE YET.** PR #60 remains a draft; independent K2/K3 evidence, claim-level grounding, positive-case coverage/repeatability, and screen-reader acceptance are still mandatory. Keep `content_release=review_pending`. Next: complete both independent reviewer passes and record any corrections; only reconsider merge after every required threshold passes.

### 2026-12-20 - AM-82 - Approve separated evaluation scopes and page corrections

- **Branch/PR:** Active branch `feat/openai-migration` at `e4c986e`, matching its fetched remote. `integration/Ammar` is `34501cf`; `main` is `db11eaf`. PR #60 remains Draft with changes requested.
- **Decision:** Keep the prior strict-index results and artifact pins unchanged. Approve a separate offline V6/local-pilot evaluation with the existing path, unchanged rubric, explicit scope/context/artifact pins, separate output, and zero provider calls. It does not replace strict-index results or count as live Luna quality evidence.
- **Locator disposition:** Approve the versioned original-page correction 1 to 2 for LR32 and both LR36 anchors, preserving the project-page/original-page distinction and historical scores. Hold LR23 section 02 to 03: the frozen LR23 anchor and current V6 reference note both say section 02, so reconcile the source mapping before changing it.
- **Outstanding evidence:** Protected per-attempt envelopes and selected/rejected spans are still required, including the missing LR01 repetitions. Agree on trace capture before any new live request; a live rerun requires a separate approval. K2/K3, claim-level grounding, and screen-reader acceptance remain open.
- **Verification:** The 27 focused offline tests and unchanged artifact counts are reviewer-reported in the PR comment; they were not rerun in this documentation update. No provider request or other test was run. Documentation only; no production source, index, selector, or teammate-owned data changed.
- **Disposition:** **DO NOT MERGE YET.** The evaluation-scope and page-correction decision does not satisfy the remaining acceptance gates.

### 2026-12-21 - AM-82 - Reconcile LR23 and recover local trace summaries

- **Branch/PR:** Refreshed `origin`; active branch is `feat/openai-migration` at `0dee75f`, matching its remote. PR #60 is open and Draft with acceptance blockers.
- **LR23 source reconciliation:** The frozen LR23 anchor and current V6 reference note both record section 02 for the 0420101 general-purpose note. No local source map supports section 03, so keep section 02 and require a source-owner mapping before revisiting the proposed 02-to-03 change.
- **Trace recovery:** Located existing temporary AM-81 JSON outputs for the full matrix, three LR01 diagnostics, and the focused 19-run rerun. Five LR01 observations were found across changing code/manifest fingerprints; the latest focused LR01 selection of three was relevance-rejected. LR33/34/35 abstained 3/3 in the focused rerun; LR36 produced 3/3 internal candidates after three selections and accepted relevance reviews. Two centrally managed LR01 repetitions remain unverified.
- **Trace limit:** The temporary JSON keeps counts, statuses, and returned evidence metadata, not passage bodies or exact selected IDs for rejected results. It cannot supply independent claim-level K2 scoring. A private count-only working summary was created under the user's Temp directory; no protected text was copied to the repository.
- **Verification:** Source and trace inspection was read-only; this follow-up only documents findings. No new OpenAI request, test run, or source/index/selector change. `git diff --check` passed for the documentation update.
- **Disposition:** **DO NOT MERGE YET.** Obtain the protected raw passages and missing repetitions, finish K2/K3 and screen-reader review, and keep the strict and offline V6 outputs separate.

### 2026-12-21 - AM-82 - Prepare source evidence and independent review worksheets

- **Branch/PR:** Refreshed origin; `feat/openai-migration` is at `26e18e0`, matching its remote. PR #60 remains open and Draft against `integration/Ammar` at `34501cf`. The worktree contains concurrent uncommitted Advisor/API, prompt, evaluator, and test changes; they were left untouched and are not included in this task's evidence.
- **Source and locator review:** Verified the 0142232 and 0125220 publisher PDFs against their V4 manifest SHA-256 and confirmed the LR01 and LR35 source anchors on page 1. The other 12 publisher references were also acquired and hash-verified outside Git. Added a versioned LR32/LR36 page overlay; section 03's active project page 1 maps to original physical page 2. LR23 remains section 02.
- **Protected evidence:** Reconstructed 95 candidate-passage records and 12 returned evidence records for 14 saved LR01/LR33?LR36 attempts from current source PDFs. All candidate IDs mapped. The historical reports lack full prompts, exact selected IDs for rejected cases, and claim drafts, so the package is not a completed K2 judgment. Created blank K2 rows and 122 K3 held-out slots for independent reviewers.
- **Execution limits:** The exact frozen evaluated index is absent and a rebuilt 486-chunk index does not match its SHA-256. The local V6 projection and 8 owner-supplied/associated V4 source files are also absent. Therefore the 2 approved LR01 repetitions and complete offline V6 evaluation were not run. No provider requests or tests were made; no index, selector, production code, historical result, or teammate-owned source was changed.
- **Disposition:** **DO NOT MERGE YET.** Restore the exact frozen index and owner files, complete the approved live LR01 repetitions and local V6 evaluation, transfer protected evidence through the restricted review process, and obtain independent K2/K3 plus screen-reader acceptance.

### 2026-12-21 - AM-83 - Apply Advisor policy and verify Core-backed acceptance

- **Branch/coordination:** On `feat/openai-migration`, current candidate HEAD `0dee75f` matches `origin/feat/openai-migration`; working changes remain uncommitted. `bfac630` from Abdullah's advisor-regressions branch was reviewed and applied to this candidate's working tree without overwriting newer candidate changes. Ammar approved the policy as integration lead. PR #60 remains open/Draft with prior changes requested; no commit, push, merge, or PR update was made.
- **Policy and implementation:** With a validated current plan, the Advisor displays the exact deterministic Core status and supporting reason for LA01, LA07, LA09, and LA22. Without a plan it provides prerequisite/Catalog guidance without confirming eligibility; hypothetical outcomes are conditional; missing or ambiguous facts request clarification; RegisterGuard status is not official university approval. The LLM does not calculate or override eligibility. Existing AM-81 historical evaluation results were preserved.
- **Regression:** Focused matrix/Advisor tests: **101 passed**. Full backend suite: **948 passed, 1 skipped in 38.40s**. The skip is `tests/qa/test_npm_command.py::test_linux_keeps_argument_list_and_exit_code` because Linux executable invocation is intentionally skipped on Windows. `compileall` and `git diff --check` passed.
- **Targeted acceptance:** LA01, LA07, LA09 and LA22 completed **4/4 cases**, **6/6 HTTP conversation turns** at status 200/`answer`. Every captured response contained all exact Core statuses and reasons recalculated from the validated synthetic request plan. No provider call, token usage, retry, settled cost, or reservation occurred. Run limit `$0.20`, prior reserve `$0.75`, aggregate bound `$0.75` of `$5`; no stop reason. This is deterministic API acceptance, not Luna semantic generation evidence. Sanitized report hash `859be7e27b5a8dcaca161a3523f5fdbc479f6622e1241441082eb00c7c99ae06`; protected synthetic trace hash `ba9e5af63924c8e557bac31790ae979c339f98bb05df5c2f0e5e0f3cf1d0a9c3` (both retained outside the repository in the local Temp directory).
- **Files:** Updated Advisor API/runtime, tests, prompt/architecture docs, existing AM-82 evaluation plan and roadmap. The temporary capture helper was removed after use. Existing AM-82 source/locator/review worksheets remain intact.
- **Disposition:** **DO NOT MERGE YET.** The narrow Advisor policy and deterministic response path are verified. Claim-level grounding, independent K2/K3, human language/academic review, screen-reader/accessibility and remaining final release gates are still open. Next: complete reviewer evidence and the remaining joint acceptance, then have Ammar review the exact PR diff before any merge decision.

### 2026-12-21 - AM-81 - Final integration and delivery closeout

- **Branch:** feat/openai-migration; implementation commit d0411ea pushed to origin
- **Status:** BLOCKED pending human evidence and review; PR #60 remains Draft
- **Change:** Recovered and pinned the evaluated Strict artifacts, ran protected follow-up traces, localized known deterministic Core reasons in Arabic, and refreshed delivery records.
- **Files:** frontend/src/features/results/Results.tsx, frontend/src/features/planner/PlannerResults.test.tsx, evaluation/review documentation, roadmap, and .codex/memory status files.
- **Tests:** QA 39 passed/1 skipped; Core 118 passed; Agent/API 100 passed; Python 949 passed/1 skipped; frontend 98 passed; lint, typecheck, build, CourseTree browser regression, compileall, .venv pip check, and diff check passed.
- **Other branches reviewed:** integration/Ammar at 34501cf; main at db11eaf; no branch files were changed.
- **Merge:** PR #60 remains open/Draft. Do not merge until Strict positive coverage, missing V6 artifacts, independent K2/K3, human academic/language, and screen-reader gates pass.
- **What Ammar learned:** A safe technical result can still be blocked by missing source artifacts and human grounding review. Repeated runs and exact index hashes make those evidence gaps visible without changing the eligibility Core.

### 2026-12-22 - AM-81 - Final release invocation: startup repair and regression

- **Status:** BLOCKED / DO NOT MERGE YET. Continued existing AM-81; no new phase. Ammar authorized cross-owner fixes and verified commits/pushes in the attached final-release request.
- **Branch:** Clean baseline feat/openai-migration a6646e9; fetched Integration 34501cf, main db11eafd30acf285f469426eefadfc954a6a0dbb. Abdullah remediation bfac630 and Khaled evaluation 9313af9 remain separate remote refs; no teammate files/history changed.
- **Change:** Existing PowerShell launcher now defaults to coordinating both servers with synchronous artifact validation, proxy health/messaging checks, optional browser opening, owned-process cleanup, and occupied-port rejection. Defaults use repository .venv and .env. README and frontend startup instructions document overrides and actual restrictions.
- **Windows verification:** Syntax PASS; occupied-port rejection PASS; unrelated listener preserved PASS. Default full preflight correctly fails on the absent frozen private index. Successful combined startup and Ctrl+C lifecycle remain UNVERIFIED until artifacts are restored.
- **Tests:** Aggregate QA 39 passed/1 skipped; Core 118 passed; Agent/API 100 passed; full Python 949 passed/1 skipped; frontend 98 passed; lint, typecheck and production build PASS. Separate initial Python run: 948 passed/1 skipped. CourseTree real-browser regression PASS after explicitly selecting installed Chrome (automatic discovery was BLOCKED). compileall and pip check PASS; npm production dependency audit found 0 vulnerabilities. Build warns about a 765.40 kB chunk. Browser logs: ignored .pytest_cache/release-browser; aggregate evidence: ignored .pytest_cache/registerguard-qa.
- **Runtime/evidence:** No provider call or new evaluation spending. Last recorded conservative aggregate bound is $0.76035975/$5, not a newly verified provider invoice. The old launcher defaults point to missing private directories on this machine. Restore the exact evaluated index, authorized projection and missing source originals through restricted handoff. Keep content_release=review_pending; never replace these artifacts with fabricated data.
- **Review/integration:** GitHub CLI unavailable and connector calls failed; public PR page shows #60 Draft and mandatory K2/K3, positive coverage and screen-reader gates, but current-head approvals/checks could not be authenticated. No merge, release tag or deployment. Hosting credentials and approved private staging target are not configured or verified. Public access and recurring cost still require the specific approval in the release request.
- **Teaching/next:** Paths and ports -> verified artifacts and two local processes -> proxied browser application. Tests verify Core/API and UI separately; the successful browser regression does not prove live Advisor grounding. Team must restore private evidence and complete independent K2/K3, academic/language and screen-reader acceptance before integration or deployment. Complete combined-launch lifecycle and synthetic live Advisor acceptance after handoff; then refresh exact-head reviews and checks.

### 2026-12-22 - AM-81 - Continue release: verify handoff and repair review formatting

- **Status/branch:** BLOCKED; feat/openai-migration baseline 626e263, clean before task. Fetch succeeded; Integration 34501cf and main db11eaf unchanged. No new teammate commits were integrated.
- **Artifact inspection:** Searched Desktop, Temp, Downloads and Documents for frozen index/projection artifacts without finding the required files. Existing raw 0120001, 0142337, 0142436, 0142443 and 0420261 PDFs have different hashes from the restricted originals requested in the evidence handoff. They were not substituted. Requested exact private paths and staging target from Ammar; no credentials were printed or paid calls made.
- **Fix/files:** Corrected literal backslash-n sequences in both AM81 reviewer packages into Markdown line breaks; review text and acceptance requirements are unchanged. Updated this roadmap. No product code or contracts changed; teammates receive readable review instructions.
- **Verification:** Formatting helper asserts all non-newline content is unchanged. No application tests rerun for documentation-only changes; earlier regression remains historical evidence. Run git diff --check before commit.
- **Merge/next:** DO NOT MERGE YET. Missing private artifacts, independent K2/K3 and academic/language/screen-reader acceptance remain blocking. Artifact paths -> hash validation -> startup/live synthetic acceptance; staging target/access -> deployment preparation. No merge, release tag or deployment claimed.

### 2026-12-22 - AM-81 - Verify local runtime and prepare private deployment

- **Status:** BLOCKED BY EXTERNAL REQUIREMENT / DO NOT MERGE YET. Ammar explicitly retained the full release scope; no reduced release was approved. Candidate baseline 1a1af16; fetched Integration 34501cf and main db11eaf remain unchanged.
- **Recovered artifacts:** Approved index is C:/Users/ammar/RG08_Backups/RG08_Evaluated_Index_20261127/rg08_full_index.json and the process RG08_INDEX selects it. Index and active selector hashes match their pins. Both protected strict trace batches match recorded hashes. Fourteen recovered publisher PDFs match V4 hashes. V6, eight restricted originals and original LR32/LR36 remain missing. No artifact, historical result, selector or Core rule changed.
- **Runtime:** Single-command Windows launcher started real backend/frontend at 8018/4188 with the unavailable separate projection explicitly disabled for diagnostic testing. Proxy readiness: configured, Knowledge verified, messaging available, content_release review_pending. Ctrl+C stopped both owned servers; ports were checked clear. Updated the fallback index path to the recovered user backup and ignored generated local Vite configs. Full-scope startup still requires the missing projection/artifacts.
- **Real UI/provider:** Native Chrome UI sent English scope and Arabic catalog questions; both returned actual backend replies, Arabic resolved Machine Learning 0142232/3 credits, and review_pending remained visible. Another bounded UI planning request returned safe planning guidance. These replies do not establish student-facing syllabus grounding or LLM drafting quality. Model lookup verified gpt-6-luna availability. Separate real Responses structured smoke PASS: one call, 124 input/19 output tokens, conservative $0.000025. The three LA03/04/06 acceptance cases completed 3/3 with zero provider calls and no stop reason.
- **Cost custody:** Previous conservative bound $0.76035975 plus verified smoke $0.000025 = $0.76038475. A later UI diagnostic had an additional shared $0.05 cap; its process was interrupted before final usage export. Conservatively retain the entire $0.05 reservation: aggregate upper bound $0.81038475/$5. Do not call that reserve settled provider spending. Protected smoke and matrix reports remain outside Git. No more paid evaluation was repeated.
- **Deployment preparation:** Added deploy/ service, private backend environment example, authenticated same-origin HTTPS Nginx template and provisioning/rollback instructions. Added release-validation CI (Python/frontend/compile/dependency/security checks); no automatic deployment or new hosting account. API stays loopback, identity headers are replaced, all site requests require authorization, private artifacts stay outside the web root. No Linux host, identity service, TLS endpoint or hosting price was configured; nginx/systemd/hosted acceptance NOT RUN.
- **Tests/security:** After updating local pip to 26.3.1 and pytest to 9.2.0, full Python: 948 passed, 1 skipped, 355 subtests passed. Frontend: 98 passed; lint/typecheck/build PASS (765.40 kB chunk warning); compileall/pip check/diff check PASS. Earlier real CourseTree browser regression reused because product code was unchanged. Workflow YAML, placeholder, proxy-header boundary and secret-marker checks PASS. npm production audit: zero vulnerabilities. Python audit improved from 18 findings/3 packages to 4 findings/1 package: transitive orjson 3.13.0, no fixed version reported. Keep this security gate failing; no advisory suppression or blind downgrade.
- **Reviews:** GitHub API verified PR #60 open/Draft at 1a1af16 before new edits, mergeable true but NOT approved. Khaled and Abdullah both requested changes on e4c986e; no inline review comments. Mergeability does not satisfy independent review. Refresh/request exact final-head reviews after publication.
- **Team impact/next:** No shared contracts or teammate implementation changed. Browser input -> same-origin session/backend -> deterministic catalog/Core guidance; provider smoke separately verifies Luna. Restore protected full-scope artifacts, complete K2/K3 and academic/language/screen-reader acceptance, remediate the transitive dependency advisories, and supply a private Linux target plus identity/TLS/provider billing controls. Then exercise deployment templates on that target and repeat critical hosted acceptance before merge/tag/public operation.
- **Remote closeout:** Published implementation/preparation e2ae077 and requested both reviewers on that exact head; sanitized evidence comment is https://github.com/loplop05/Register-Guard/pull/60#issuecomment-7928381184. First release-validation run 50911921243 passed Linux Python tests, compileall and pip check, then failed pip-audit. Moved the still-mandatory audit to the final workflow step so frontend checks can finish before this known security failure. Exact configured backend-key scan found no key in tracked files. Local servers were stopped after diagnostic testing.

### 2026-12-22 - AM-81 - Approved practical MVP acceptance and managed preview

- **Decision:** Ammar explicitly approved focused bilingual browser acceptance plus targeted independent Khaled/Abdullah reviews in place of mandatory 122-case K3/three repetitions. Formal screen-reader speech certification deferred; keyboard, labels, RTL/mobile, Core correctness, safe source-specific publication, security, regression and branch protections remain required. Missing V6/LR32/LR36 content abstains; no unsupported syllabus/citation claim is approved. No orjson risk exception approved.
- **Branch/files:** Continue feat/openai-migration from 66a3a46. Updated existing checklist/review packages, deploy README and README; removed unused Nginx/systemd/environment templates. Added a single managed-service Docker build and src/api/preview.py with individual HTTP Basic preview users, validated server-side identity, authenticated SPA/API, fixed-origin checks and a restart-safe monetary reservation file on a private volume. Added five security/budget regressions. Fixed observed frontend route scroll-position retention in App.tsx.
- **Verification so far:** Full Python regression with ordinary-input orjson call observation: 953 passed, 1 skipped, 355 subtests, zero observed loads/dumps calls. Focused preview/provider/access tests: 41 passed. Frontend 98 passed and typecheck passed after scroll fix; earlier build/lint passed. compileall, pip check and exact configured-key scan passed. Actual browser Home/User Guide/Tree/completed/desired/Planner/Results passed positive and missing-prerequisite scenarios. Advisor/Knowledge and reflow checks continue; no new success is inferred.
- **Security/hosting:** Four orjson findings remain visible; app request JSON uses stdlib/Pydantic, remote SDK endpoints are unused, managed preview forces tracing off. Zero observed calls reduces demonstrated exposure but does not prove all paths unreachable. Railway one-service build replaces separate infrastructure; pricing checked against vendor docs, provisional $15-30/month plus OpenAI, not an approved charge. Docker client exists but local engine is unavailable, so CI has an independent container-build/import job. No account, paid service, public access or deployment created.
- **Status:** DO NOT MERGE YET. Complete focused practical evidence, obtain targeted real reviews and explicit bounded residual-risk/hosting authorization. Existing artifact hashes and failed historical results remain unchanged. No new milestone or evaluation program created.
- **Practical closeout:** Actual browser pass completed Home/User Guide, Course Tree, completed/desired selection, Planner, positive and missing-prerequisite Results, English/Arabic Advisor and safe syllabus abstention. The Advisor preserved Core ineligible and prerequisite 0112120; Arabic explicit 0142232 preserved prerequisite 0142210. Ambiguous follow-up asked for clarification. Compact Arabic/English navigation and RTL/LTR reflow checked at 400% zoom, then zoom restored to 100%; formal screen-reader speech remains deferred. Final frontend lint/types/build and 98 unit tests passed. No new paid calls; conservative aggregate remains $0.81038475/$5. Diagnostic servers stopped afterward.
- **Remote evidence:** Implementation 423f450 built/imported successfully in Linux CI run 50916424112. Regression checks passed through frontend build/audit; only Python pip-audit failed for the four known orjson advisories. Requested targeted reviews from Khaled and Abdullah with approved MVP scope and actual evidence: https://github.com/loplop05/Register-Guard/pull/60#issuecomment-7929161855. No approval or merge claimed.
- **Remaining decision at that time:** Railway connector is available but unconnected. A single consolidated request asks for workspace/project, protected-preview authorization up to $30/month hosting and a $1 cumulative provider cap within the existing $5 evaluation budget, plus a separate explicit orjson protected-preview risk exception expiring 2027-01-05. No response is approval. Missing V6/LR sources now limit their content only, per Ammar's approved narrowed MVP scope; independent targeted reviews, unresolved security disposition and hosting access still block release/deployment. The PR-only closeout below supersedes that earlier security/hosting request for Integration.

### 2026-12-22 - AM-81 - Finalize PR #60 security and approved MVP scope

- **Authorization/status:** Ammar accepted the current MVP as integration leader,
  owns completion of Khaled/Abdullah independent reviews, and authorized this PR's
  fix, publication and conditional Integration merge. No additional reviews,
  evaluation cycles, Railway work, deployment or new features are included.
- **Branch comparison:** Clean feat/openai-migration at a781de8 before edits;
  origin refreshed successfully. Integration is 34501cf; main is db11eaf. PR #60
  is open/Draft and mergeable, with no new teammate commits overlapping this fix.
  Its 91-file migration diff leaves contracts and deterministic Core unchanged.
  Existing latest reviews by khaledAlzeer and abdullahabutaleb both request changes
  on e4c986e. Acceptance of scope does not create their approvals.
- **Cause/fix:** Run 50917804932 passed every functional/frontend/container step
  and failed only pip-audit. orjson 3.13.0 has no fixed upstream release. Following
  https://trust.langchain.com/updates, requirements now use LangGraph 1.3.5,
  langgraph-sdk 0.4.17 and LangSmith 0.16.12, whose supported dependency is
  meteorjson 3.13.0. orjson was removed from the project environment; no installed
  package requires it. CI rejects its reintroduction and upgrades bootstrapped
  setuptools to >=84.1.0. No audit suppression or security exception is used.
- **Files:** requirements.txt, .github/workflows/release-validation.yml,
  docs/INTEGRATION_GATE_CHECKLIST.md, this roadmap and affected engineering memory.
  PR description is updated separately through GitHub. No teammate implementation,
  shared contract, academic rule, evaluated index or selector was edited.
  Full-PR diff inspection also removed trailing whitespace in the historical
  AM82_K2_K3_EVIDENCE_STATUS.md and an extra EOF blank line in test_runner.py;
  test behavior and evidence content are unchanged.
- **Exact local outcomes:** Project environment full pytest: 953 passed, 1 skipped,
  355 subtests passed in 32.38s. Fresh Python 3.11 environment: 953 passed,
  1 skipped, 355 subtests passed in 21.26s. The skip is the Windows/Linux command
  branch test. Frontend: 98 passed across 15 files. npm ci, lint, typecheck,
  build, compileall, pip check, git diff --check and real CourseTree browser
  regression pass. Clean and project pip-audit both find zero known vulnerabilities;
  npm production audit finds zero vulnerabilities. The existing 765 kB frontend
  build warning is non-blocking. Optional local Transformers was upgraded to
  5.27.1 after its newly reported advisory; no application requirement was added.
- **Security/academic limits:** Evaluated index and active selector fingerprints
  match their pins; candidate remains inactive. Synthetic data and Core-only
  eligibility, source-specific fail-closed publication, public-output allowlists,
  authentication, privacy and rate/spending controls remain intact. Keep
  content_release=review_pending. Historical failed evaluations remain unchanged.
  No paid call or added evaluation phase; conservative prior bound stays
  $0.81038475/$5. Meteorjson is an upstream-supported interim replacement; its
  published maintenance horizon is 2027-05-31 and needs normal future tracking.
- **Team impact/teaching:** Existing graph/API inputs -> supported JSON dependency
  and unchanged deterministic rules -> the same validated results. Full synthetic
  tests verify Core, Advisor, LangGraph and Knowledge together; frontend/browser
  checks verify display behavior. Teammates do not need source or contract edits.
- **Merge recommendation/next:** Exact-head CI is triggered by publication.
  DO NOT MERGE YET while actual required owner approvals remain absent. Ammar
  handles those existing requirements personally; none were requested or bypassed.
  Once mandatory checks and genuine approvals pass, mark ready, merge only this
  PR into integration/Ammar and verify both merge parents and the resulting tree.
  Hosting decisions are outside this Integration closeout and are not its blocker.
- **Verified CI closeout:** Run 51136759217 on 27e7be7 completed successfully:
  regression (including pip-audit and npm audit) and Linux image build/import
  both PASS. Full-PR diff check PASS after the formatting cleanup; working tree
  clean after publication. This documentation-only status commit triggers the
  same checks; the final exact-head result is recorded on PR #60. Latest actual
  reviewer states are still CHANGES_REQUESTED for both owners; no review request,
  dismissal, fabricated approval, ready mutation or merge was performed.
  Integration remains 34501cfea01481f80f3a3e3a98de9c46f76ea53f. Minimum remaining
  action: genuine approvals for the final head, handled by Ammar, then the
  already-authorized conditional merge and integration-commit verification.

### 2026-12-24 - Final release handover - RG-F01 to RG-F03

- Khaled coordinates the implementation on feat/openai-migration under Ammar's December 24 handover. [Tracker #61](https://github.com/loplop05/Register-Guard/issues/61) records the full scope. PR #60 baseline da7baa6, Integration 34501cf, main db11eaf. Prior approvals cover the baseline only.
- Real offline Edge checks reproduced generic plan feedback, credit-target clarification and missing hypothetical focus. Fixed deterministic routing, credit proposals, Arabic academic intent and plan snapshot invalidation. Focused checks passed 89 and 56, with overlapping coverage. See [progress](docs/final-release/04_PROGRESS.md) for actual observations and corrected test failures.
- Live evaluation awaits Ammar's current ledger and applicable source scope. Keep review_pending and obtain new independent reviews and genuine product acceptance before merge. Next verify browser replay and implement RG-F04.

### 2026-12-24 — RG-F02–F12 offline implementation checkpoint
- PR #60 implementation `406676b` adds validated NDJSON, Stop, plan and comparison fixes, bilingual introduction and safe schedule refusal. Pages deployment is manual on the candidate. See [tracker #61](https://github.com/loplop05/Register-Guard/issues/61) and [evidence](docs/final-release/04_PROGRESS.md).
- Local regression passed 971 Python tests with 355 subtests and one Linux-only skip, plus 100 frontend tests. Both builds, audits, lint and typecheck passed. Paid checks await Ammar's ledger and source-transfer scope. Verify CI, fresh reviews, external deploy settings and acceptance before Integration.

### 2026-12-24 — RG-F03/F08 offline acceptance and stream cleanup
- Continued from 0954aeb. Verified paced mobile Arabic preview, midstream consent and selection changes, compound ambiguity, parallel real HTTP session isolation and the Guide. Corrected its bilingual messaging/publication explanation.
- Reproduced and corrected retained first-turn sessions after disconnect/timeout. The stream now registers owned session cleanup. Tests require both worker termination and session removal. Six focused stream checks passed.
- Final backend 973 passed, 355 subtests, one Linux-only skip. Frontend 101 passed with one worker after the concurrent attempt failed 20 cases under contention. Original assertions/time limits retained. Both builds, audits, lint, types, compile and dependency checks passed. See [progress](docs/final-release/04_PROGRESS.md) for limitations and exact next actions.
- Checkpoint CI 51604367226 passed including Linux image build/import. Newly published head CI belongs in [tracker #61](https://github.com/loplop05/Register-Guard/issues/61). Live checks await Ammar's reconciled ledger and transfer scope. Fresh independent review, product acceptance and deployment settings remain open. No merge or deployment.

### 2026-12-25 — RG-F03/F04/F08/F09 review remediation
- PR #60 now guards each turn against stale cancellation, preserves the last accepted browser revision and validates ordered NDJSON. Extended the compact header breakpoint to 375 px. Real loopback race and Edge continuity checks passed. Local regression passed 979 Python tests, 355 subtests, one Linux-only skip and 116 frontend tests. Both builds and audits passed.
- See [evidence](docs/final-release/04_PROGRESS.md) and [tracker #61](https://github.com/loplop05/Register-Guard/issues/61) for CI, re-review and remaining live acceptance gates.

### 2026-12-25 — RG-F03/F04/F05/F09 revision race
- Reproduced Abdullah's 410 on 8c77828. Admission ordering now rejects superseded workers with 409 and preserves the accepted course and graph checkpoints. The real HTTP replay, cancellation, recovery, plan changes, reset and expiry tests passed.
- Local regression passed 987 Python tests, 355 subtests, one Linux-only skip and 117 frontend tests. Both builds and audits passed. Ammar authorized up to $4 additional. Missing backend credentials block live acceptance. See [evidence](docs/final-release/04_PROGRESS.md) and [tracker #61](https://github.com/loplop05/Register-Guard/issues/61).

### 2026-12-25 — RG-F02–F11 readiness ordering and live acceptance
- Fixed the pre-admission race on `a0b3835` using ingress order and validated ownership. Real HTTP tests preserved the newer revision across both endpoints. Live bilingual summaries now include verified prerequisites. Live streaming and Stop passed.
- Local regression passed 1,000 backend tests, 355 subtests, one platform skip and 117 frontend tests. Both builds and audits passed. Conservative live usage settled at $0.005189. See [evidence](docs/final-release/04_PROGRESS.md) and [tracker #61](https://github.com/loplop05/Register-Guard/issues/61) for CI, independent review and remaining decisions.

### 2026-12-26 — RG-F02–F12 mixed transport and product review
- Khaled reports Ammar's subsequent delegation for product acceptance and release coordination, subject to independent review and repository permissions. Repository merge and deployment controls remain in force.
- Reproduced the held JSON to stream 410 on `9181040`. Both transports now share revision acknowledgments and bounded recovery. Restored Arabic status and prerequisite explanations, individualized alternatives and early verified Catalog previews. Focused diagnostic 92.5/100. Conservative incremental spend $0.00609650 with zero reservations.
- Windows passed 1,007 tests, 355 subtests, one Linux-only skip and 118 frontend tests. Builds and audits passed. See [evidence](docs/final-release/04_PROGRESS.md) and [tracker #61](https://github.com/loplop05/Register-Guard/issues/61) for exact-head CI and review. Integration and main remain blocked on independent review and repository/deployment gates.

### 2026-12-26 — AM-10 — Repository protection and authorized integration closeout

- Ammar authorized Integration merge and explicitly included historical branches. PR #60 merged at `89ca509ac814de8ac4144970525006f078324fb8` from `5b1928ab28d49a821306e9e5cd4155e2016191f2`; both parents and identical tree verified. Main remains `db11eafd30acf285f469426eefadfc954a6a0dbb`.
- Protected main/Integration with one independent approval, stale/last-push review controls, resolved conversations, strict Actions regression/image checks and admin enforcement; disabled force pushes/deletion. Pages workflow disabled and integrated trigger manual only; zero repository hooks; one Railway workspace with zero projects. No deployment, new access grant or paid call.
- Local Windows verification: 1007 Python passed, 1 Linux-only skip, 355 subtests; 118 frontend tests in 15 files; lint, types, build, compile, pip check and zero-finding pip/npm audits. Exact candidate CI 51955092953 passed; post-merge Integration CI 51986887629 passed both jobs. Real loopback health/61-course catalog, positive/negative Core decisions and built frontend asset smoke passed; owned processes stopped, zero provider calls.
- Individually reviewed six historical tips. Preserve current product/data/configuration and newer docs while retaining original histories; restore UI Director skill and archive the November planning spec. All 69 remote tips are ancestors of the proposed consolidation. No teammate branch/history changed. See `docs/review/AM10_INTEGRATION_CLOSEOUT_20261226.md` for per-branch decisions and exact evidence.
- Status: INTEGRATED / MAIN PENDING. Historical consolidation still needs its protected PR CI and genuine independent approval; no bypass or fabricated review. Prepare the final main PR after refresh, keep tracker #61/draft release open, and obtain explicit main-merge authorization.

### 2026-12-26 — AM-10 — Final owner-authorized merge execution

- Ammar explicitly approved final Integration/main merge and the temporary review-only exception after GitHub returned 405 for the last-pusher approval rule. This is owner approval in the conversation, not a fabricated GitHub reviewer submission. No reviewer approval was dismissed or invented.
- Final documentation is included in PR #62 before merge. The application/data/contracts/dependency/workflow tree remains identical to reviewed candidate 5b1928a and Integration 89ca509. Existing local verification: 1007 Python passed, 1 platform skip, 355 subtests; 118 frontend passed; lint/types/build/compile/pip check and both audits passed. New exact-head CI must pass before merge.
- Execution: merge #62 into Integration; restore the exact original review protection immediately; refresh/verify all historical branch ancestry and merge tree; merge #63 into main only after its updated-head checks pass; restore main review protection immediately; verify final CI, runtime and no deployment. Record actual resulting SHAs in tracker #61 and the v1.0 release record. Do not infer successful merge or publication from this pre-execution record.
- Scope: close the restricted v1.0 MVP. Prior LR coverage failures, approved K3/formal screen-reader deferrals and source-specific academic publication limits remain historical limitations. No new paid calls, public hosting or protected source transfer. Teammates update their own branches after main is verified.
