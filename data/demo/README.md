# Synthetic demo scenarios

**SYNTHETIC_DO_NOT_USE_FOR_REAL_ADVISING**

Everything in this directory is fictional test data for RegisterGuard. It is not
an official university record, not a real student, and not registration advice.
The course IDs use the reserved synthetic range `9900001`–`9900060`.

## Files

| File | Purpose |
|---|---|
| `scenarios.json` | Seven ready-to-use synthetic students. Each `request` object is a valid `AuditRequest` (`completed_course_ids`, `desired_course_ids`, `message`). |

`scenarios.json` top-level keys: `schema_version`, `dataset_status`,
`request_contract`, `request_fields`, `scenarios`. Each scenario has
`scenario_id`, `label`, `description`, `request`, and `expected_statuses`
(course ID -> expected `CourseCheck.status`).

## Scenarios

| ID | Label | What it tests | Expected result |
|---|---|---|---|
| SYN-DEMO-01 | Student-001 | Prerequisite completed, so the course is eligible | `9900024` → `eligible` |
| SYN-DEMO-02 | Student-002 | One prerequisite is missing | `9900012` → `ineligible`, missing `9900011` |
| SYN-DEMO-03 | Student-003 | Requested course already completed | `9900011` → `already_completed` |
| SYN-DEMO-04 | Student-004 | Multi-step chain: next link satisfied, one beyond it not | `9900013` → `eligible`, `9900024` → `ineligible` (missing `9900013`) |
| SYN-DEMO-05 | Student-005 | Advanced course with no completed prerequisites | `9900051` → `ineligible`, missing `9900050` |
| SYN-DEMO-06 | Student-006 | Mixed outcomes in one request | `9900024` → `eligible`, `9900026` → `eligible`, `9900027` → `ineligible`, `9900012` → `already_completed`, `9900049` → `needs_review` |
| SYN-DEMO-07 | Student-007 | Course with no prerequisite rows | `9900005` → `eligible` |

Scenario 06 expects `needs_review` for `9900049` on purpose: that course has two
prerequisite rows, and the deterministic Core does not assume AND/OR, so it
refuses to decide. Scenario 07 shows the current Core behavior that a course
with no prerequisite rows is eligible; the dataset cannot prove a negative.

## How to run a scenario

```python
import json

from src.core.catalog import load_catalog
from src.core.checker import check_eligibility

courses, prerequisites = load_catalog()
scenarios = json.load(open("data/demo/scenarios.json", encoding="utf-8"))["scenarios"]

for scenario in scenarios:
    request = scenario["request"]
    checks = check_eligibility(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
    )
    print(scenario["label"], {c["course_id"]: c["status"] for c in checks})
```

## Adding scenarios

Keep `request` compatible with `AuditRequest` in `src/contracts.py`, use only
`9900001`–`9900060` IDs that exist in `data/plan/courses.csv`, and mark the
file as synthetic. Do not add real student data.
