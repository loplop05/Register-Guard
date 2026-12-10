# Abdullah — Course Tree, Completed Courses & Course Details
Proposed branch `feat/ui-abdullah-curriculum` after foundation merge.

## THINK
The interactive course tree is RegisterGuard's central product requirement. Prerequisite relationships must be informative, not an aesthetic random graph. Unknown or unreviewed edges never imply eligibility.

## PLAN
Own S04 Course Tree, S05 Completed Courses, S09 Course Details Drawer/Sheet.
- Tree: curriculum section filters, search by Arabic/English name or exact seven-digit course ID, legible node labels, arrows for prerequisite direction, zoom/reset, keyboard-accessible equivalent list. Do not show every edge globally on mobile.
- Node status: `completed` is a student selection only; `selected desired` is a planning selection; eligibility status appears ONLY after Core check. Different icons/text, not just color.
- Completed: grouped list with checkboxes, count, search, undo; preserve course ID string; distinguish completed from exemption.
- Details: course name, code, group, verified prerequisite summary, review coverage and actions; no unsupported credit values.

## IMPLEMENT
- Own `features/course-tree`, `features/completed`, `features/course-details` only.
- Keep an interactive tree in the design. During FE-AM-02, compare a graph renderer with a simpler interactive tree/list before selecting a library. Provide a keyboard-accessible list and focused mobile drill-down either way.
- Use only synthetic course fixtures in mock work; do not place the real pilot catalog or unapproved source content in the browser.
- Keep selection in shared app state interface owned by Ammar; do not create conflicting global state.
- Provide tests: preserve leading zeros, add/remove, ambiguous ID, no match, unknown prerequisite, keyboard/list operation, mobile drill-down, and the current 61-course pilot-sized synthetic fixture. Treat larger-scale performance as a measured follow-up.
- Do not turn unreviewed catalog items green or draw missing prerequisites as confirmed edges.

## BACKEND CONNECTION
- Consume the shared synthetic browser-safe fixture during mock development. Any later real catalog endpoint remains proposed and must expose only approved public fields; matcher outcomes `matched|ambiguous|not_found` require selection or clarification.
- Never calculate eligibility in React; show known prerequisites for explanation only. Actual result is the Core's CourseCheck.
- Backend knowledge source restrictions apply: no raw syllabus/evidence documents pushed into client. Course details show only approved public catalog fields.

## ACCEPTANCE
- Course tree visually communicates dependency and student choices, is usable on touch/mobile/keyboard, and supports category groups.
- Changes in completed course selection are reflected in planner without hidden mutations; selection is not 'university verified'.
- No invented prerequisite, credits, verification status or source link.

## CODEX CHAT STARTER
I am Abdullah planning RegisterGuard S04 Course Tree, S05 Completed Courses, and S09 Course Details. Read AGENTS.md, `docs/frontend/00_MASTER_PLAN.md`, this file, and the shared browser-safe DTO. Python Knowledge remains Khaled-owned. Keep the interactive course tree central and design its keyboard and mobile list alternative. Use synthetic fixtures and seven-digit string IDs. Do not decide eligibility, expose restricted knowledge, or edit shared router/DTO or another owner's files. Report design decisions, open contract requests, risks, and proposed tests.
