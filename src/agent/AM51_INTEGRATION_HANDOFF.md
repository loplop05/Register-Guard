# AM51 Agent integration handoff

**Internal preparation. Both shared contracts below are proposals awaiting approval.**

The Agent worktree starts at `integration/Ammar` (`b435244`). Khaled's draft PR #25 (`4ba4abd1395f2feb9830266721aee93972211983`) is used in a detached test worktree with only the Agent edits copied in. No Knowledge, Catalog, Core, API, or frontend changes from that draft are part of the Agent branch.

## Internal preparation

A newly submitted, single-course syllabus turn resolves through the existing Matcher and calls KnowledgeAPI. The Agent's optional `review_candidate` hook receives only a verified internal `evidence_review_pending` envelope, resolved course ID, and current question. An internal owner can use `prepare_candidate_review` as its consumer. The hook is unconfigured by default in the production Advisor runtime. Its return value never enters graph state, checkpoints, Advisor prompts, or the API. Existing review-required, unavailable, and Core-only handling remains in force.

Preparation reads the exact KnowledgeAPI index pin, validates each candidate against the current PDF and metadata, and sends validated source content to Khaled's semantic assessor as untrusted data. It compares each extractive claim against the complete verified candidate set, and requires the associated evidence ID in the support result. Then it delegates claim, approval, and citation decisions to Khaled's release module. The Agent checks dates and the exact projected citation shape before returning an internal draft. Extractive claims preserve the source language. Any missing dependency, stale record, unsafe locator, unsupported claim, or rejected citation disables the full bundle.

The owner of the review records supplies the chunk-to-approved-source ID mapping and source display records. The current validator does not provide a public source ID. Never derive one from a chunk ID, hash, or path. The approved record must correspond to the exact source version, section, and active-project page validated by Knowledge. Keep private index digests, evidence IDs, approvals, and other diagnostics on the server.

## Proposal A · Grounded answer and citations

| Area | Proposed behavior |
| --- | --- |
| Required response fields on the approved path | Existing `kind` and `text`, plus an optional-in-the-overall-schema `approved_sources` bundle, required for an approved grounded answer. Bundle has `status: "approved"`, `course_id`, `release_approved: true`, `source_use_authorized: true`, `independent_academic_review_approved: true`, and 1–10 citations. |
| Citation fields | Required `course_id`, `source_id`, `source_title`, `source_classification`, `document_version`, `section`, `page`, and `excerpt`. Optional `url` is an approved credential-free HTTPS link. |
| Validation | Exact allowlist; all course IDs must match the resolved seven-digit Catalog ID. Require current evidence-bound approval from an independent academic reviewer, scoped source-use rights, and a release-owner decision. Verify source ID/version, section, positive page, bounded plain text, and approved destination. Review the active-project page locator before display and label it accordingly. |
| Ownership and mapping | Khaled supplies verified evidence, source/version mapping, and source projection. Agent prepares the internal bundle. Ammar owns the API schema and gateway, maps only allowlisted fields to the browser, and coordinates S08 mounting of Khaled's `ApprovedSources` component. |
| Compatibility and fallback | Keep the current response shape for existing clients and all unapproved paths. The current gateway rejects extra fields. Enable the optional bundle only with coordinated version or capability support across API and UI. On invalid or unavailable preparation, return the existing fixed review or unavailable response with no draft, sources, or raw evidence. |
| Release conditions | Reviewed PR #25 integration, authoritative source and release records, an approved shared API contract, and runtime/browser validation on the exact pinned artifacts. Core alone determines eligibility. |

## Proposal B · Selected-course context

| Area | Proposed behavior |
| --- | --- |
| Request fields | Existing required `question` and optional `conversation_id`, plus optional `course_context: { "course_id": "0114150" }`. The object has one required field and no other keys. |
| Validation | Require seven ASCII digits as a string with leading zeros intact and membership in the current Catalog. Treat context as a reference hint. Explicit unambiguous course requests follow existing resolution. If a turn uses both deictic and explicit references, has multiple courses, or contains additional work, ask for clarification before using the selected course. |
| Ownership and mapping | S04 can later send the selected canonical ID for that turn. Ammar validates the shared request and maps the ID to the ephemeral Agent input `selected_course_id`. The Agent currently resolves only narrow Arabic/English standalone syllabus forms, such as “What topics does this course cover?”. The same Matcher, evidence gates, and Core routing still apply. |
| Compatibility and fallback | Omission preserves current behavior. Unknown, malformed, conflicting, or unsupported contextual references ask for one course name or ID. The hint is per invocation and is not restored as a usable hint on later messages. |
| Release conditions | Ammar approves the request schema and coordinates gateway and UI changes, including S04 enablement. Validate conversation isolation, bilingual clarification, and context behavior through the actual API before enabling. |

## Owner follow-up

- **Ammar:** Approve both shared contracts and compatibility strategy. Provision the approved DeepSeek runtime through the existing credential mechanism, approve the scoped internal review consumer and service wiring, and coordinate enablement of the API/gateway, S08 sources, and S04 context action once their release conditions pass.
- **Khaled:** Finalize and integrate PR #25; provide the version-bound source-ID mapping and reviewed display records, the exact evaluated index and model environment, and the independent academic/source-use and release records from the authorized owners. Reconcile the six hash mismatches, four legacy source records, and the stale metadata fingerprint before accepting those sources.

## Validation on 2026-12-12

- Focused baseline Agent graph and adapter tests: 151 passed.
- Full Python run in the detached PR #25 worktree plus Agent overlay: 559 passed. The preparation tests use Khaled's actual validators and release module with a generated PDF, synthetic scoped approvals, a test-only index pin, and a controlled semantic assessor. They establish integration behavior under those fixtures.
- Real LangGraph and KnowledgeAPI smoke: Arabic explicit and English selected-course turns both resolved `0114150`. With an intentionally unavailable index both returned the fixed unavailable outcome and produced zero Core checks or retrieved evidence. KnowledgeAPI delegated the registration question to Core.
- Local readiness reported DeepSeek and Knowledge configuration missing. The authorized index path was unavailable, so the evaluated SHA could not be verified locally. Ollama was running without `qwen3:4b`. The `intfloat/multilingual-e5-small` model files were in the local cache, but `sentence_transformers` was absent from the RegisterGuard virtual environments checked. Live DeepSeek and successful RAG generation could not be exercised. No runtime artifacts or credentials were modified.
- Python compileall and Git whitespace checks passed. Frontend files are outside this change.
