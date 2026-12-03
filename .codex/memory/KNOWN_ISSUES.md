# Known issues

Updated: 2026-12-02 (Asia/Amman)

## KI-001 — Shared environment dependency conflicts

- Status: Confirmed environment issue, not a repository test failure.
- The isolated project `.venv` passes `pip check`; the global environment has
  unrelated protobuf, pytest, and Pillow conflicts.

## KI-002 — RG08 evidence is not student-facing

- Status: Open release gate.
- The exact evaluated index works locally, but source authorization,
  independent human relevance/coverage/factual review, and a blind benchmark
  remain incomplete. Candidate answers must stay empty and `student_facing` must
  remain false.

## KI-003 — RG08 rebuild hash depends on checkout line endings

- Status: Root cause confirmed; evaluated artifact remains authoritative.
- The local rebuild has identical chunks but different embedded provenance
  hashes under CRLF. Do not republish or change pins without Khaled's review.

## KI-004 — Frontend transport and ownership are undecided

- Status: Open AM-09 gate.
- The backend is a Python library with `AuditRequest`/`AuditReport`; no HTTP
  transport or web frontend exists. Choose the UI technology, owner, and
  process boundary before implementation.

## KI-005 — Real Agent-to-RG08 runtime smoke is still missing

- Status: Open coordination item.
- The Agent adapter has synthetic coverage and the KnowledgeAPI has a live
  status-only smoke, but the assembled Agent graph has not yet been verified
  with the real pinned RG08 runtime.
