# Final release — living evidence log

**Initialized:** 24 December 2026 | **Owner:** Khaled | **Tracker:** [#61](https://github.com/loplop05/Register-Guard/issues/61)

## Baseline snapshot
- GitHub PR #60 inspected 24 Dec: open, ready, mergeable, unmerged; head `da7baa66621b85283d03cbb30a85164e018f0598`; base `integration/Ammar` at `34501cfea01481f80f3a3e3a98de9c46f76ea53f`.
- Official APPROVED reviews by Abdullah (22 Dec) and Khaled (23 Dec) for exact head; recheck review validity after changes. Review records inspected directly; no new CI/test execution by package author.
- [Baseline CI](https://github.com/loplop05/Register-Guard/actions/runs/51137413186) reported successful by PR and reviewers. 953 Python passed, 1 skip, 355 subtests, 98 frontend; clean audits and builds. Main last reported `db11eafd30acf285f469426eefadfc954a6a0dbb`; refresh.
- Last reported cumulative paid-evaluation conservative bound $0.81038475 / $5; actual current ledger unknown. No paid evaluation performed for this package.
- Current limitation: old approvals do not establish the newly requested answer-quality/streaming acceptance. No implementation changes made in this package.

## Current task evidence
| Task | State | Evidence / next action |
|---|---|---|
| RG-F01 | PASS | Refreshed exact baseline, PR approvals, CI and real offline browser behavior. Paid checks blocked pending ledger. |
| RG-F02 | BLOCKED | Ammar authorized up to $4 additional. Live quality checks require backend credentials. |
| RG-F03 | PASS | Actual in-flight consent revocation and changed completed/desired selections invalidate stale responses. Fresh HTTP snapshot and parallel isolation verified. |
| RG-F04 | BLOCKED | Desktop and paced mobile rendering, Stop, timeout and new-session cleanup verified offline. Live provider stream pending. |
| RG-F05 | BLOCKED | Synthetic graph isolation verified. Actual Luna trace requires backend credentials. |
| RG-F06 | PASS | Approved narrow MVP boundaries preserved. Evaluated hashes and V6 admission reverified. Historical coverage limitations remain. |
| RG-F07 | BLOCKED | Remaining offline browser cases passed. Live judgments and Ammar acceptance outstanding. |
| RG-F08 | PASS | Guide, ambiguity, keyboard, RTL/mobile and existing Planner/CourseTree evidence verified. Formal speech certification remains deferred. |
| RG-F09 | BLOCKED | Offline limits and cleanup checked. Live accounting awaits a configured provider. |
| RG-F10 | IN PROGRESS | Local review corrections passed. Check current SHA and CI in #61. |
| RG-F11 | BLOCKED | Abdullah requested changes on 8c77828. Targeted re-review and Ammar acceptance required. |
| RG-F12 | BLOCKED | Pages manual on candidate. External deployment settings need Ammar's confirmation. Branch metadata reports protected=false. |
| RG-F13 | BLOCKED | Await live acceptance, independent changed-scope review and Ammar's product decision. |
| RG-F14 | BLOCKED | Depends on verified Integration and authorized release gates. |
| RG-F15 | IN PROGRESS | Resumable evidence saved. Keep tracker open until verified main. |

## 24 December 2026 — RG-F01–F03

Refreshed `feat/openai-migration` at `da7baa66621b85283d03cbb30a85164e018f0598`, Integration `34501cf`, main `db11eaf`. PR #60 open, ready and mergeable with baseline approvals and CI run 51137413186. Tracker #61 assigned to Khaled. Branch protection details and external deployment settings require owner verification before merge.

Offline startup used the existing Python runtime, disabled credentials/dotenv, loopback socket guard, evaluated index, V6 and protected local pilot. Backend 8023, Vite 4193. Edge selected five completed and five desired courses. Exact Core statuses eligible, ineligible, eligible, ineligible, ineligible. Six single-response JSON requests took 433, 148, 296, 374, 165 and 360 ms end to end (median 328 ms). Arabic feedback only listed selections, English 15-credit request asked for a course, hypothetical follow-up asked for a course despite prior focus. These are offline browser observations. No paid calls. Ammar must supply a reconciled shared ledger and applicable transfer scope before live checks.

Local changes route feedback and credit requests through fresh Core checks, preserve conditional results and recognize fresh Arabic outcomes. Focused Advisor and Knowledge tests passed 89. Snapshot changes now discard old course focus and graph state, retaining the eligibility question type only while consent continues. Initial regression caught three course-switch failures and one incorrect test expectation about a completed prerequisite. Corrected them and reran 56 Advisor/HTTP tests successfully. Next verify browser replay, implement safe incremental transport, and exercise the graph.

## 24 December 2026 — Resumable offline checkpoint

**Implementation** `406676bb1b8815e94a883ba4421149ce3a1b3d0a` on `feat/openai-migration`, following `a9d61103f7031397db7fe5a317ada0842103cf38`. PR #60, tracker #61. The following evidence applies to the implementation tree, before this documentation update. No paid calls, new ledger or external source transfers. Current shared balance unknown.

- **RG-F02–F03, A01–A08, A10–A11.** Edge replayed the six baseline turns with the same synthetic plan. Feedback separated eligible choices from missing prerequisites. The proposal reached 15/15 credits with five jointly checked courses. A blocked course retained its focus through Arabic follow-ups and the hypothetical identified Algorithms without changing the saved plan. The comparison follow-up initially lost the pair. After correction, 0112220 was eligible and 0112212 ineligible, with 0112220 missing. Removing 0142232 in Planner and returning to Advisor produced a new session and omitted it from the next feedback. Mixed-language prerequisite lookup identified 0142210. The Arabic credit proposal acknowledged missing difficulty ratings.
- **RG-F04–F05, A16–A18.** The original JSON endpoint remains available. Opt-in NDJSON sends progress, verified units and a terminal response or error. Raw model arguments stay buffered. A synthetic streamed model exercised the real LangGraph lookup and answer tools with validated Catalog output. Edge saw incremental network frames and visible early content on two of six desktop turns. Other turns completed too quickly to show a separate preview. Offline end-to-end times were 633, 675, 569, 730, 475 and 619 ms (median 626, range 475–730), versus baseline median 328 ms (148–433). The replay included additional browser observation overhead. No live latency or speedup claim. Mobile Stop retained the draft, restored focus and allowed a new request after reload. Synthetic cancellation settled the reservation without retry. Live upstream cancellation, accounting and mobile preview timing remain unverified.
- **RG-F06–F09, A09, A12–A15.** No-plan eligibility requested consent. The local 0114150 pilot returned English outcomes (active page 1, recorded original page 2) and Arabic topic follow-up (1/1). Exam dates and instruction injection were refused. A greeting initially returned a generic error and now gives a concise Arabic introduction. Edge passed CourseTree pointer and keyboard selection, five-course Planner eligibility, Arabic RTL at 390×844 (375 px document width), labeled composer and Tab to Send. HTTP checks rejected cross-origin requests, forged status and another actor's conversation. The local six-turn limit interrupted an extra attempt. Subsequent checks used a fresh window. No independent academic review or provider quality score is inferred.
- **Knowledge.** Evaluated index `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`, selector `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`. V6 admission verified 399 records, 56 candidate-content profiles and five profile-only entries. Candidate index inactive. Local readiness configured, messaging available, Knowledge verified, provider credentials disabled, `content_release=review_pending`.
- **RG-F10–F12.** Python 3.11 isolated `.venv`, `python -m pytest -q -rs --tb=short` initially found a first-opt-in comparison regression. Preserved the public pair only on first opt-in and recomputed against the new plan. The 160 affected tests passed, then **971 passed, 355 subtests, 1 Windows skip** (Linux executable invocation in tests/qa/test_npm_command.py). Frontend `test:unit` **100 passed**. Lint, typecheck, Python compilation, pip check, pip-audit, npm audit --omit=dev, production build, 61-record Pages export, Pages build and Git whitespace checks passed. Vite reported a bundle-size warning. Docker unavailable locally. Pages deployment is manual, with both builds in validation. No deployment triggered.

**Resume:** Keep the private report untracked. For offline work use the existing local offline guard and verified runtime on 8023, with the local Vite proxy on 4193. Check PR #60 head, CI and reviews first. Finish the remaining mobile preview, midstream plan invalidation, Guide, ambiguity and isolated parallel-session checks using synthetic inputs. Ammar must provide the reconciled ledger and permitted transfer scope before any live batch. Obtain independent review and Ammar's explicit product decision. Confirm branch protections and external automatic deployment settings before any merge. Only then proceed through Integration smoke/CI and the protected main PR. Keep #61 open.

## 24 December 2026 — Continued offline acceptance and cancellation correction

Resumed from `0954aeb98448a851e0d46df399371cc5d156f8e1` without repeating the original development. Refreshed remote refs, PR discussion, tracker and reviews. No newer teammate commits, ledger or applicable transfer confirmation found. Both baseline reviews remain historical; Abdullah's changed-scope review is requested. [Checkpoint CI 51604367226](https://github.com/loplop05/Register-Guard/actions/runs/51604367226) passed regression/security, production and Pages builds, and Linux container build/import.

**Completed now**
- **A08 / A17.** Edge 159.0.4402.78 revoked plan consent during an arriving response. Preview and old transcript disappeared, late delivery stayed discarded, and the next payload omitted the plan and old conversation ID. A second case navigated away during a response, changed completed courses to `0112120` and desired courses to `0112212`, and returned to Advisor. The next request contained exactly those selections in a new conversation. A frontend regression also delivers old content and completion after gateway replacement and verifies that neither appears.
- **A16.** At 390×844, Arabic text, labels, seven-digit IDs and verified preview rendered before completion with no horizontal overflow. The private browser harness paced original NDJSON frame delivery to exercise the intermediate state reliably. Unpaced responses sometimes coalesced, with an earlier observer recording a brief preview and another attempt observing none. This is offline transport/UI evidence, not a live-provider streaming claim. Early harness navigation, node serialization and base64 decoding errors were corrected in the private harness. Original attempt artifacts remain preserved.
- **Guide / A09.** The real Guide completed, restarted and switched to Arabic without practice POSTs. Its Advisor note incorrectly coupled messaging to academic publication approval. English and Arabic now explain operator/access requirements separately from academic permissions, plan consent and Core authority. The regression checks all three boundaries. A compound ambiguous reference requested the specific course.
- **A15.** Two simultaneous real HTTP requests with separate same-origin cookie jars and different synthetic plans returned `eligible` and `ineligible` for `0112220`, respectively. Reusing the first conversation from the other session returned 410. No provider was used.
- **A17 / A18 defect and fix.** Stronger disconnect/timeout tests first reproduced two failures: the worker stopped but its newly allocated first-turn conversation remained in memory. A cancellation callback now binds the owned conversation to its stream. Both the HTTP exit and worker exit perform idempotent cleanup, including cancellation before registration. The tests exercise the actual runtime session store and require the worker to stop and the new session to disappear. Six focused stream/provider checks passed. A test-only timeout was changed from 50 ms to one second after contention allowed it to expire before the test worker started. The production 30-second deadline is unchanged.

**Final verification**
- Python 3.11 isolated `.venv`, `python -m pytest -q -rs --tb=short`: **973 passed, 355 subtests passed, one Linux-only skip** after the cleanup correction.
- Frontend `npm run test:unit --prefix frontend -- --maxWorkers=1`: **101 passed in 15 files**. The earlier concurrent attempt had **20 failed / 81 passed**, including five-second timeouts under contention. The rerun retained all cases, assertions and original time limits. The changed Advisor/Guide tests separately passed 19 cases.
- Lint, typecheck, production build, 61-record static Core export, Pages build, compilation, pip check, zero-finding pip-audit, zero-finding npm production audit and Git whitespace checks passed. Vite still reports its existing large-bundle warning. Frontend build results apply to the final frontend tree; the subsequent correction affected backend cancellation only.
- Evaluated index and selector still match the approved hashes. V6 SHA256 `2453c4d305d5e6117443b87aebac6bb97c8edbf3ccec474999ad201d8ea3591d`, 399 admitted records, 61 profiles (56 candidate-content and five profile-only). Candidate inactive. Current offline readiness reports messaging available, Knowledge verified, missing provider credentials and `content_release=review_pending`. The preserved untracked authorization report retains SHA256 `EF0F315800C28879065AEE0CC57DAE695158F053E428930C0D926C19FE9ECA70`.
- GitHub branch metadata reports `protected=false` for main, Integration and the feature branch; the repository rulesets list is empty. Direct main protection inspection returned 403 with this connection. No settings were changed. Pages is manual in the candidate; external automatic deployment settings remain unverified.

**Reproduce offline locally** — run each block from the primary repository, in separate PowerShell terminals. These commands disable provider credentials and external Python socket connections for acceptance. They use existing protected local settings without printing secrets.

```powershell
Set-Location C:\Users\LOQ\Desktop\RegisterGuard-Workspace\RegisterGuard
. .\.luna-preview-local\offline.ps1
& ..\RegisterGuard-Runtime\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8023 --no-proxy-headers --no-access-log
```

```powershell
Set-Location C:\Users\LOQ\Desktop\RegisterGuard-Workspace\RegisterGuard\frontend
node .\node_modules\vite\bin\vite.js --host 127.0.0.1 --port 4193 --strictPort --config vite.rg08.launch.8023.local.config.ts
```

Website `http://127.0.0.1:4193/`. Private reproducible browser/HTTP probes and sanitized outcomes are in the existing protected `RG-Final-20261224-165852` directory. No new ledger, paid call, protected transfer, deployment or merge.

**Exact next actions**
1. Verify this publication's SHA and CI/container jobs through PR #60 and tracker #61. Earlier checks are identified above. Do not repeat completed local suites without a new failure or change.
2. Ammar supplies the authoritative reconciled ledger, outstanding reservations and applicable source-transfer permission. Then Khaled runs the minimum approved real Luna cases for helpful bilingual answers, Agent tools, streaming, cancellation and accounting. The 90/100 diagnostic remains unscored.
3. Abdullah independently reviews the final changed scope. Ammar confirms product acceptance and external deployment/protection policy. Existing approvals do not cover these new changes.
4. When those gates pass, use the authorized PR workflow for Integration, verify its actual tree/runtime and CI, then the final Integration-to-main PR. Keep main synchronization and tracker closure pending until the main release is verified.

## Verified implementation CI — 91e093b

[CI run 51664689716](https://github.com/loplop05/Register-Guard/actions/runs/51664689716) completed successfully on `91e093bfef0f20a78fb95084df64b34bc97ea715`. Both regression/security and preview-image jobs passed, including Linux Docker build and hosted import. The Linux backend log reports **974 passed and 355 subtests**, accounting for the local Linux-only skip. All frontend checks, both build modes and zero-finding audits passed. This final status correction changes documentation only. Verify its publication SHA and checks through PR #60 and tracker #61 before any merge.

The remaining gates are external: reconciled budget/reservations and source-transfer confirmation for the minimum live Luna batch, independent changed-scope review, Ammar's product acceptance and confirmation of external deployment/protection policy. No additional offline development is planned without a new defect or review finding.

## 25 December 2026 — PR #60 review corrections

Abdullah's [review](https://github.com/loplop05/Register-Guard/pull/60#pullrequestreview-6501241519) requested changes on `78f9420`. The original [CI](https://github.com/loplop05/Register-Guard/actions/runs/51665231984) passed that checkpoint. The review remains open for the corrected candidate.

- **RG-F03/F09.** Reproduced a real loopback HTTP race using a barrier before registration. The newer turn returned 200, then closing the older stream caused 410. The worker now stages a copy under the session lock, checks cancellation before commit and rolls back only its own version. First-turn cleanup, cancellation before registration, during work, after completion and after a newer turn passed. The HTTP replay retained the newer course focus. Graph turns resume from the committed checkpoint.
- **RG-F04.** The gateway previously cleared the conversation ID on send, accepted a null completion followed by a valid one and displayed duplicate content. It now commits only after validation, ignores superseded callbacks and clears expired sessions on 410. NDJSON uses contiguous sequence numbers starting at 1, a checking event first and one terminal event. Duplicate positions, gaps, invalid payloads, truncation and trailing events fail. Identical text at different positions remains valid. The JSON route retains its existing contract.
- **A17.** The first Edge Stop replay retained the conversation ID but followed the stopped course when the server had already finished. The browser now echoes the last accepted `X-RG-Advisor-Revision` on the next stream. The server retains one prior snapshot for an unread completion. Both Stop and simulated transport loss after a real response preserved Data Structures focus instead of switching to Machine Learning. The browser probe delayed delivery or discarded the response. No live provider was used.
- **RG-F08.** Edge 159 measured header overflow at 341 px (9 px English and 16 px Arabic) and at 350 px (7 px Arabic). Extending the existing compact rules to 375 px removed overflow at 13 widths from 320 through 1440 px in both languages. Escape closed the menu. Arabic mobile preview with paced frames, changed selections, consent revocation and ambiguity passed. Concurrent synthetic sessions first hit the six-turn limit (429), then returned distinct Core results in a fresh window. Cross-session access returned 410.
- **RG-F10.** Local Python 3.11 passed 979 tests and 355 subtests with one Linux-only skip. Frontend passed 116 tests with one worker. Focused runs included 219 backend, 10 cancellation and stream checks and 49 frontend tests, with overlapping cases. Lint, typecheck, compilation, dependency consistency, pip-audit, npm production audit, both builds and whitespace checks passed. Vite reported its existing bundle-size warning. The evaluated index and selector matched, V6 retained 399 records across 61 profiles, the candidate stayed inactive and readiness reported `review_pending`.
- **Remaining gates.** Check the new PR head and CI in #61. Abdullah must independently review the changes. Ammar must supply the reconciled ledger, reservations, applicable transfer scope and protection/deployment policy. Then run the minimum authorized live acceptance and obtain Ammar's product decision before Integration, Integration smoke/CI and the protected main PR. No paid calls or source transfers occurred. Pages is manual on the candidate.

## 25 December 2026 — Conversation revision ownership

Abdullah's [review](https://github.com/loplop05/Register-Guard/pull/60#pullrequestreview-6506872773) on `8c77828` reproduced a lost revision. The local HTTP regression reproduced the same 410 after the older worker overwrote the newer course. The corrected replay starts at 0112212, holds 0112220 before registration, commits 0142232 and releases the older worker. The older stream ends in 409. The accepted revision still answers the next prerequisite question with 0142210.

- **Ordering.** After access, validation and rate/concurrency admission, the server assigns a monotonically increasing ticket under the store lock before dispatching the worker. A newer valid admission supersedes earlier requests even if it later cancels. A rejected request cannot acquire ownership. Both JSON and streaming turns share the same order.
- **Commit.** A worker checks its ticket before processing and atomically checks session identity, ticket, cancellation and deadline at commit. An obsolete worker cannot publish, expire or reset another turn. A stale reset carrying a revision receives 409. An absent or unauthorized session receives 410. First-turn cleanup is limited to the newly allocated session. Disconnect rollback checks the exact committed instance and ticket.
- **Recovery.** A generated revision can reach the server before the browser accepts the terminal event. The browser sends the last validated revision on follow-up and reset. A fresh admission can recover the immediately preceding snapshot when the latest reply was lost. Recovery never grants an older worker a new ticket. The browser ignores superseded completions and keeps the accepted ID and revision on 409. A 410 clears expired context.
- **Graph and plan.** Each continuing graph turn forks the bounded in-memory checkpoint store. A concurrent LangGraph test retained only the first, newer and follow-up messages. Tests also covered delayed admission, disconnect, newer cancellation, rapid requests, changed selections, consent withdrawal, reset, expiration, turn limits and legacy JSON.
- **Offline verification.** Windows Python 3.11 passed 987 tests and 355 subtests with one Linux-only skip. Frontend passed 117 tests with one worker. Focused suites included 222 backend checks before the final concurrency cases, nine race checks and 36 frontend checks. Lint, typecheck, compilation, dependencies, Python/npm audits, production and Pages builds and whitespace passed. Vite reported its existing size warning. Edge verified Stop and simulated response loss. The first mobile attempt showed an error on the second request. The repeat passed Arabic preview with paced frames, consent revocation, ambiguity and Guide. The evaluated hashes matched, the candidate remained inactive, V6 retained 399 records across 61 profiles and readiness reported review_pending.
- **Evaluation authority.** Ammar confirmed up to $4 additional within the $5 cumulative ceiling. The historical conservative bound of $0.81038475 is historical only. A separate private preflight record documents zero new calls, reservations or spend. The shared ledger was unavailable. The primary backend environment, process, user and machine settings lacked an OpenAI credential. Live Luna streaming, quality and costs remain blocked by credential provisioning. Apply the lower available cap through the existing persistent reservation mechanism before live calls. Restrict transfers to authorized public Catalog material and synthetic inputs. Protected sources remain local.
- **Next.** Check CI and the exact candidate in tracker #61. Abdullah must re-review the corrected SHA. After secure backend credential provisioning, run the minimum authorized live cases and obtain Ammar's product acceptance and confirmation of repository protections and external deployment policy. Pages remains manual on the candidate. Verify Integration and then main through their approved PR workflows. Keep #61 open until verified main.

## Decision and limitation record
- 22 Dec approved narrower MVP: focused bilingual pass and targeted reviews; exhaustive K3/repetitions and formal screen-reader certification deferred. Mandatory academic correctness, privacy, security, accessibility basics and branch protection preserved.
- Historical LR01 / LR33–36 coverage or repeatability failures remain historical failures. Khaled's final review approved guarded source scope, not unrestricted V6/hosted publication. LR23 retrieval section 03 vs citation section 02, LR32/LR36 project page 1 vs original page 2, as documented in review; do not conflate these locators. Verify source-specific approval before expanding content.
- Handover scope includes answer quality, streaming, current plan awareness and Agent flow. Proposed evaluation weights/90 target are diagnostic, not an already agreed numeric gate.

## Append-only milestone template
```
Date / task ID / exact SHA:
State: OPEN | IN PROGRESS | PASS | FAIL | BLOCKED | DEFERRED (authorized only)
Change / decision:
Evidence (command, result, PR or public-safe reference):
Remaining issue / owner / next action:
```
Update the table to current state and append one compact entry per meaningful milestone. Link the GitHub tracker to verified evidence. Never store keys, private academic source files, personal information or raw protected transcripts here.

## Final report (complete only when verified)
- Feature PR / final candidate SHA:
- Integration PR / resulting SHA:
- Main release PR / resulting SHA:
- Advisor acceptance / before-after / streaming and plan-sync evidence:
- Agent/Core / Knowledge evidence and limitations:
- Tests / audits / CI / build:
- Actual live spend and latency measurements:
- Required reviews / Ammar acceptance:
- Automatic deployment status / no-deployment confirmation:
- Remaining blockers / limitations:
- Final status:
