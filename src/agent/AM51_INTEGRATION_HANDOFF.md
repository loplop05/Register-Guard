# AM51 Agent integration handoff

> **Historical implementation snapshot:** The DeepSeek/Ollama readiness and setup details in this handoff describe the AM-51 integration baseline. They are not the current provider configuration or a fallback. GPT-6 Luna through OpenAI Responses is the current production LLM; see [the migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

**Internal preparation. Both shared contracts below are proposals awaiting approval.**

This follow-up is based on the current `integration/Ammar` baseline `0760c613980e5630f09512e5d9f2cd58221e7d94`, which includes merged AM51 PR #26. Khaled's PR #25 is still a draft at `1df6d2fb0a8754e193dddb5bd8b49a0406079442`; it is not part of this baseline. The earlier 559-test integration run used PR #25 revision `4ba4abd1395f2feb9830266721aee93972211983` in a detached test worktree with only the Agent edits copied in. No Knowledge, Catalog, Core, API, or frontend changes from PR #25 are part of this branch.

## Existing Advisor API behavior

The current `POST /api/v1/advisor/message` request accepts required `message` and optional nullable `conversation_id`. Its response contains `conversation_id`, `kind` (`answer`, `clarification`, or `review`), and `text`. The API schema rejects additional fields, so neither `course_context` nor `approved_sources` is currently accepted or returned. The runtime passes the message to the graph and uses the conversation ID for checkpoint/session selection; it does not currently map a selected course into the graph.

For review-required or otherwise unapproved outcomes, the runtime returns the existing `kind: "review"` response with safe text. It returns no draft, citations, or internal review data. `review_candidate` is an internal hook only; its result must never reach student-facing responses.

## Internal preparation

A newly submitted, single-course syllabus turn resolves through the existing Matcher and calls KnowledgeAPI. The Agent's optional `review_candidate` hook receives only a verified internal `evidence_review_pending` envelope, resolved course ID, and current question. An internal owner can use `prepare_candidate_review` as its consumer. The hook is unconfigured by default in the production Advisor runtime. Its return value never enters graph state, checkpoints, Advisor prompts, or the API. Existing review-required, unavailable, and Core-only handling remains in force.

Preparation reads the exact KnowledgeAPI index pin, validates each candidate against the current PDF and metadata, and sends validated source content to Khaled's semantic assessor as untrusted data. It compares each extractive claim against the complete verified candidate set, and requires the associated evidence ID in the support result. Then it delegates claim, approval, and citation decisions to Khaled's release module. The Agent checks dates and the exact projected citation shape before returning an internal draft. Extractive claims preserve the source language. Any missing dependency, stale record, unsafe locator, unsupported claim, or rejected citation disables the full bundle.

The owner of the review records supplies the chunk-to-approved-source ID mapping and source display records. The current validator does not provide a public source ID. Never derive one from a chunk ID, hash, or path. The approved record must correspond to the exact source version, section, and active-project page validated by Knowledge. Keep private index digests, evidence IDs, approvals, and other diagnostics on the server.

## Proposal A · Grounded answer and citations (proposed API addition)

| Area | Proposed behavior |
| --- | --- |
| Existing versus proposed fields | Existing responses remain `conversation_id`, `kind`, and `text`. `approved_sources` is a proposed optional response field; it is absent today and may be enabled only after shared-contract, academic, source-use, and release approval. When enabled, it is required for an approved grounded answer. The bundle has `status: "approved"`, `course_id`, `release_approved: true`, `source_use_authorized: true`, `independent_academic_review_approved: true`, and 1–10 citations. |
| Citation fields | Required `course_id`, `source_id`, `source_title`, `source_classification`, `document_version`, `section`, `page`, and `excerpt`. Optional `url` is an approved credential-free HTTPS link. |
| Validation | Exact allowlist; all course IDs must match the resolved seven-digit Catalog ID. Require current evidence-bound approval from an independent academic reviewer, scoped source-use rights, and a release-owner decision. Verify source ID/version, section, positive page, bounded plain text, and approved destination. Review the active-project page locator before display and label it accordingly. |
| Ownership and mapping | Khaled supplies verified evidence, source/version mapping, and source projection. Agent prepares the internal bundle. Ammar owns the API schema and gateway, maps only allowlisted fields to the browser, and coordinates S08 mounting of Khaled's `ApprovedSources` component. |
| Compatibility and fallback | Keep the current response shape for existing clients and all unapproved paths. Enable the optional bundle only with coordinated version or capability support across API and UI. Until all approval gates pass, return the existing `kind: "review"` response with safe `text` and no draft, citations, or `review_candidate` data. |
| Release conditions | Reviewed PR #25 integration, authoritative source and release records, an approved shared API contract, and runtime/browser validation on the exact pinned artifacts. Core alone determines eligibility. |

## Proposal B · Selected-course context (proposed API addition)

| Area | Proposed behavior |
| --- | --- |
| Existing versus proposed fields | The current request requires `message` and optionally accepts `conversation_id`. Propose an optional nullable `course_context: { "course_id": "0114150" }`. Omitted or `null` `course_context` means there is no selected course for that invocation. The object has one required field and no other keys. |
| Validation | Require seven ASCII digits as a string with leading zeros intact and membership in the current Catalog. Treat context as a reference hint. Explicit unambiguous course requests follow existing resolution. If a turn uses both deictic and explicit references, has multiple courses, or contains additional work, ask for clarification before using the selected course. |
| Ownership and mapping | After approval, Ammar validates the shared request and maps the selected canonical ID to Agent input `selected_course_id` for the current graph invocation. `selected_course_id` is ephemeral and scoped to that turn; it is not inherited by later messages. The Agent currently resolves only narrow Arabic/English standalone syllabus forms, such as “What topics does this course cover?”. The same Matcher, evidence gates, and Core routing still apply. |
| Compatibility and fallback | Until the request schema and gateway are updated, the API rejects `course_context` as an extra field and does not pass selected-course context. After approval, omitted or `null` context preserves current behavior. Unknown, malformed, conflicting, or unsupported contextual references ask for one course name or ID. |
| Release conditions | Ammar approves the request schema and coordinates gateway and UI changes, including S04 enablement. Validate conversation isolation, bilingual clarification, and context behavior through the actual API before enabling. |

## Owner follow-up

- **Ammar:** Approve both shared contracts and compatibility strategy. Provision the approved DeepSeek runtime through the existing credential mechanism, approve the scoped internal review consumer and service wiring, and coordinate enablement of the API/gateway, S08 sources, and S04 context action once their release conditions pass.
- **Khaled:** Finalize PR #25 before integration; provide the version-bound source-ID mapping and reviewed display records, the exact evaluated index and model environment, and the independent academic/source-use and release records from the authorized owners. The latest PR #25 handoff still lists six hash mismatches, four legacy source records, 40 courses with disallowed indexed chunks, 19 courses with restricted or unmapped scope, and the stale `0420134` metadata fingerprint. Reconcile them using approved source artifacts before accepting affected sources.

## Historical validation on 2026-12-12 (before the current baseline and PR #25 revision)

- Focused baseline Agent graph and adapter tests: 151 passed.
- Full Python run in the detached PR #25 worktree plus Agent overlay: 559 passed. The preparation tests use Khaled's actual validators and release module with a generated PDF, synthetic scoped approvals, a test-only index pin, and a controlled semantic assessor. They establish integration behavior under those fixtures.
- Real LangGraph and KnowledgeAPI smoke: Arabic explicit and English selected-course turns both resolved `0114150`. With an intentionally unavailable index both returned the fixed unavailable outcome and produced zero Core checks or retrieved evidence. KnowledgeAPI delegated the registration question to Core.
- Local readiness reported DeepSeek and Knowledge configuration missing. The authorized index path was unavailable, so the evaluated SHA could not be verified locally. Ollama was running without `qwen3:4b`. The `intfloat/multilingual-e5-small` model files were in the local cache, but `sentence_transformers` was absent from the RegisterGuard virtual environments checked. Live DeepSeek and successful RAG generation could not be exercised. No runtime artifacts or credentials were modified.
- Python compileall and Git whitespace checks passed. Frontend files are outside this change.
