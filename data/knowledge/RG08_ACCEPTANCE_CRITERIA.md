> **Historical development record — not current setup instructions.** For current provider and release status, see [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [current evaluation](../../LUNA_RAG_EVALUATION.md). Historical API and worklog details remain in [RG08 handoff](RG08_API_HANDOFF.md) and [worklog](RG08_WORKLOG.md). Experimental modules may have been archived.

# RG08 Full Corpus Acceptance Criteria

- Reconcile all 61 canonical IDs, PDFs, metadata and provenance. Preserve leading zeros; never alter canonical registration rules.
- Target routing and truthful responses for all 61 canonical profiles; use existing project KB as working source. Distinguish substantive educational chunks from profile-only context, and explicitly report unavailable or nonofficial content; do not fabricate citations or institutional approval. Original documents are not mandatory. Review source-derived content and redistribution permissions.
- Reproducible course-filtered index; validate source hashes and section boundaries; no protected registration content in retrieval.
- Initial batch: one independently labeled Arabic and English query per profile (122), with expected availability explanations for profile-only courses, plus shared negative, mixed-intent, ambiguous ID, cross-course, missing-index and outage tests. Expand only where needed; track per-course outcomes and language separately.
- Require grounded claims and real citation locators, no unsupported claims in reviewed cases; independent human review of representative successes and failures, plus held-out evaluation. Same-model checks alone do not prove correctness.
- Use existing tests, focused tests for changes, and full regression at major gates and delivery; rerun impacted cases after shared changes.
- Stable API documented with statuses, configuration, local index build/provisioning, language behavior and fallback. No changes to Agent/Core without owner coordination.
- Final delivery: exact test results, coverage and residual limitations, updated handoff, reviewed PR; team integration and release approval separate from engineering delivery.
