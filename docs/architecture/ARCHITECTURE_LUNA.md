# RegisterGuard — Architecture and engineering instructions

**Approved model decision (2026-12-19):** GPT-6 Luna (`gpt-6-luna`) is the sole production LLM. No automatic escalation or alternate LLM fallback. Use `none` for structured classification, extraction, routing, and evidence selection; use `medium` only for final Advisor answer drafting. KnowledgeAPI generation and overview recovery use `none`. Live evaluation is synthetic-only, capped at $5, and requires Ammar's explicit approval before any paid call. Official model reference: https://developers.openai.com/api/docs/models/gpt-6-luna .

Version 1.1 | AM-81 target architecture, Integration baseline verified

## Mission
RegisterGuard is a bilingual academic eligibility and planning advisor, not an official registration system. Preserve existing validated functionality. OpenAI is the only production language model provider; it is never the academic authority.

## Target flow
```mermaid
flowchart TD
 UI[React frontend] --> API[Python backend]
 API --> G[Existing LangGraph workflow]
 G --> M[Course matching and clarification]
 M --> C[Deterministic Core and planner]
 C --> R[Existing RAG and evidence selector]
 R --> P[Bounded context and versioned prompt]
 P --> O[OpenAI Responses API]
 O --> V[Schema and semantic validation]
 V -->|Valid| A[Existing response contract]
 V -->|Invalid| F[Deterministic fallback]
 O -->|Unavailable| F
 F --> A
 A --> UI
```
Conceptual flow only: retain actual graph routing and avoid forcing unnecessary Core/RAG calls for unrelated intents.

## Boundaries and invariants
| Layer | Responsibility | Prohibited |
|---|---|---|
| UI | Display results, preferences and advisor conversation | Secrets, provider calls, academic decisions |
| API | Validate requests, isolate sessions, quotas, response contract | Trusting client-supplied eligibility |
| Core/planner | Verified rules, eligibility, alternatives, supported planning constraints | Importing provider or relying on LLM output |
| Knowledge/RAG | Course matching, evidence, source references | Invented policy or index changes in migration |
| LangGraph | Intent routing, context, approved tool orchestration | Unbounded loops or arbitrary tools |
| OpenAI adapter | Model invocation, schema, timeout, usage metadata | Mutating student or academic state |
| Validator/fallback | Verify claims and IDs, preserve authoritative results, degrade safely | Passing unvalidated model claims to UI |

Core statuses remain `eligible`, `ineligible`, `already_completed`, `needs_review` where used by existing contracts. Preserve seven-character course IDs and leading zeros. Unknown/unreviewed conditions fail closed. Never imply actual section availability, official approval or graduation guarantees. Existing verified rule coverage controls all claims. RAG citations must resolve to relevant supporting evidence; citation presence alone is insufficient.

### Advisor eligibility display (approved 2026-12-21)

- The Advisor may display an exact Core eligibility status and its supporting reason only when deterministic Core checked the student's validated current plan. The LLM can relay those supplied fields but cannot determine or change eligibility.
- Without a validated current plan, the Advisor may explain reviewed prerequisites and Catalog facts but must not confirm eligibility. Missing or ambiguous facts require clarification.
- Hypothetical results must be labeled conditional and kept separate from the current plan. Every displayed status is advisory, never official university registration approval.

## Provider contract
Adapt the existing client interface; do not invent a new public API. Conceptually accept sanitized messages, versioned instructions, approved context and output schema; return validated candidate content plus non-sensitive usage/diagnostic metadata. The backend owns all authoritative fields. If model-generated prose cannot be validated for academic claims, render those claims from deterministic templates instead. Do not stream unvalidated academic assertions to users.

Use the official OpenAI SDK through one shared provider module and the Responses API. The production model is fixed to `gpt-6-luna`; reject any other configured model. Use strict structured output where supported, bounded input/output and one 30-second deadline across the whole request. Set SDK retries to zero and allow at most one transient application retry when the request deadline and evaluation budget permit it. Do not add OpenAI-hosted file search, embeddings, web search, MCP or Agents SDK. Keep LangGraph and local retrieval.

## Configuration and security
Proposed environment names (adapt to existing naming):
```dotenv
OPENAI_API_KEY=
OPENAI_MODEL=gpt-6-luna
OPENAI_REQUEST_DEADLINE_SECONDS=30
OPENAI_ADVISOR_MAX_INPUT_TOKENS=16000
OPENAI_KNOWLEDGE_MAX_INPUT_TOKENS=96000
OPENAI_ADVISOR_MAX_OUTPUT_TOKENS=1200
OPENAI_KNOWLEDGE_MAX_OUTPUT_TOKENS=512
```
The checked-in `.env.example` contains blank credentials and disables messaging by default. The model ID is fixed; a mismatching `OPENAI_MODEL` is an error. Readiness reports `llm_status=configured` only when a key is present; it does not test provider availability. Reasoning is stage-configured in the shared provider module: `none` for structured routing/classification/extraction/evidence selection and all KnowledgeAPI generation/recovery; `medium` for final Advisor drafts. Keep keys backend-only, out of Git, prompts, logs, and frontend variables. Use minimal synthetic context and application-owned conversation state. `store=False` prevents Responses API state storage but does not itself guarantee zero retention. Never use real student data for the AM-81 evaluation.

## Repository integration
The approved baseline is `origin/integration/Ammar` at `de1343cffcfe9f65a2e2d5f9ba894f9a03fd640`, aligned to `feat/openai-migration` by fast-forward. Keep the message request/reply contract, deterministic Core, LangGraph, evaluated RG08 index (`5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`), selector (`cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`), and inactive candidate index unchanged. The pinned retrieval probe remains byte-identical; KnowledgeAPI injects the shared generator through its existing callback interface. Track these documents under `docs/architecture/` and retain existing repository instructions.

## Local implementation status

The shared Luna provider now backs Agent routing/drafting, Advisor API classification/readiness, and KnowledgeAPI generation/recovery. The local Python regression suite passes **873 tests**. The lockfile-based frontend suite passes **97 tests**, lint and typecheck pass, and the production build succeeds with the existing large-chunk warning. The live synthetic-only evaluation harness is prepared, but has made no provider calls. Keep this branch local and do not treat the migration as release-ready until Ammar approves and the live quality, grounding, safety, and budget gates pass.

## Observability and operations
Record request ID, model and prompt version/hash, API-call count, latency, token usage, cost, outcome and fallback reason; redact message bodies, secrets and student identifiers. Readiness reports credential configuration only and never claims a live provider ping. Ordinary CI uses mocks. Live evaluation is local, synthetic-only, requires explicit approval, and stops before the $5 total budget can be exceeded. The static Pages demo remains unchanged and does not host the Advisor backend. Use deterministic fallback for missing credentials and failures; no hidden secondary provider.

## Engineering system instructions for Codex
Read existing repository rules first. The Python baseline passed 846 tests on the aligned Integration tree; the lockfile-based frontend baseline passed 97 tests, lint, typecheck, and build. Preserve public contracts and authoritative data. Work in small local commits on `feat/openai-migration`; coordinate before editing Abdullah- or Khaled-owned source. Every completion claim must cite actual commands/results. Never rewrite history, commit secrets, activate the candidate index, bypass validation, or weaken tests. Do not make paid calls without explicit approval, or deploy/merge without authorization. Follow `docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md`.
