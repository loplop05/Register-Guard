# Code quality and optimization backlog

Updated: 2026-11-26 (Asia/Amman)

Audit scope: `src/contracts.py`, `src/core/**`, root Python configuration and
workflow files, and their shared tests. The audit used current code, focused
synthetic probes, the 100-test Core/interface suite, the 168-test full suite,
compile checks, and the current Git state. No speculative issue is listed as a
confirmed bug.

## High priority

### CQ-01 — Malformed direct academic context can crash the Core

- Location: `src/core/context_rules.py:54`; called unconditionally from
  `src/core/checker.py:259-263`.
- Evidence: calling `check_eligibility(..., academic_context="bad")` raises
  `AttributeError: 'str' object has no attribute 'get'`.
- Risk: direct Core callers do not receive a safe decision for malformed input.
- Recommended fix: validate the top-level context at the Core boundary and
  return a fail-closed result with a stable condition code, or coordinate a
  typed boundary error. Add direct-call tests for non-mapping and malformed
  nested context values.
- Ownership: Ammar Core; shared contract coordination may be needed for a new
  condition code.

### CQ-02 — An unreviewed completed prerequisite can satisfy an eligible request

- Location: `src/core/checker.py:263` and `src/core/checker.py:495-518`.
- Evidence: a synthetic prerequisite course record with
  `review_status="needs_review"` was placed in `courses`, listed as completed,
  and allowed a dependent verified course to return `eligible`.
- Risk: an unreviewed catalog record is treated as a verified prerequisite
  identity without an explicit policy decision.
- Recommended fix: confirm whether a completed prerequisite needs a verified
  course record or whether the grounded completion fact is sufficient. Encode
  that decision in a focused regression before changing the Core.
- Ownership: Ammar Core, with contract/policy coordination if the meaning of
  completed-course evidence changes.

## Medium priority

### CQ-03 — `check_eligibility` has several responsibilities

- Location: `src/core/checker.py:206-582`.
- Clean Code lens: G30/G34.
- It validates request shape, validates the full catalog, evaluates special
  conditions, evaluates prerequisites, and formats all result variants in one
  function.
- Recommended fix: after CQ-01/CQ-02 are covered, extract only small named
  helpers under characterization tests. Do not perform a broad rewrite.

### CQ-04 — Dependency and quality gates are not fully reproducible

- Location: `requirements.txt` and `.github/workflows/python-checks.yml`.
- Most dependencies are floating, and CI runs tests/compile checks but no type
  or lint gate. The current shared environment's `pip check` also reports
  unrelated global conflicts.
- Recommended fix: verify an isolated Python 3.11 environment, then consider a
  deliberately scoped lock/pinning and a lightweight static-check gate. Do not
  change dependencies without approval.

## Low priority

### CQ-05 — Alternatives repeat full Core validation for each candidate

- Location: `src/core/alternatives.py:34-46`.
- The pilot catalog is small, so this is not a measured bottleneck. If the
  catalog grows, repeated catalog validation and rule evaluation may become
  unnecessary work.
- Recommended fix: measure first; if needed, validate once per request and
  reuse immutable prepared data. Keep the current simple path until evidence
  justifies change.

### CQ-06 — `find_alternatives` assumes a correctly typed `limit`

- Location: `src/core/alternatives.py:22-27`.
- A non-numeric direct `limit` raises `TypeError` instead of returning a safe
  empty result. This is an API hardening item, not currently a production
  failure because callers use the default integer.

## Good practices observed

- Core status authority is explicit and preserved across the Agent boundary.
- IDs, review state, source references, prerequisite coverage, cycles, and
  duplicate edges receive boundary validation.
- Placement score boundaries and action ordering have focused tests.
- The full synthetic suite currently passes without modifying teammate-owned
  code.
