# Core logic

This package owns the deterministic RegisterGuard decisions:

- `catalog.py` loads and validates Khaled's reviewed CSV data.
- `academic_rules.py` validates the special conditions in `academic_rules.json`.
- `context_rules.py` evaluates placement exemptions and elective limits.
- `checker.py` computes eligibility without an LLM or retrieval call.
- `alternatives.py` selects at most three stable, verified alternatives.

Unknown, ambiguous, malformed, or unreviewed data must never produce an
`eligible` result. Course IDs remain strings so leading zeroes are preserved.

`check_eligibility()` keeps its original four positional arguments. Callers
may also pass `academic_context=` with student-reported completed/passed credit
hours, per-course department approvals, final-semester status, placement-exam
scores, and explicit placement exemptions. Missing facts stay unknown and
produce `needs_review`; an explicit failed condition produces `ineligible`.

Placement score behavior is deterministic:

- `0-49`: no exemption; the remedial prerequisite must be completed.
- `50-79`: the remedial course is waived, so the following course may be
  checked against its other rules.
- `80-100`: both the remedial and following courses are waived; the following
  course can satisfy a later prerequisite.

A placement exemption uses `already_completed` when the exempted course itself
is requested. It is kept separate from the real completed-course list and does
not increase `completed_passed_credit_hours`. If both `placement_exam_scores`
and `exempted_course_ids` are supplied, they must agree or the result is
`needs_review`.

Major electives are counted as distinct completed plus newly requested
courses. Three are allowed. A request set that would contain four or more
returns `ineligible` with a `major_elective_limit` condition. Alternatives use
the same current-plan count and cannot silently suggest a fourth elective.

A reviewed prerequisite row is not automatically proof that the complete set
of prerequisites is known. Eligibility requires both reviewed rows and an
explicit `prerequisite_coverage_complete` confirmation from the data owner.
