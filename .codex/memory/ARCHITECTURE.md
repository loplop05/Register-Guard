# RegisterGuard architecture

Updated: 2026-11-26 (Asia/Amman)

## Main data flow

```text
student text/reference
  -> reviewed Matcher (`src/knowledge`)
  -> canonical seven-digit course IDs
  -> AuditRequest + optional AcademicContext
  -> deterministic Core (`src/core`)
  -> CourseCheck statuses and evidence
  -> Agent explanation/report (`src/agent`)
```

The Agent and retrieval layers may coordinate, clarify, or explain. They must
not replace or override a Core status.

## Module responsibilities

### Shared contracts

`src/contracts.py` defines the integration boundary:

- `AuditRequest`: completed IDs, desired IDs, message, and optional academic
  context.
- `AcademicContext`: student-reported hours, approvals, final-semester state,
  placement scores/exemptions, and reserved planner fields.
- `Course`, `Prerequisite`: catalog records and reviewed prerequisite edges.
- `CourseCheck`: one deterministic status, missing prerequisites, reasons,
  source references, and optional unmet conditions.
- `AuditReport`: checks, alternatives, retrieved evidence, answer, and
  warnings.

### Deterministic Core

- `catalog.py` reads CSV data, validates IDs/fields/references/duplicates and
  cycles, and fails loading on fatal structural errors.
- `academic_rules.py` reads and validates the reviewed JSON special rules,
  including score ranges, action order, source references, and course IDs.
- `context_rules.py` evaluates placement exemptions and the combined
  completed-plus-requested major-elective limit.
- `checker.py` validates request/catalog boundaries and computes the four
  decision statuses. Same-term desired courses are not added to completed
  prerequisites.
- `alternatives.py` calls the same deterministic checker for stable eligible
  alternatives, with the current plan included in each candidate check.

### Agent and knowledge integration

- `src/knowledge/course_matcher.py` resolves reviewed names, aliases, or IDs;
  it never evaluates eligibility.
- `src/agent/core_adapter.py` loads catalog/rules, calls Core eligibility and
  alternatives, and returns a fail-closed report on loader/execution errors.
- `src/agent/intake.py` and request-understanding modules collect and ground
  synthetic student facts before the Core call.
- Agent validation/rendering must preserve Core statuses, reasons, and source
  references. Retrieval evidence is explanatory only.

## Important function contracts

- `check_eligibility(completed_ids, desired_ids, courses, prerequisites, *,
  academic_context=None, academic_rules=None)` returns one `CourseCheck` per
  requested item and may only produce a status from `DecisionStatus`.
- `find_alternatives(...)` returns at most the requested limit of currently
  eligible catalog alternatives; invalid input returns an empty list.
- `load_catalog()` returns validated course/prerequisite data or raises
  `CatalogValidationError` for fatal structure errors.
- `load_academic_rules()` returns an immutable `AcademicRules` view or raises
  `AcademicRulesValidationError`.
- `match_course()` returns `matched`, `ambiguous`, or `not_found`; it never
  invents a course ID.

## Validation and fail-closed boundaries

1. Matcher validates reviewed catalog/alias data and canonical IDs.
2. Agent grounding validates student claims and forwards `academic_context`.
3. Core validates request containers and the complete in-memory catalog.
4. Core treats missing facts and incomplete coverage as `needs_review`.
5. Only successful deterministic checks can be `eligible`.
6. Agent output is allowed to explain, never to change, the Core status.

## Integration points and risks

- `src/contracts.py` is shared by Core, Agent, Matcher, tests, and future UI;
  changes require coordination.
- `data/plan/**` is owned by Khaled and must be treated as reviewed input, not
  silently edited by Core work.
- `src/agent/**` is owned by Abdullah; Core findings there become coordination
  requests.
- RG-08 syllabus retrieval is not integrated into this branch.
