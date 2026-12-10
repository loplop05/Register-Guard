# RegisterGuard project context

Updated: 2026-12-11 (Asia/Amman)

## Purpose

RegisterGuard is a small course-eligibility advisor for a reviewed Al-Zaytoonah
University of Jordan AI-specialization pilot catalog. It explains whether a
synthetic student request is eligible under the reviewed rules.

It is not university registration. It does not check seats, timetables,
official approval, or real student records.

## Technology

- Python 3.11.
- CSV and JSON plan data.
- `pytest` for synthetic regression tests.
- LangGraph/LangChain/DeepSeek dependencies for the Agent layer.
- No database, server, vector database, Docker setup, or web frontend is part
  of the current product.
- Approved future frontend foundation direction: React + TypeScript + Vite and
  React Router. Styling is compared at FE-AM-02; no frontend code exists yet.
  See `docs/frontend/` and the FE-AM backlog in `AMMAR_CODEX_ROADMAP.md`.

## Repository map

- `src/contracts.py`: shared TypedDict and Literal contracts.
- `src/core/`: deterministic catalog validation, academic-rule loading,
  placement/elective rules, eligibility decisions, and alternatives.
- `src/knowledge/`: reviewed course-name and alias matching.
- `src/agent/`: intake, request understanding, Core adapter, workflow, and
  explanation rendering.
- `data/plan/`: reviewed pilot catalog, prerequisites, aliases, and academic
  rules. Khaled owns this area.
- `data/knowledge/`: retrieval/RG-08 knowledge assets. Khaled owns this area.
- `tests/`: shared synthetic regression and integration tests.
- `docs/`: coordinated planning and integration documents.
- `.agents/skills/`: project-local workflow skills.
- `.codex/memory/`: persistent engineering context created by AM-19.

## Ownership

- Ammar: `src/contracts.py`, `src/core/**`, root configuration,
  `AGENTS.md`, this roadmap, and integration reviews.
- Khaled: `src/knowledge/**`, `data/plan/**`, and `data/knowledge/**`.
- Abdullah: `src/agent/**`.
- Shared: `tests/**` and `data/demo/**`.
- Documentation: coordinate before changing `docs/**`.
- Frontend ownership is documented in `docs/frontend/`; it does not change
  Python module ownership. Live transport and adapter approval remain separate
  future decisions.

## Non-negotiable constraints

- Only the deterministic Core may set `eligible`, `ineligible`,
  `already_completed`, or `needs_review`.
- Unknown, ambiguous, incomplete, or unreviewed academic information must not
  produce `eligible`.
- Course IDs are seven-character digit strings; leading zeroes matter.
- Blank prerequisite data is not proof that there are no prerequisites.
- Source references must be preserved and never invented.
- Tests use synthetic student data only.
- Do not commit, push, merge, rebase, reset, or force-push without Ammar's
  explicit approval.

## Current evidence boundary

The current branch contains 61 pilot catalog courses, 37 prerequisite
relations, and project-approved complete-coverage flags as exercised by the
tests. This is project evidence, not independent university certification.
The newer Khaled syllabus/RG-08 work is on a remote feature branch and is not
integrated into this branch or `main`.
