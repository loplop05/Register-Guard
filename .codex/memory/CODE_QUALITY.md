# Code quality and optimization backlog

Updated: 2026-12-02 (Asia/Amman)

Audit scope: `src/contracts.py`, `src/core/**`, root Python configuration,
shared tests, and the Agent/Core boundary. The current synthetic gates pass;
this file records only confirmed findings and remaining work.

## Resolved high-priority findings

### CQ-01 — Malformed direct academic context — RESOLVED

- `src/core/checker.py` now validates top-level and nested context types before
  rule evaluation.
- Malformed values return `needs_review` with the stable `academic_context`
  condition code instead of raising or producing an eligibility result.
- Direct Core and `run_advisor` adapter regressions cover the boundary.

### CQ-02 — Unreviewed completed prerequisite — RESOLVED

- A completed prerequisite can satisfy a rule only when its catalog record is
  present and `review_status="verified"`.
- A known but unreviewed completed prerequisite returns `needs_review` with
  the prerequisite and course source references.
- The policy is recorded in `ENGINEERING_DECISIONS.md` and covered by a
  focused synthetic regression.

## Medium priority

### CQ-03 — `check_eligibility` has several responsibilities

- Location: `src/core/checker.py`.
- It validates request shape, the full catalog, special conditions,
  prerequisites, and result formatting in one function.
- Keep the current simple implementation until a measured maintenance or
  performance need justifies small helper extraction under characterization
  tests.

### CQ-04 — Dependency and quality gates are not fully reproducible

- Most dependencies are ranges, and CI does not run type or lint checks.
- The isolated project `.venv` passes `pip check`; the global environment has
  unrelated protobuf, pytest, and Pillow conflicts.
- Consider deliberate dependency pinning and a scoped static-check gate before
  release, without changing requirements casually.

## Low priority

### CQ-05 — Alternatives repeat Core validation

- `find_alternatives` evaluates the Core for each candidate.
- The pilot catalog is small; measure before optimizing.

### CQ-06 — Alternatives assumes an integer limit

- A non-numeric direct `limit` can raise `TypeError`.
- Current production callers use the default integer. Harden only with a
  focused contract decision and regression if the frontend exposes this input.

## Good practices observed

- Core status authority is explicit and preserved across the Agent boundary.
- IDs, review state, source references, prerequisite coverage, cycles, and
  duplicate edges receive boundary validation.
- Placement score boundaries and action ordering have focused tests.
- The full synthetic suite passes without changing teammate-owned source.
