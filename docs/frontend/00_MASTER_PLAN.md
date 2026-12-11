# RegisterGuard — Frontend & UI/UX Master Plan
Version 1.2 | 2026-12-11 | Approved frontend direction; NOT an implemented frontend

## Mission
Build a memorable, calm, accessible, responsive academic planning web app. Not a generic AI dashboard. The signature interaction is a course-tree-driven workflow: understand the plan -> select completed and desired courses -> run a deterministic eligibility audit -> understand the result -> refine the plan.

## Verified source baseline
- Repo: https://github.com/loplop05/Register-Guard
- `main` includes Python `src/core`, `src/knowledge`, `src/agent`, `src/contracts.py`, tests and docs; no web frontend in README on review date.
- Existing team integration branch: `integration/Ammar`. Team features target integration, final reviewed release PR targets main. Ammar approves merges.
- Contract `AuditRequest`: `completed_course_ids: str[]`, `desired_course_ids: str[]`, `message: str`, optional `academic_context`.
- Contract `AuditReport`: `checks`, `alternatives`, `retrieved_evidence`, `answer`, `warnings`. Do NOT expose `retrieved_evidence` to browser.
- Core statuses: eligible, ineligible, already_completed, needs_review. Deterministic Core alone decides. Codes exactly seven ASCII digit strings; no numeric coercion.
- `src/agent/FRONTEND_OUTPUT_HANDOFF.md` requires server allowlist, fresh Core results, isolated threads, no raw AgentState/RAG details; student-facing source authorization remains gated.
- Production academic policy/knowledge verification and full live graph tests are NOT automatically cleared by frontend creation. UI mock results must be labeled DEMO.

## Architecture decision (approved direction)
- Use React + TypeScript + Vite and React Router as the frontend foundation. The styling architecture is not selected: compare CSS Modules with Tailwind and shadcn/ui during FE-AM-02 before freezing tokens and component conventions.
- Keep the initial architecture lightweight. Defer query/cache, animation, icon, graph-rendering, and API-mocking libraries until FE-AM-02 or implementation proves a specific need. The interactive course tree remains a central product requirement; a keyboard-accessible list and mobile drill-down are required too.
- The current repository exposes Python functions, not a REST API. A server adapter is a later Ammar-owned task after FE-AM-08 contract and security review. Do not treat the proposed API paths below as existing endpoints.
- Mock mode uses synthetic fixtures only, makes no backend calls, and keeps student selections in memory. Do not use real student records or persist student state in the browser.
- Keep the shared UI DTO separate from Python `AuditReport`. Do not pass raw `retrieved_evidence`, `AdvisorState`, internal warnings/reasons, fingerprints, diagnostics, or secrets to the browser.
- Reuse installed RegisterGuard and frontend design skills. Do not install new skills or dependencies before their approved task.

## Frontend ownership (approved 2026-12-11)
- **Ammar:** shared architecture, design system, router, mock client, S03 Overview, S10 About, integration, and any approved backend adapter.
- **Khaled:** S01 Landing, S02 Tutorial, S08 Advisor.
- **Abdullah:** S04 Course Tree, S05 Completed Courses, S09 Course Details.
- **Mohammad:** S06 Planner, S07 Eligibility Results.

This ownership applies only to frontend work. Python ownership is unchanged: Ammar owns contracts/Core/shared root configuration; Khaled owns Knowledge and academic data; Abdullah owns Agent; tests remain shared.

## Screens & interaction contracts
| ID | Screen | Core purpose | Actions | Owner | Backend need |
|---|---|---|---|---|---|
| S01 | Landing / Why RegisterGuard | Explain student pain and solution, authentic product voice | Explore, How it works, Start planning | Khaled | None |
| S02 | Guided Tutorial | Contextual 3-4 step onboarding with optional AI help | Next, Back, Skip, Restart, Continue | Khaled | Static initially; safe assistant later |
| S03 | Planning Workspace / Overview | Progress and next actions, not decorative metrics | Resume plan, Open tree, Start eligibility | Ammar | In-memory synthetic demo state only |
| S04 | Course Tree | Explore curriculum groups and prerequisites, check completed course on nodes | Search, section filter, zoom, select node, mark completed, add desired | Abdullah | Catalog read adapter later |
| S05 | Completed Courses | Explicit declaration of completed courses, sortable/searchable groups | Add/remove completed, undo, bulk select carefully | Abdullah | In-memory synthetic demo state only |
| S06 | Desired Courses / Planner | Assemble requested courses and academic facts | Add/remove, see selected, enter optional facts, run check | Mohammad | Builds AuditRequest |
| S07 | Eligibility Results | Transparent four-status outcomes, evidence boundary, alternatives | Inspect reason, missing prereqs, back to plan, retry, see safe alternatives | Mohammad | Sanitized AuditReport adapter |
| S08 | Advisor / Help | Educational explanations and guidance, separate from core decisions | Ask, suggested question, retry, clear conversation | Khaled | Sanitized Agent gateway later |
| S09 | Course Details | Course drawer from tree/search/results, avoid a page explosion | View dependency path, mark completed, add desired | Abdullah | Catalog facts only |
| S10 | About & Limitations | State pilot coverage and constraints | Read methodology, return to workspace | Ammar | None |

Navigation: public `Home` / `How it works`; workspace `Overview`, `Course Tree`, `My Courses`, `Eligibility`, `Ask RegisterGuard`; About and Limitations in footer. Course Details is a drawer on desktop and page/sheet on mobile. Tutorial is optional and never blocks experienced users.

## Shared browser-safe mock DTO
All owners design against one mock DTO owned by Ammar. This is a UI fixture contract, not a change to `src/contracts.py` or an approved API schema. FE-AM-08 will finalize any server mapping.

- `CourseCheck`: `course_id` as a seven-character ASCII digit string; `status` exactly `eligible | ineligible | already_completed | needs_review`; user-safe plain-text `reason`; `missing_prerequisites` as string IDs; and optional safe `unmet_conditions`.
- `Alternative`: `course_id` as a seven-character ASCII digit string, user-safe plain-text `reason`, and approved public references only when specifically cleared for display.
- `BrowserAuditResult`: `checks`, `alternatives`, optional safe `answer`, reviewed `safe_warnings`, and `data_mode: DEMO | LIVE`.
- Demo fixture content, course names, prerequisite edges, and student selections are synthetic and visibly marked DEMO. Student selections live in memory only.
- Never include `retrieved_evidence`, raw `source_ref` values, full `warnings`, `AdvisorState`, internal reasons, request/catalog fingerprints, stack traces, credentials, or real student data. Only add public references after approval and mapping to display-safe labels/URLs.

## Flow diagram
🏠 Landing -> 🧭 Tutorial (optional) -> 🌳 Course Tree -> ✅ Completed + 🎯 Desired -> 🛡️ Audit -> 📋 Results -> 💬 Advisor (explanations only) -> ↩ Refine

## Design identity — proposed tokens
Theme: Forest Green / Paper / Ink. Green reserved for actions and success; never use green alone to mean certified enrollment.
| Token | Value | Usage |
|---|---|---|
| brand-900 | #123A2A | top nav / focal typography |
| brand-700 | #166534 | primary buttons / active states |
| brand-600 | #20804C | hover only after contrast check |
| brand-100 | #DDF2E4 | subtle emphasis |
| canvas | #F8FAF7 | app background |
| surface | #FFFFFF | content surfaces |
| ink | #16231D | primary text |
| muted | #61736A | secondary text |
| line | #DEE7E0 | dividers |
| warning | #9A6700 | caution / needs review, paired with icon/text |
| danger | #B42318 | blocked / failed, paired with icon/text |
| done | #47718A | already completed, distinct from 'eligible' |
Fonts: Latin `Inter`, Arabic `IBM Plex Sans Arabic` (fallback `Noto Sans Arabic`); self-host or documented permitted provider. Headings 36/30/24, body 16, small 14, captions 12 minimum only for secondary metadata. 1.5 line height body, more for Arabic. IDs in `ui-monospace` with LTR isolation.

Spatial system: 8px base grid; 4/8/12/16/24/32/48/64 spacing; section width 1200px max; card radius 12px, not 24px everywhere; one 1px border, minimal shadows; large whitespace, readable course data; consistent 44px touch control preference.

### Signature visual element
Course journey ribbon (simple green connecting lines + small course nodes) on landing; in the real tree show accurate, inspectable prerequisite connections. Avoid big floating AI blobs, gradient-purple hero, glass stacks, neon, gratuitous charts, confetti, emoji-heavy controls, fake metrics.

## Layout blueprints
Desktop >= 1200: left nav 224-248px, content max 1100-1200px, optional right 300px contextual details. Tablet 768-1199: collapsible nav, one/two columns. Mobile 320-767: compact header + bottom or drawer nav; single-column cards; course tree uses focused list / dependency drill-down instead of unreadable free pan canvas. Do NOT simply shrink the graph. Respect RTL for Arabic content while isolating numeric IDs. Test width 320, 375, 768, 1024, 1440; 200% zoom.

## Component inventory
Shared (Ammar): AppShell, Nav, Topbar, PageHeader, Button, Tag/StatusBadge, SearchField, EmptyState, ErrorState, LoadingSkeleton, ConfirmDialog, CourseCard, CourseID, Disclaimer, Toast, Stepper, accessible form primitives. Features: TreeNode, TreeLegend, CourseDetailsDrawer (Abdullah); CourseSelector, DesiredTray, ContextQuestions, EligibilityResultCard, MissingPrerequisiteList, AlternativeCard (Mohammad); TutorialPanel, AssistantLauncher, ChatBubble, PromptSuggestion (Khaled).

## UI interaction states
For each screen: initial, loaded, loading, empty, error, keyboard-only, mobile, Arabic RTL, English LTR; for S07: eligible/ineligible/already_completed/needs_review/mixed, stale response rejected, malformed response, no answer, unavailable backend. For S04: missing/ambiguous course, no results, many nodes, disconnected group. For S08: unavailable model, safe fallback, clarification, long text.

## Motion rulebook
- 120-180ms hover/focus transitions; 180-240ms panel reveal; 240-320ms page transition only if it improves continuity.
- Animate opacity and small transform (<=8px); no content jumping or auto-rearranging graphs while reading.
- Respect `prefers-reduced-motion` and remove nonessential movement. No autoplay, scroll hijacking, parallax, loaders longer than the actual operation.
- Prefer CSS for microstates; Motion only for controlled layout transitions.

## Accessibility gate
WCAG 2.2 AA target: normal text 4.5:1, large text 3:1, UI boundaries/focus clearly identifiable; visible focus, semantic labels, keyboard tree/list alternative, touch size preferably >=44x44px; field errors announced and near fields; do not rely on colors; accessible alternatives to drag and drop. Screen-reader announcements after async eligibility responses. Never put status only in chart colors.

## Delivery phases / ordered dependencies
Use the official FE-AM-01 through FE-AM-11 backlog in `AMMAR_CODEX_ROADMAP.md`.
- **Mock-only phase:** FE-AM-01 docs (done); FE-AM-02 design and styling comparison; FE-AM-03 shared foundation; FE-AM-04/05/06 owner screens; FE-AM-07 integrated mock journey. This phase uses no backend or real student data.
- **Live backend phase:** FE-AM-08 DTO/API and threat model; FE-AM-09 approved server adapter; FE-AM-10 UI connection. These are separate from mock readiness and require their own review.
- **Release phase:** FE-AM-11 internal release/safety audit. This does not approve student-facing RG08 evidence, official registration claims, or a release merge; those require separate evidence/source approvals.

## Acceptance criteria
- End-to-end mock journey works with no network: landing -> tutorial -> course tree -> completed and desired -> results -> refine.
- UI DTO preserves all four Core statuses exactly; unknown is never visually green eligible.
- Mock mode uses synthetic fixtures, is visibly labeled DEMO, makes no network call, and keeps student state in memory.
- Every interactive element reachable by keyboard; focus visible; mobile 320px has no horizontal screen overflow; Arabic IDs remain LTR.
- In live mode, backend unavailable => honest error + retry, never synthetic success represented as live. Mock mode makes no backend request.
- No raw `retrieved_evidence`, AgentState, stack traces, keys, personal student information in client bundles/logs.
- Each PR owns a defined feature folder, screenshots, test evidence, clean diff, rollback notes.

## Repo layout (proposed, not currently present)
docs/frontend/                  # master plan, four owner handoffs, team checklist
frontend/src/app/{router,providers,layout}/
frontend/src/components/ui/        # Ammar shared primitives only
frontend/src/features/landing/      # Khaled
frontend/src/features/tutorial/     # Khaled
frontend/src/features/advisor/      # Khaled
frontend/src/features/course-tree/  # Abdullah
frontend/src/features/completed/    # Abdullah
frontend/src/features/course-details/ # Abdullah
frontend/src/features/planner/      # Mohammad
frontend/src/features/eligibility/  # Mohammad
frontend/src/features/overview/     # Ammar
frontend/src/features/about/        # Ammar
frontend/src/lib/{contracts,mockClient,fixtures}/ # Ammar; styling path follows FE-AM-02
frontend/tests/                    # split by feature; shared E2E coordination Ammar
src/api/                           # proposed later only if FE-AM-08/09 approve a server adapter

## Integration rules
1. Design planning can start independently from these shared docs. Implementation branches start from refreshed `integration/Ammar` after FE-AM-03 foundation is reviewed and merged. Proposed branch names: feat/ui-ammar-foundation, feat/ui-khaled-experience, feat/ui-abdullah-curriculum, feat/ui-mohammad-planner-results.
2. Avoid four people editing `App.tsx`, `package.json`, shared CSS, tokens, routes, API adapters. Ammar owns these; feature owners own their respective modules.
3. Feature owners export one page entry from their folder and add route request to Ammar rather than changing router directly.
4. Open PR into `integration/Ammar`; no commits to `main` and no automatic merges. Ammar reviews each; final PR to main only after approval.
5. Never change `src/contracts.py`, `src/core`, `src/knowledge`, or `src/agent` from a UI feature branch.
6. Before changes: git status/branch/fetch/diff. After: lint, typecheck, unit tests, browser tests, build, screenshots at 320/375/768/1024/1440px, 200% zoom and accessibility review, PR summary. Test scripts are introduced by FE-AM-03.

## API plan — proposed paths, NOT existing endpoints
- GET `/api/v1/catalog` -> catalog DTO `{course_id, name, category, prerequisite_ids, review_state, coverage}` after safe source filtering.
- POST `/api/v1/eligibility/check` -> body AuditRequest; server invokes `run_advisor` or direct fresh Core checks; response **sanitized** `checks`, `alternatives`, `answer`, `safe_warnings`, `metadata` only.
- POST `/api/v1/advisor/message` -> host-managed thread, plain user text; return only safe answer/clarification/approved operations; no raw graph state.
These paths are illustrative only and do not exist yet. FE-AM-08 must approve the actual contract, runtime validation, timeouts, authentication/session strategy, errors, and source allowlist. Client labels DEMO versus LIVE but does not enforce server authorization; Vite `VITE_*` settings are public. The client never trusts an LLM to set Core status.

## Safe result mapping
eligible -> green check + 'Eligible for review under available rules' (never 'registered')
ineligible -> red blocked + show missing prerequisites and failed conditions
already_completed -> blue/neutral completed + do not recommend repeating
needs_review -> amber unknown + explain required verification/unknown fields
All results carry permanent 'Advisory only — does not verify seats or official registration' notice and source coverage banner. Suggestions are not class availability.

## Design and development references
- Use the installed `frontend-design` skill for a deliberate product-specific visual direction and truthful on-screen content.
- Use the installed `modern-web-guidance` skill before implementing web platform behavior.
- Use the W3C WCAG 2.2 guidance for accessibility review. Figma MCP is available for editable design handoff; no new skill or dependency installation is part of FE-AM-01.
- FE-AM-02 compares CSS Modules with Tailwind and shadcn/ui. Do not choose a styling implementation or copy a component kit before that review.

## Anti-slop scorecard (review every design)
- Is the page specific to course planning (not a replaceable SaaS hero)?
- Is one main action obvious within 5 seconds?
- Is every number real / explicitly labeled demo?
- Are course IDs, prerequisites and uncertainty readable without clicking twice?
- Does the UI remain useful with AI unavailable?
- Is there one visual signature (course tree) rather than ten attention-grabbing widgets?
- Does mobile use a genuinely adapted interaction?
- Are empty/error/loading/reduced-motion/keyboard states finished?
- Are Green and typography used with discipline, not as decoration?
- Can the team explain each component's purpose in one sentence?
