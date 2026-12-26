> Historical planning document, archived on 2026-12-26. This is not the current implementation or release status. See the current README and docs/final-release/03_RELEASE_CHECKLIST.md.

# RegisterGuard UI screen specification

**Status:** Planning only, 2026-11-07. This specification uses the supplied UI
Director references and the current `AuditRequest` / `AuditReport` contracts.
No frontend, Figma screen, browser screenshot, or live student record was reviewed.
Technology and UI ownership must be confirmed before implementation.

## Student goal and product boundary

A student selects completed and desired courses, supplies relevant academic
facts, and reads an advisory result with reasons and sources. The UI never
decides eligibility. Only the deterministic Python Core sets `eligible`,
`ineligible`, `already_completed`, or `needs_review`. The pilot does not check
registration, seats, or class times. Use synthetic records for prototypes.

## Journey and screens

The four views below describe content, not a required four-page navigation
scheme. Evidence and alternatives may live on the results page if that keeps
the flow clearer.

| View | Main student action | Required content | Next step |
| --- | --- | --- | --- |
| 1. Start | Understand the tool and begin | One-sentence purpose, reviewed pilot scope, advisory limit, primary action | Choose courses |
| 2. Choose courses | Add completed and desired courses | Separate lists, Arabic-name and seven-digit-code search, selected chips, optional question, relevant academic facts | Check choices |
| 3. Results | Understand each decision | One result per requested course, status text, reason, missing prerequisites or conditions, source references, warnings | Edit and check again |
| 4. Sources and alternatives | Inspect support or another safe option | Core rule/source references, up to three backend-provided alternatives, syllabus evidence only when available | Return to results or edit |

### 1. Start

- Put the course-check action above secondary explanation. State that this is
  advice for a reviewed pilot catalog, not university registration.
- Explain that missing or unreviewed information may need human review.
- Keep the first visit useful without login, charts, fake statistics, or a
  large decorative hero.

### 2. Choose courses

- Keep `completed_course_ids` and `desired_course_ids` visually separate.
  Search through the reviewed Matcher; use only its canonical matched ID.
- Show a course name and its seven-digit code in every selected chip. Keep the
  code left-to-right even in an Arabic right-to-left layout.
- Block an empty desired-course submission. Prevent duplicate selections and
  show a clear message for an ambiguous or unknown reference; never guess an ID.
- Keep `message` optional. Ask for `academic_context` facts when a relevant
  rule needs them: passed hours, course approval, final-semester status, or
  placement score/exemption. Missing facts may lead to `needs_review`.
- Let the student remove or edit a choice before and after a check. Preserve
  selections when a request fails so the student can retry.

### 3. Results

- Render `AuditReport.checks` as the authority for course statuses. Show status
  in words plus an icon or shape; color alone is insufficient.
- For each `CourseCheck`, show `reason`, `missing_prerequisites`,
  `unmet_conditions`, and `source_refs` when present. Do not hide a missing
  condition behind a generic status label.
- Explain `eligible` as advisory under the project-reviewed rules. Explain
  `ineligible` through its failed conditions. Explain `needs_review` as an
  unresolved fact or rule, not an approval or denial.
- `already_completed` can also mean a reviewed placement exemption. Use the
  Core's reason so the UI does not claim the student passed that course or
  earned credit hours.
- Place `warnings` where students can see them. Always show that seats and
  official registration were not checked.
- Keep an edit-and-recheck action beside the result summary.

### 4. Sources and alternatives

- Render only `AuditReport.alternatives` returned by the backend, with each
  item's reason and source references. Do not invent an eligible alternative.
- Show Core source references as references, not as made-up URLs or official
  citations. `retrieved_evidence` is currently empty because RG-08 is not
  integrated; omit the syllabus-evidence section or clearly say it is not
  available yet.
- If optional AI explanation fails, keep the Core checks and fallback text.
  If the Core itself fails and `checks` is empty, show a safe error and retry
  action without presenting an eligibility result.

## Contract map

| Field | UI responsibility |
| --- | --- |
| `AuditRequest.completed_course_ids` | Send a list of canonical seven-digit strings, including leading zeroes. |
| `AuditRequest.desired_course_ids` | Send a non-empty list of canonical seven-digit strings. |
| `AuditRequest.message` | Send the student's optional question as text, or an empty string when none is entered. |
| `AuditRequest.academic_context` | Send only known, relevant facts; do not fill missing values with guessed approvals or hours. |
| `AuditReport.checks` | Display Core statuses and their reasons without changing them. |
| `AuditReport.alternatives` | Display only returned alternatives. |
| `AuditReport.retrieved_evidence` | Display only real returned evidence with its source. |
| `AuditReport.answer` and `warnings` | Show safe explanation and visible limits or errors. |

## Interaction states to design

First visit; empty selection; search loading; matched, ambiguous, unknown, or
duplicate course; missing academic fact; request loading; mixed result statuses;
no alternatives; no syllabus evidence; optional AI failure; Core/backend
failure; edit and repeat check. Keep the original choices available when a
retry is possible.

## Visual and accessibility direction

- Arabic-first RTL layout; isolate course IDs and Latin snippets as LTR text.
- Use a restrained light palette and a neutral mono-dark palette with the same
  type hierarchy and status meaning. Define tokens before writing UI styles.
- Prioritize the student task with a clear grid and comfortable line length.
  Review layouts around 1440 px desktop, 768 px tablet, and 390 px phone.
- Use semantic controls, visible keyboard focus, readable error text, and
  status labels that do not depend on color. Motion should explain feedback,
  usually within 120-250 ms, and respect reduced-motion preferences.

## Implementation and visual gate

Before UI code: confirm technology, current UI owner, and the way the web
client calls the Python backend. After implementation: exercise valid,
ineligible, already-completed, and needs-review synthetic requests; inspect
desktop and phone screenshots; check RTL/LTR, keyboard use, overflow, warnings,
and failed AI/Core states. None of these visual or browser gates has run yet.
