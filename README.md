# RegisterGuard

RegisterGuard is a small course-eligibility advisor for a reviewed pilot
catalog. It identifies requested courses, applies deterministic academic
rules, and explains the result. It does **not** register courses, check seat
availability, or make an official university decision.

## Current flow

```text
student reference
  -> src.knowledge.course_matcher.match_course()
  -> canonical seven-digit course_id
  -> AuditRequest + optional AcademicContext
  -> src.core.checker.check_eligibility()
  -> eligible | ineligible | already_completed | needs_review
  -> Agent explanation (must preserve the Core decision)
```

The Matcher resolves reviewed Arabic/English names and aliases. The Core is
the only module allowed to decide eligibility. Unknown, ambiguous, incomplete,
or unreviewed information must not become `eligible`.

## Local setup

Python 3.11 is the supported runtime.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

The test configuration disables an unrelated globally installed
`schemathesis` pytest plugin so repository tests run consistently.

## Shared API

Resolve each requested course separately before calling the Core:

```python
from src.knowledge.course_matcher import match_course

match = match_course("Field Training")
if match["status"] == "matched":
    course_id = match["course_id"]
```

`ambiguous` and `not_found` require clarification; the Agent must not invent a
course ID. Student facts needed by special rules belong in the optional
`academic_context` field of `AuditRequest`:

```python
request = {
    "completed_course_ids": [],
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

The five configured training/project courses require at least 90 completed
and passed credit hours plus course-specific department approval. Military
Science (`0420101`) requires final-semester status. Missing facts produce
`needs_review`; an explicitly failed condition produces `ineligible`.

Placement scores from `0-49`, `50-79`, and `80-100` apply the reviewed
remedial/following-course exemption levels. Exemptions may satisfy later
prerequisites but never increase completed/passed hours. The Core also limits
the combined completed and newly requested major electives to three.

## Modules and ownership

- `src/contracts.py` and `src/core/**`: Ammar; shared contracts and decisions.
- `src/knowledge/**` and `data/plan/**`: Khaled; Matcher and reviewed data.
- `src/agent/**`: Abdullah; Intake, workflow, and explanations.
- `tests/**`: shared synthetic regression tests.

The local React frontend and FastAPI service now include a conversational Advisor
gateway. Start them with the commands in `frontend/README.md`. Advisor sessions
are bounded, in memory, and use synthetic inputs for tests. The RG-08 evidence
retrieval path is integrated
as an internal, fail-closed path: it never decides eligibility and it never
returns raw candidate evidence to students. Abdullah's Agent integration and
the RG-08 adapter are covered by synthetic boundary and full-graph tests.
Source authorization and independent evidence review are still required before
any academic content becomes student-facing.

## Branch and PR workflow

Create a feature branch from the current agreed integration base. Team feature
PRs target `integration/Ammar`; only a reviewed integration/release PR targets
`main`. Refresh the remote state, check ownership and contract changes, and run
the full test suite before recommending a merge. Ammar approves every merge.
