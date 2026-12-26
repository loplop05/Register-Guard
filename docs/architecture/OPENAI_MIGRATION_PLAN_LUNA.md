# RegisterGuard — OpenAI migration plan

**Approved model decision (2026-12-19):** GPT-6 Luna (`gpt-6-luna`) is the sole production LLM. No automatic escalation or alternate LLM fallback. Use `none` for structured classification, extraction, routing, and evidence selection; use `medium` only for final Advisor answer drafting. KnowledgeAPI generation and overview recovery use `none`. Ammar approved synthetic live evaluation up to the shared $5 cap on 2026-12-19; the initial run and subsequent provider compatibility smoke are recorded below. Official model reference: https://developers.openai.com/api/docs/models/gpt-6-luna .

**Project-scope source authorization (2026-12-19):** Ammar, the project integration lead, explicitly confirmed that all academic sources currently included in RegisterGuard—including syllabi, study plans, prerequisite rules, course descriptions, learning outcomes, academic documents, source repositories, and all RG08 Knowledge index content—are authorized within the approved project scope for storage, indexing, retrieval, processing, citation, transmission to OpenAI, synthetic live evaluation, and release. This records permission only. It is not K2/K3 reviewer evidence, does not permit real student records, and does not represent independent academic quality acceptance.

Version 1.4 | 20 December 2026 | Authorization record reconciled; synthetic acceptance gates and independent review remain open

## AM-81 execution update — 2026-12-20

The unified synthetic acceptance matrix completed **100/100** scenario runs across LA01–LA40 and LR01–LR40. It used 123 provider calls and settled **$0.026223**; the full-run conservative bound was **$0.556223 of the shared $5 cap**. Follow-up LR diagnostics used 8 calls and settled **$0.00160812**. The highest conservative bound reported after those diagnostics was **$0.73239075 of $5**.

Public API schema, worker completion, session isolation, no-unapproved-academic-payload, Knowledge privacy boundary, candidate-index inactivity, provider usage, budget, and pinned-artifact checks passed. LR source-support and result-stability findings remain unresolved; claim-level grounding and independent K2/K3 review are blocked. GitHub currently has no submitted reviews on PR #57/#58. Keep `content_release=review_pending`. Do not merge or enable student-facing academic answers.

The sanitized full report is outside the repository at `C:\Users\ammar\AppData\Local\Temp\registerguard-luna-matrix-1797718053.json`. Legacy runbooks that name Ollama or DeepSeek describe historical local experiments; they are not current setup instructions or a runtime fallback.

## Objective and scope
Replace Ollama/DeepSeek as the runtime language model with the OpenAI Responses API. Preserve all current product workflows, academic rules, contracts, UI, retrieval artifacts and deterministic fallback. OpenAI is the sole production LLM provider; Python remains the eligibility authority. No new features, curriculum changes, embedding migration or framework rewrite in this release.

## Phase 0 — Baseline and discovery (complete)
- [x] Fast-forward `feat/openai-migration` from `db11eaf` to `origin/integration/Ammar` at `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640`, including PR #53. Preserve the three supplied architecture documents; no direct edit to main.
- [x] Audit provider call sites, prompts, validators, dependencies, readiness, frontend contracts, and frozen Knowledge path. No open PRs were reported by the refreshed GitHub search.
- [x] Run Python 3.11.8 `.venv/Scripts/python.exe -m pytest -q`: **846 passed in 15.02s** on the exact aligned tree.
- [x] Install frontend dependencies with `npm ci` from the existing lockfile in an isolated temporary copy because an active workspace Vite/esbuild process held `esbuild.exe`. Installation: **168 packages, 0 vulnerabilities**. Frontend: **97/97 tests**, lint passed, typecheck passed, production build passed with the existing >500 KB bundle warning. A first isolated test copy omitted the two root plan CSVs; after copying those tracked files into the test snapshot, all 97 tests passed. The workspace lockfile and active Vite process were left intact.
- [x] Verify the installed environment: Python 3.11.8, `openai==3.60.0`, `langchain-openai==1.8.5`; the latter declares `openai>=2.45.0`. The installed OpenAI SDK types include `gpt-6-luna` for Responses. The official SDK release list shows 3.74.1 as latest on 2026-12-19; retain the already compatible environment pair unless implementation checks find a capability gap.
- [x] Record frozen RG08 pins: index `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`; selector `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`. Candidate index remains inactive.

## Phase 1 — Shared provider boundary (Ammar, with owner coordination)
- [x] Implement one shared OpenAI provider module and keep `ChatOpenAI` as the existing LangChain bridge. Pin `openai==3.60.0` and `langchain-openai==1.8.5` directly; do not upgrade unrelated dependencies. Model ID is fixed to `gpt-6-luna`; reject a different configured model.
- [x] Centralize backend-only credentials, Responses configuration, stage reasoning, 30-second end-to-end deadline, bounded application retry, usage accounting, cost reservations, and safe error categories. SDK retries remain disabled.
- [x] Set stage reasoning centrally: `none` for structured classification/extraction/routing and KnowledgeAPI generation/recovery; `medium` for final Advisor drafts. Use at most 1,200 output tokens for Advisor drafts and 512 for Knowledge calls.
- [x] Use application-owned session history, bounded context and `store=False` where supported. Send only necessary course IDs, preferences, verified tool outputs and evidence; no student names, numbers, transcripts or secrets.
- [ ] Verify provider retention and university approval before any real-student use. The live run used synthetic student facts only and does not satisfy this separate gate.
- [x] Use existing output schema with strict structured outputs where compatible. Validate parse/schema outcomes, course IDs, claims and evidence. Never let model output overwrite Core results. Use application-controlled, allowlisted tool dispatch only where the existing workflow needs it.
- [x] Enforce one 30-second deadline across intent routing, tool calls, drafting, Knowledge generation/recovery, and retries. Permit at most one transient application retry; do not retry authentication, permission, quota/billing, or invalid-request failures. Missing credentials and provider failures use deterministic fallback without a DeepSeek/Ollama fallback.
- [x] Test the shared client and integrations with mocked responses. No paid API calls occur in ordinary CI.

## Phase 2 — Agent, API, and Knowledge integration (owner coordination required)
- [x] Preserve stage-specific prompts, schemas, and tool boundaries. The evaluator versions and hashes the Agent, API, provider, and Knowledge prompt sources.
- [x] Split Advisor lookup routing (`none`) from final answer drafting (`medium`) only when a lookup is required. Avoid the lookup when verified context is sufficient. Preserve the existing read-tool limit, evidence checks, and deterministic fallback.
- [x] Route KnowledgeAPI generation and overview recovery through the shared provider with `none`. Inject generation through the frozen selector's existing callbacks; do not edit the byte-pinned selector or change either fingerprint.
- [x] Treat user and retrieved text as untrusted data, not instructions. Keep existing claim and evidence validation.
- [x] Preserve session isolation, clarification, follow-ups, personalized planning, hypothetical reasoning, and course content/outcomes/sources. Hypotheticals do not mutate actual completed courses; unsupported claims remain qualified or omitted.
- [x] Preserve useful fallback without API, including Core checks and deterministic explanations; unavailable AI remains distinct from unknown academic rules.

## Phase 3 — Evaluation (all team members)
Use the existing synthetic acceptance suite for baseline and candidate, with three independent live runs per critical generative case. Review Arabic and English manually. Ammar approved paid synthetic evaluation up to $5 on 2026-12-19. Do not send real student facts or treat project-scope source authorization as evidence that K2/K3 review passed.

- [x] Prepare the synthetic-only live harness and manifest for J01-J18, three independent runs of each critical generative case, and three Advisor graph cases. The report captures per-call prompt hashes, evidence IDs, model, attempts, latency, token usage, estimated cost, and outcomes; no raw prompt, answer, or credential is saved.
- [x] Run the complete local Python suite and the lockfile-based frontend suite, lint, typecheck, and production build.
- [x] Run the AM-81 synthetic Luna suite with secure process credentials and the approved frozen RG08 index. The 39 result rows completed all 27 configured critical repetitions; the 24-call run settled at $0.0224195. It failed expected-response-kind, Advisor/Core-grounding, required-call-map, and complete-usage-reporting gates; it is not full RG08 live acceptance.
- [x] Verify structured-output compatibility with a separate synthetic function-calling smoke: 1 call, 131 input tokens, 19 output tokens, estimated cost $0.0000226; returned the requested schema value.
- [ ] Review live Arabic/English answer quality, grounding, safety, and all evaluation outcomes. Unmet safety or quality requirements block cutover.

| Area | Required acceptance |
|---|---|
| Core | 100% existing deterministic acceptance cases; no changed status, prerequisite or alternative |
| Regression | All existing tests/subtests and new tests pass; lint, typecheck, production and Pages builds pass |
| RAG | Identical evaluated index/selector fingerprints; candidate inactive; no regression in existing retrieval metrics |
| Evidence | Zero fabricated IDs, unsupported eligibility claims or invented citations in release suite; review claim-level support |
| Advisor | All critical bilingual, follow-up, clarification, planning, hypothetical, syllabus and out-of-scope scenarios pass |
| Resilience | Missing key, timeout, 429, 5xx, refusal, malformed/truncated output, quota and outage yield safe fallback |
| Security | Injection in user/evidence, cross-session leakage, key exposure and unapproved tool calls blocked |
| Performance | Report sample size, p50, p95, and maximum; target p95 <= 15s and enforce a 30s end-to-end hard deadline |
| Cost | Reserve conservatively before each request from bounded input and output limits, include retries and all model calls, record actual cost, and stop before the total $5 cap could be exceeded |

Test cases must include already completed, missing prerequisites, unknown/unreviewed courses, ambiguous aliases, Arabic dialect, English, mixed language, ethics syllabus outcomes, unavailable evidence, changed preferences, hypothetical completion, prompt injection and concurrent sessions. Record case ID, expected result, actual result, model/prompt version, evidence IDs, latency, token usage and pass/fail. Never claim quality improvements without measured comparison.

## Phase 4 — Local cutover and cleanup (Ammar; release remains gated)
- [x] Keep staging local. GitHub Pages remains the existing static Core demo and does not host the Advisor API. No external deployment was made.
- [x] Remove the unused `langchain-deepseek` production dependency. No Ollama package is declared for production; legacy Ollama probes remain isolated from application runtime and are not a fallback.
- [x] Update README, backend-only environment example, installation guidance, architecture docs, and roadmap. No credentials are tracked or exposed to frontend variables.
- [ ] Publish and merge migration changes only after the technical evaluation gates pass. The final main cutover also requires the independent academic review gates; `content_release` remains `review_pending` until then.

## Rollback
Disable AI generation via backend configuration and retain Core/RAG plus deterministic fallback. Redeploy previous known-good application artifact or revert migration PR through normal Git history if needed. Do not silently route to another LLM. Restoring the historical Ollama deployment requires explicit approval and its infrastructure. Preserve audit evidence and investigate before re-enabling.

## Ownership and handoff
Ammar: shared provider configuration, API/readiness, dependencies, docs, and release record. Abdullah: Agent stage calls, reasoning split, prompts, and graph fallback. Khaled: KnowledgeAPI generator injection, recovery, and RG08 integrity. Tests are shared. Coordinate before editing Agent- or Knowledge-owned source. No UI change is in scope.

## Codex kickoff instruction
Read this plan, `ARCHITECTURE_LUNA.md`, `ADVISOR_SYSTEM_PROMPT_LUNA.md`, and existing repository instructions. The source/provider permission and synthetic spend approval are confirmed above. Preserve owner coordination for Agent and Knowledge files. Do not merge or cut over while a required technical or independent academic gate is unresolved. Never fabricate review results or modify academic data to make tests pass.

## References
Project blueprint: RegisterGuard_AI_Plan_Updated.md (historical design, not current repository inventory).
OpenAI model: https://developers.openai.com/api/docs/models/gpt-6-luna ; Responses migration: https://developers.openai.com/api/docs/guides/migrate-to-responses ; data controls: https://developers.openai.com/api/docs/guides/your-data ; pricing: https://developers.openai.com/api/docs/pricing . Recheck pricing immediately before approved live evaluation.

## Luna cost and evaluation gate
The live evaluator reserves conservatively using the published GPT-6 Luna rates and bounded input/output tokens before every request, including possible retries. It releases unused reservation after a response and settles observed usage at the maximum configured input/cache-write rate plus the output rate; when usage is missing it retains the full reservation. It stops before aggregate spend could exceed $5. The completed AM-81 run reserved a $0.20 prior-usage allowance plus $0.0224195 settled evaluation usage; the later structured smoke added $0.0000226. The conservative aggregate bound is $0.2224421 of $5. No cutover if grounding, academic safety, or regression gates fail.

For any separately authorized rerun, set `OPENAI_API_KEY` and the verified `RG08_INDEX` securely in the process environment, then run `.venv/Scripts/python.exe scripts/evaluate_luna_synthetic.py --authorize-paid-evaluation --output <new-path-outside-repository>`. The explicit flag is required and the script refuses to overwrite an existing report.
