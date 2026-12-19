# RegisterGuard — OpenAI migration plan

**Approved model decision (2026-12-19):** GPT-6 Luna (`gpt-6-luna`) is the sole production LLM. No automatic escalation or alternate LLM fallback. Use `none` for structured classification, extraction, routing, and evidence selection; use `medium` only for final Advisor answer drafting. KnowledgeAPI generation and overview recovery use `none`. Live evaluation is synthetic-only, capped at $5, and requires Ammar's explicit approval before any paid call. Official model reference: https://developers.openai.com/api/docs/models/gpt-6-luna .

Version 1.1 | 19 December 2026 | AM-81 baseline verified; implementation in progress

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
- [ ] Implement one shared OpenAI provider module and keep `ChatOpenAI` as the existing LangChain bridge. Pin `openai==3.60.0` and `langchain-openai==1.8.5` directly; do not upgrade unrelated dependencies. Model ID is fixed to `gpt-6-luna`; reject a different configured model.
- [ ] Centralize backend-only credentials, Responses configuration, stage reasoning, 30-second end-to-end deadline, bounded application retry, usage accounting, cost reservations, and safe error categories. SDK retries remain disabled.
- [ ] Set stage reasoning centrally: `none` for structured classification/extraction/routing and KnowledgeAPI generation/recovery; `medium` for final Advisor drafts. Use at most 1,200 output tokens for Advisor drafts and 512 for Knowledge calls.
- [ ] Use application-owned session history, bounded context and `store=False` where supported. Send only necessary course IDs, preferences, verified tool outputs and evidence; no student names, numbers, transcripts or secrets. Verify provider retention and university approval before real student deployment.
- [ ] Use existing output schema with strict structured outputs where compatible. Validate response status, refusal, incomplete output, schema, course IDs, claims and evidence. Never let model output overwrite Core results. Use application-controlled tool dispatch only if existing workflow needs it.
- [ ] Enforce one 30-second deadline across intent routing, tool calls, drafting, Knowledge generation/recovery, and retries. Permit at most one transient application retry; no retries for authentication, permission, model, quota/billing, or invalid-request failures. Missing credentials and every provider failure use deterministic fallback without a DeepSeek/Ollama fallback.
- [ ] Test the shared client and all integrations with mocked SDK responses. No paid API calls in ordinary CI.

## Phase 2 — Agent, API, and Knowledge integration (owner coordination required)
- [ ] Preserve each current stage-specific prompt, schema, and tool boundary. Apply the supplied system-prompt text as safety guidance only; version and hash the complete runtime prompt bundle.
- [ ] Split Advisor lookup routing (`none`) from final answer drafting (`medium`) only when a lookup is required. Do not duplicate calls when verified context is sufficient. Preserve the existing read-tool limit, evidence checks, and deterministic fallback.
- [ ] Route KnowledgeAPI generation and overview recovery through the shared provider with `none`. Inject generation into the frozen selector's existing `run` and `recover_overview` callbacks; do not edit the byte-pinned selector module or change either fingerprint.
- [ ] Treat user and retrieved text as untrusted data, not instructions. Verify claims against relevant evidence, not merely citation presence.
- [ ] Maintain session isolation, clarification, follow-ups, personalized planning, what-if scenarios and course content/outcomes/sources. Hypotheticals must not mutate actual completed courses. Unsupported claims must be omitted or explicitly qualified.
- [ ] Ensure fallback remains useful without API, including Core checks and supported deterministic explanations; clearly distinguish unavailable AI from unknown academic rules.

## Phase 3 — Evaluation (all team members)
Use the complete existing synthetic acceptance suite for baseline and candidate, with three independent live runs per critical generative case. Review Arabic and English manually. First complete mock and local gates. Do not make any paid call until credentials are securely configured and Ammar explicitly approves live evaluation.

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
- [ ] Keep staging local. GitHub Pages remains the existing static Core demo and does not host the Advisor API. Do not deploy externally.
- [ ] Retain legacy DeepSeek/Ollama dependencies until candidate validation; never expose them as runtime fallbacks. Remove their production integration only after the candidate passes the authorized evaluation.
- [ ] Update README, backend-only environment example, installation steps, architecture docs, and roadmap. Do not place credentials in Git or frontend variables.
- [ ] Keep the branch local. Do not push, open a PR, merge to main, or declare release readiness without the applicable approval.

## Rollback
Disable AI generation via backend configuration and retain Core/RAG plus deterministic fallback. Redeploy previous known-good application artifact or revert migration PR through normal Git history if needed. Do not silently route to another LLM. Restoring the historical Ollama deployment requires explicit approval and its infrastructure. Preserve audit evidence and investigate before re-enabling.

## Ownership and handoff
Ammar: shared provider configuration, API/readiness, dependencies, docs, and release record. Abdullah: Agent stage calls, reasoning split, prompts, and graph fallback. Khaled: KnowledgeAPI generator injection, recovery, and RG08 integrity. Tests are shared. Coordinate before editing Agent- or Knowledge-owned source. No UI change is in scope.

## Codex kickoff instruction
Read this plan, `ARCHITECTURE_LUNA.md`, `ADVISOR_SYSTEM_PROMPT_LUNA.md`, and existing repository instructions. Phase 0 is complete on `feat/openai-migration` at `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640`. Continue in small reviewable local commits after owner coordination. Do not make paid calls before explicit approval; do not merge or deploy without approval. Never fabricate test results or modify academic data to make tests pass.

## References
Project blueprint: RegisterGuard_AI_Plan_Updated.md (historical design, not current repository inventory).
OpenAI model: https://developers.openai.com/api/docs/models/gpt-6-luna ; Responses migration: https://developers.openai.com/api/docs/guides/migrate-to-responses ; data controls: https://developers.openai.com/api/docs/guides/your-data ; pricing: https://developers.openai.com/api/docs/pricing . Recheck pricing immediately before approved live evaluation.

## Luna cost and evaluation gate
The live evaluator reserves conservatively using the published GPT-6 Luna rates and bounded input/output tokens before every request, including possible retries. It reconciles reservation with actual usage after each response and stops before aggregate spend could exceed $5. The evaluator covers three independent runs per critical generative scenario, records all calls and reports latency sample count, p50, p95, and maximum. No paid call occurs until credentials are securely configured and Ammar explicitly approves it. No cutover if grounding, academic safety, or regression gates fail.

