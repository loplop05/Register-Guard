# Engineering decisions

Updated: 2026-12-12 (Asia/Amman)

## ED-001 — Deterministic Core is the eligibility authority

Only `src/core/**` may decide the four course statuses. The Agent, Matcher,
retrieval, and future UI can explain or request clarification but cannot
override a Core result.

Reason: academic safety and auditable behavior.

Rejected: asking an LLM to decide eligibility or trusting generated text over
the Core result.

## ED-002 — Fail closed on uncertainty

Unknown, ambiguous, incomplete, malformed, or unreviewed facts return
`needs_review` or an explicit failed condition. They never become `eligible`.

Reason: the catalog is a reviewed pilot dataset, not certified university
policy.

## ED-003 — Preserve seven-character course IDs as strings

IDs remain strings through contracts, matching, Core logic, CSV loading, and
tests so leading zeroes survive.

## ED-004 — Coverage must be explicit

A prerequisite row is not proof that all prerequisite conditions are known.
Eligibility requires reviewed prerequisite data plus an explicit
`prerequisite_coverage_complete` confirmation.

## ED-005 — Keep the existing shared result shape

`CourseCheck` and `AuditReport` retain their existing keys and statuses. Richer
explanations and source references are added through existing fields rather
than parallel result contracts.

## ED-006 — Team integration is branch-gated

Team feature work targets `integration/Ammar`. Release work targets `main`
only after review, fresh remote state, exact tests, and Ammar's approval.
Pushed is not the same as reviewed or merged.

## ED-007 — Memory is incremental, not a repository replacement

The `.codex/memory/` files record verified context, decisions, status, quality
findings, known issues, and concise sessions. Future tasks should read the
relevant files and code dependencies rather than rescanning the entire tree.

## ED-008 — AM-19 records risky findings before changing behavior

The initial audit found a direct-Core malformed-context crash and a possible
unsafe completed-prerequisite interpretation. No application behavior is
changed in the memory-initialization task. The next fix must add focused
regressions and coordinate any `ConditionCode` or prerequisite-policy change.

Reason: a short audit should not silently change a shared contract or academic
policy interpretation.

## ED-009 — Validate Core context before rule evaluation

The Core validates the optional `academic_context` boundary, including nested
types that can affect decisions, before calling placement, approval, or
semester rules. Malformed context returns structured `needs_review` with the
`academic_context` condition code.

Reason: direct Core callers must receive a safe report rather than an exception
or an accidental eligibility result.

## ED-010 — Completed prerequisites need verified catalog identity

A student-reported completed course can satisfy a prerequisite only when its
catalog record is present and `review_status` is `verified`. A known but
unreviewed completed prerequisite keeps the dependent course at `needs_review`.

Reason: an unreviewed course identity must not become evidence for an eligible
decision.

## ED-011 — Serve the project catalog through a local API and preserve Core authority

The local web API reads the repository's project-reviewed pilot catalog and
academic rules, then calls `check_eligibility()` and `find_alternatives()`
directly. The browser gets only safe DTO fields and unchanged Core statuses.
Student input is not persisted. The API is local development infrastructure,
not a university SIS integration or production-host configuration.

Reason: connect the real repository data without giving the browser, Agent, or
retrieval layer authority to decide course eligibility.

## ED-012 — Share inputs and freshness in the browser; keep the API contract canonical

The browser keeps `completed` and `desired` as in-memory selection state, then
submits `completed_course_ids` and `desired_course_ids` to the local API. The
API temporarily accepts the shorter field names as a compatibility bridge.
Academic facts start unknown, exemptions remain a separate context field, and
no browser field asserts that a transcript was verified. A result is current
only for the selection, academic context, and catalog revision that produced
it; changes stale old results and late responses are ignored.

`CatalogCourse.name_en` is optional and nullable. The API only returns it with
its paired classification; the UI must show that provenance or use the Arabic
name as a fallback. S04 uses `@xyflow/react` and `dagre`, with a
keyboard-accessible non-graph path required by the handoff.

## ED-013 — Pair English display labels with their provenance

`Course.name_en` and `Course.name_en_classification` are optional display
metadata and must be loaded and returned together. The sidecar must match the
full current catalog, contain unique seven-character ASCII IDs, non-empty
labels, and one of the four declared classifications. Any malformed,
incomplete, duplicate, or mismatched sidecar suppresses all English labels for
that load while keeping the Arabic catalog available. The Core never uses
these fields for eligibility. The UI must show the provenance or use Arabic
fallback when the classification is absent.

The target Advisor contract preserves the existing `conversation_id/kind/text`
response and adds optional `approved_sources` only after version-bound source
authorization, independent academic review, and release approval. Optional
course context is a seven-ASCII-digit Catalog hint scoped to one invocation;
it is not Core academic context. These shapes are approved for coordinated
implementation but remain disabled on the public API/gateway until consumers
and evidence gates are ready.
