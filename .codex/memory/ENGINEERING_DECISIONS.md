# Engineering decisions

Updated: 2026-12-11 (Asia/Amman)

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

## ED-011 — Frontend starts with a synthetic, browser-safe mock boundary

The frontend foundation direction is React + TypeScript + Vite with React
Router. FE-AM-02 compares CSS Modules with Tailwind and shadcn/ui before a
styling choice is made. Keep the initial architecture light and defer other
libraries until a concrete need is approved. Mock work uses synthetic DEMO
fixtures, in-memory student selections, and a shared browser-safe DTO. It makes
no backend request. Only the deterministic Python Core owns eligibility
status. Live API work and student-facing release approval are later, separate
gates.
