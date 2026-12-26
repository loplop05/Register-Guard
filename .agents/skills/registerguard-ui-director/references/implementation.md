# Frontend implementation guidance

## Architectural boundary
The current frontend uses React, Vite, CSS Modules and CSS custom properties, with a FastAPI backend. Inspect the current files and approved handoffs before making implementation decisions. Tailwind and Motion are not approved additions by this skill. Preserve Python Core, contracts, source evidence and the Agent workflow.

## If React stack is approved
- Prefer small readable functional components, clear props, and local state before introducing state-management libraries.
- Prefer modern CSS and a few reusable design tokens to a heavy UI framework. Tailwind is a styling tool, not a license to put huge unreadable class lists in every component.
- Use Motion sparingly; respect reduced-motion settings.
- Keep mock fixtures separate from live API data. Distinguish sample UI status from actual verified academic results.
- Use semantic HTML for labels, inputs, buttons, headings, lists; keyboard interactions and visible focus states.
- Make course IDs directionally isolated (`dir="ltr"` on inline ID spans where appropriate), while Arabic text and layout use RTL.
- Handle request lifecycle: idle -> validation -> loading -> result or error; retain deterministic result when optional explanation fails.
- Do not add login, course registration, payment, grades, seat availability, graduation tracking, or admin features.

## API boundary
The frontend should send the established `AuditRequest` fields (`completed_course_ids`, `desired_course_ids`, `message`, and `academic_context` when available) and render the established `AuditReport` fields (`checks`, `alternatives`, `retrieved_evidence`, `answer`, `warnings`). Missing required academic facts may lead to `needs_review`; the UI must preserve that result. Backend eligibility is authoritative. Document any incompatible changes before implementing them.

## Deployment reality
Avoid claiming a feature works merely from mockups. Check actual local build, lint/tests when configured, response handling, and responsive screenshots. If backend isn't running, label demo screens as mocked.
