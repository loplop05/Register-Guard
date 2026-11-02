# Core logic

This package owns the deterministic RegisterGuard decisions:

- `catalog.py` loads and validates Khaled's reviewed CSV data.
- `academic_rules.py` validates the special conditions in `academic_rules.json`.
- `checker.py` computes eligibility without an LLM or retrieval call.
- `alternatives.py` selects at most three stable, verified alternatives.

Unknown, ambiguous, malformed, or unreviewed data must never produce an
`eligible` result. Course IDs remain strings so leading zeroes are preserved.

`check_eligibility()` keeps its original four positional arguments. Callers
may also pass `academic_context=` with student-reported completed/passed credit
hours, per-course department approvals, and final-semester status. Missing
facts stay unknown and produce `needs_review`; an explicit failed condition
produces `ineligible`.

A reviewed prerequisite row is not automatically proof that the complete set
of prerequisites is known. Eligibility requires both reviewed rows and an
explicit `prerequisite_coverage_complete` confirmation from the data owner.
