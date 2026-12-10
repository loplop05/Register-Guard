# Mohammad — Desired Courses, Planning Input & Eligibility Results
Proposed branch `feat/ui-mohammad-planner-results` after the shared foundation is merged.

## THINK
The Planner and Results are the most trust-sensitive screens. Students must know exactly what they selected, what Core concluded, why, and what is still unknown. Prevent accidental requests and falsely authoritative results.

## PLAN
Own S06 Desired Courses Planner and S07 Eligibility Results.
- Planner: search/add desired courses, selected-course tray, completed course context, clear duplicated/selected states, optional academic-context questions when needed, edit/remove and Check Eligibility CTA.
- Results: top-level count by status (no false precision), four explicit statuses, individual result cards, missing prereqs, unmet conditions, safe alternatives, source coverage disclaimer, restart/modify action.
- Mixed status shows all categories separately. `needs_review` never green. `already_completed` is separate from `eligible`.

## IMPLEMENT
- Work only in `features/planner` and `features/eligibility` with shared UI primitives.
- Use Ammar's shared browser-safe DTO and synthetic fixtures; validate forms and announce loading to screen readers; disable duplicate requests, but allow retry.
- Preserve edits in in-memory app state when navigating back. Do not persist student state in localStorage or another browser store.
- Add sample cases: verified eligible, missing prerequisite, already completed, unknown/unreviewed, failed special condition (e.g. missing department approval), network error, stale result, no alternatives.
- Display reasons safely as plain text, not raw HTML; never claim university enrollment. Labels should explain `needs_review` practically.

## BACKEND CONNECTION
- The Python `AuditRequest` has a required `message`, but this screen does not collect free text for the Core check. FE-AM-08 must define the adapter mapping; do not invent a user-facing field just to fill it.
- Distinguish unknown facts from explicit `no`/zero; exemptions remain separate from completed courses.
- Read only sanitized fresh Core `checks` and `alternatives` from approved adapter. Render `unmet_conditions` and `missing_prerequisites` exactly, no inference.
- Proposed API is not built yet. Keep mock fixtures distinct, watermark Demo Mode, and do not say test data is official.
- On timeout/invalid data: show couldn't check + retry; never show old or fabricated status as fresh.

## ACCEPTANCE
- End-to-end mock request flows to results and back; user can adjust completed/desired lists.
- All 4 statuses pass automated tests and visual review; detailed errors and unknown conditions transparent.
- Full screen usable at 320px with Arabic RTL and screen readers. Sources only if approved public references.

## CODEX CHAT STARTER
I am Mohammad planning RegisterGuard S06 Planner and S07 Eligibility Results. Read `AGENTS.md`, `docs/frontend/00_MASTER_PLAN.md`, this file, and the shared browser-safe DTO. Own only planner/results features. The browser never decides status. Preserve all four statuses, seven-digit string IDs, unknown academic facts, missing prerequisites, and review state. Use synthetic DEMO cases and in-memory selections only. Do not show raw evidence or represent mock output as live. Report open design questions, risks, and later test needs.
