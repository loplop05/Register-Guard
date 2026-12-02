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

Direct `check_eligibility()` calls validate the in-memory catalog and
prerequisite records before making decisions, even when the CSV loader was
not used. Supplied coverage must be a real boolean; `"false"`, `"true"`, and
`1` are invalid. Missing coverage remains unknown for older callers. Invalid
record types, missing or blank sources, duplicate edges, and dependency cycles
return `needs_review` for every requested course, with a `course_review`
condition and validation details. These errors carry no invented citation.
The entire catalog is checked because unrequested records can affect elective
counts. An unresolved external prerequisite still produces `needs_review`
for the affected course.

The optional `academic_context` is validated before rule evaluation. A
malformed top-level or nested value returns `needs_review` with the stable
`academic_context` condition code. A completed prerequisite can satisfy a
dependent course only when its catalog record is present and `review_status` is
`verified`; a known but unreviewed completed prerequisite remains
`needs_review`.

Placement ranges must map increasing scores to no exemption, remedial-only
exemption, then both exemptions. Reordering complete JSON rows is allowed;
swapping actions between score ranges is rejected by the rules loader.

## Shared interface contract

`AuditRequest` is the input boundary shared with the Agent:

```python
{
    "completed_course_ids": ["0101140"],  # canonical seven-digit strings
    "desired_course_ids": ["0142490"],
    "message": "Can I take Field Training?",
    "academic_context": {
        "completed_passed_credit_hours": 90,
        "department_approvals": {"0142490": "yes"},
        "is_final_semester": "unknown",
        "placement_exam_scores": {"computer": 80},
        "exempted_course_ids": ["0120001", "0125130"],
    },
}
```

`academic_context` is optional for ordinary courses. For restricted courses,
missing facts stay unknown: `completed_passed_credit_hours` must be a
non-negative integer, approvals use `yes`/`no`/`unknown`, and final-semester
status uses the same three values. Placement scores use the reviewed exam keys
(`computer`, `arabic`, `english`) and the `0-100` range. Exemptions can satisfy
reviewed prerequisites but never add completed/passed hours. `target_credit_hours`
and `study_level` are reserved for planner work and do not change current Core
eligibility decisions.

Each requested course returns a `CourseCheck` with `course_id`, `status`,
`missing_prerequisites`, `source_refs`, `reason`, and `unmet_conditions`.
Statuses are `eligible`, `ineligible`, `already_completed`, or `needs_review`.
An unmet condition has a stable code, `failed` or `unknown` status, a valid
`source_ref`, and a plain-English reason. A missing, ambiguous, unreviewed, or
unsupported fact must never produce `eligible`.

Successful checks explain the applicable passed credit-hour, approval,
final-semester, elective, and placement conditions in `reason` and include
their rule sources in `source_refs`, alongside prerequisite evidence.
`unmet_conditions` remains empty on success. The shared result fields and
status values are unchanged, so Agent callers can use the richer explanation
without changing their interface.

The surrounding `AuditReport` keeps the fixed keys `checks`, `alternatives`,
`retrieved_evidence`, `answer`, and `warnings`. A fallback error report must
use empty result lists, a safe user-facing answer, and a warning; it must not
invent evidence or change a Core status. The Agent adapter must forward
`request["academic_context"]` to both Core calls and keep technical diagnostics
out of user-facing warnings.

### Synthetic contract example

With `completed_passed_credit_hours=89` and approval `yes` for `0142490`, the
Core returns `ineligible`, with an unmet condition code of
`completed_passed_credit_hours`. The report still has all five fixed keys and
does not contain fabricated evidence. This example uses synthetic student
facts only.
