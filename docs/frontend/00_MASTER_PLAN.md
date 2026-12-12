# RegisterGuard — Frontend & UI/UX Master Plan
Version 1.5 | 2026-12-12 | Desktop/tablet first; mobile view deferred to the final UI stage

## After-MVP visual source

The [After-MVP Figma screen design](08_AFTER_MVP_DESIGN.md) is the visual reference for planning the After-MVP screens. Its mobile RTL frames are design concepts only; implementation stays deferred to the final mobile stage.

## Mission
Build a memorable, calm, accessible desktop/tablet academic planning web app. Not a generic AI dashboard. The signature interaction is a course-tree-driven workflow: understand the plan -> select completed and desired courses -> run a deterministic eligibility audit -> understand the result -> refine the plan. Mobile-specific layouts are deferred to the final UI stage.

## Verified source baseline
- Repo: https://github.com/loplop05/Register-Guard
- `integration/Ammar` includes the shared desktop frontend and local Python catalog/Core API. `main` release status must be refreshed before integration work.
- Existing team integration branch: `integration/Ammar`. Team features target integration, final reviewed release PR targets main. Ammar approves merges.
- Contract `AuditRequest`: `completed_course_ids: str[]`, `desired_course_ids: str[]`, `message: str`, optional `academic_context`.
- Contract `AuditReport`: `checks`, `alternatives`, `retrieved_evidence`, `answer`, `warnings`. Do NOT expose `retrieved_evidence` to browser.
- Core statuses: eligible, ineligible, already_completed, needs_review. Deterministic Core alone decides. Codes exactly seven ASCII digit strings; no numeric coercion.
- `src/agent/FRONTEND_OUTPUT_HANDOFF.md` requires server allowlist, fresh Core results, isolated threads, no raw AgentState/RAG details; student-facing source authorization remains gated.
- The project-reviewed pilot catalog is real repository data. It is not a university SIS feed or certified registration policy. A student-record integration, public deployment, and full live Agent/Knowledge graph are not provided by the local API.

## Architecture decision (approved direction)
- Use React + TypeScript + Vite, React Router, CSS Modules, shared CSS variables, and the Forest Green / Paper / Ink design system.
- Keep the architecture lightweight. S04 uses `@xyflow/react` for graph interaction and `dagre` for layout. The interactive course tree must have a keyboard-accessible list alternative. Mobile-only navigation and screen layouts are deferred to the final UI stage.
- `src/api/` provides a local FastAPI boundary for the project catalog and deterministic Core. The Vite `/api` proxy connects the browser to this service during development. It binds to loopback in the documented startup flow and is not a public deployment configuration.
- Student-entered course selections remain in memory only. Do not retrieve or persist real student records. Do not represent the project catalog as university-connected data.
- Keep the shared UI DTO separate from Python `AuditReport`. Do not pass raw `retrieved_evidence`, `AdvisorState`, internal warnings/reasons, fingerprints, diagnostics, or secrets to the browser.
- Reuse installed RegisterGuard and frontend design skills. Do not install new skills or dependencies before their approved task.

## Frontend ownership (approved 2026-12-11)
- **Ammar:** shared architecture, design system, router, API client and local API adapter, S03 Overview, S10 About, integration.
- **Khaled:** S01 Landing, S02 Tutorial, S08 Advisor.
- **Abdullah:** S04 Course Tree, S05 Completed Courses, S09 Course Details.
- **Ammar:** S06 Planner and S07 Eligibility Results, taken over from Mohammad on 2026-12-13.

This ownership applies only to frontend work. Python ownership is unchanged: Ammar owns contracts/Core/shared root configuration; Khaled owns Knowledge and academic data; Abdullah owns Agent; tests remain shared.

## Screens & interaction contracts
| ID | Screen | Core purpose | Actions | Owner | Backend need |
|---|---|---|---|---|---|
| S01 | Landing / Why RegisterGuard | Explain student pain and solution, authentic product voice | Explore, How it works, Start planning | Khaled | None |
| S02 | Guided Tutorial | Contextual 3-4 step onboarding with optional AI help | Next, Back, Skip, Restart, Continue | Khaled | Static initially; safe assistant later |
| S03 | Planning Workspace / Overview | Orient to the reviewed catalog and next actions, not decorative metrics | Open tree, continue to planner, read scope | Ammar | Live project catalog API |
| S04 | Course Tree | Explore curriculum groups and prerequisites, check completed course on nodes | Search, section filter, zoom, select node, mark completed, add desired | Abdullah | Live project catalog API |
| S05 | Completed Courses | Explicit declaration of completed courses, sortable/searchable groups | Add/remove completed, undo, bulk select carefully | Abdullah | In-memory selection state |
| S06 | Desired Courses / Planner | Assemble requested courses and optional academic facts | Add/remove, see selected, enter facts, run check | Ammar | Shared EligibilityRequest + deterministic Core API |
| S07 | Eligibility Results | Transparent four-status outcomes, rule scope, alternatives | Inspect reason/conditions, missing prereqs, back to plan, retry | Ammar | Browser-safe deterministic Core response |
| S08 | Advisor / Help | Educational explanations and guidance, separate from core decisions | Ask, suggested question, retry, clear conversation | Khaled | Sanitized Agent gateway later |
| S09 | Course Details | Course drawer from tree/search/results, avoid a page explosion | View dependency path, mark completed, add desired | Abdullah | Catalog facts only |
| S10 | About & Limitations | State pilot coverage and constraints | Read methodology, return to workspace | Ammar | None |

Navigation: public `Home` / `How it works`; workspace `Overview`, `Course Tree`, `My Courses`, `Eligibility`, `Ask RegisterGuard`; About and Limitations in footer. Course Details is a desktop drawer. Tutorial is optional and never blocks experienced users.

## Shared browser-safe API DTO
All owners use the Ammar-owned browser-safe DTO and the local API client. The DTO is intentionally separate from `src/contracts.py` and the internal `AuditReport`; the API maps the Core result to the safe browser response.

- `CourseCheck`: `course_id` as a seven-character ASCII digit string; `status` exactly `eligible | ineligible | already_completed | needs_review`; user-safe plain-text `reason`; `missing_prerequisites` as string IDs; and optional safe `unmet_conditions`.
- `Alternative`: `course_id` as a seven-character ASCII digit string, user-safe plain-text `reason`, and approved public references only when specifically cleared for display.
- `BrowserAuditResult`: Core `checks`, safe alternatives, an advisory notice, and `data_source: project_reviewed_pilot`.
- `CatalogCourse.name_en` is optional and nullable. The API does not create translations; Khaled may add reviewed English names to the owned catalog data.
- Shared selections use `completed` and `desired` in memory. The provider sends canonical `completed_course_ids` and `desired_course_ids`; the API temporarily accepts the shorter names as a compatibility bridge.
- Academic record inputs start as unknown and remain in memory. Exemptions are passed separately as `exempted_course_ids` and never count as passed hours.
- A result is fresh only for the selection, academic context, and catalog revision used for its Core request. Changed inputs stale prior results and late responses are ignored.
- Course and prerequisite content is loaded from repository catalog files. Student selections live in memory only. Synthetic student inputs are restricted to tests.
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
Desktop >= 1200: left nav 224-248px, content max 1100-1200px, optional right 300px contextual details. Tablet 768-1199: 220px nav with one/two-column content. Current scope is desktop and tablet web (768px and wider). Respect RTL for Arabic content while isolating numeric IDs. Test width 768, 1024, and 1440 in the current stage.

### Mobile is the final UI stage
Do not build mobile-only navigation, page variants, or mobile screenshots during the current feature and API integration stages. Complete the desktop/tablet screens, shared routing, FastAPI journey, and desktop/tablet keyboard/accessibility checks first. As the last UI stage, add the mobile layout and navigation, then verify 320px/375px widths and 200% zoom/reflow. The course-tree keyboard list alternative remains required now because it is an accessibility path, not a mobile-only feature.

## Component inventory
Shared (Ammar): AppShell, Nav, Topbar, PageHeader, Button, Tag/StatusBadge, SearchField, EmptyState, ErrorState, LoadingSkeleton, ConfirmDialog, CourseCard, CourseID, Disclaimer, Toast, Stepper, accessible form primitives. Features: TreeNode, TreeLegend, CourseDetailsDrawer (Abdullah); CourseSelector, DesiredTray, ContextQuestions, EligibilityResultCard, MissingPrerequisiteList, AlternativeCard (Ammar); TutorialPanel, AssistantLauncher, ChatBubble, PromptSuggestion (Khaled).

## UI interaction states
For each screen: initial, loaded, loading, empty, error, keyboard-only, tablet, Arabic RTL, English LTR; for S07: eligible/ineligible/already_completed/needs_review/mixed, stale response rejected, malformed response, no answer, unavailable backend. For S04: missing/ambiguous course, no results, many nodes, disconnected group. For S08: unavailable model, safe fallback, clarification, long text.

## Motion rulebook
- 120-180ms hover/focus transitions; 180-240ms panel reveal; 240-320ms page transition only if it improves continuity.
- Animate opacity and small transform (<=8px); no content jumping or auto-rearranging graphs while reading.
- Respect `prefers-reduced-motion` and remove nonessential movement. No autoplay, scroll hijacking, parallax, loaders longer than the actual operation.
- Prefer CSS for microstates; Motion only for controlled layout transitions.

## Accessibility gate
WCAG 2.2 AA target: normal text 4.5:1, large text 3:1, UI boundaries/focus clearly identifiable; visible focus, semantic labels, keyboard tree/list alternative; field errors announced and near fields; do not rely on colors; accessible alternatives to drag and drop. Screen-reader announcements after async eligibility responses. Never put status only in chart colors. Apply mobile touch-target sizing during the final mobile stage.

## Delivery phases / ordered dependencies
Use the official FE-AM-01 through FE-AM-11 backlog in `AMMAR_CODEX_ROADMAP.md`.
- **Foundation:** FE-AM-01 planning; FE-AM-02 visual design (team and accessibility gates still open); FE-AM-03 shared desktop foundation and local API completed on Ammar's feature branch; owner screens FE-AM-04/05/06 remain in progress; FE-AM-07 live integrated journey is not complete.
- **Live data integration:** FE-AM-08 DTO and boundary review is implemented locally but needs team/security review; FE-AM-09 local adapter is implemented for catalog and deterministic Core only; FE-AM-10 screen connection remains open until feature owners connect their screens and end-to-end checks pass.
- **Final UI stage:** After all desktop/tablet screens are routed, the full FastAPI journey is verified, and desktop/tablet accessibility checks pass, implement mobile layouts/navigation and run 320px, 375px, and 200% zoom/reflow checks.
- **Release phase:** FE-AM-11 internal release/safety audit. This does not approve student-facing RG08 evidence, official registration claims, or a release merge; those require separate evidence/source approvals.

## Acceptance criteria
- End-to-end local journey reads the project catalog and passes user-entered plan data to the deterministic Core. Teammate-owned screens and end-to-end integration are still open.
- UI DTO preserves all four Core statuses exactly; unknown is never visually green eligible.
- The browser does not calculate status or show synthetic success; unavailable API responses remain visible as errors.
- Every interactive element reachable by keyboard; focus visible; desktop and tablet layouts have no horizontal screen overflow; Arabic IDs remain LTR.
- If the local API is unavailable, show an honest error and retry path; never replace a failed request with synthetic success.
- No raw `retrieved_evidence`, AgentState, stack traces, keys, personal student information in client bundles/logs.
- Each PR owns a defined feature folder, screenshots, test evidence, clean diff, rollback notes.

## Repository layout
docs/frontend/                         # design plan, handoff, and visual evidence
frontend/src/app/App.tsx               # Ammar's route composition
frontend/src/app/router/               # route metadata and temporary placeholders
frontend/src/app/state/                # shared in-memory state and hooks
frontend/src/components/{layout,ui}/   # shared shell and primitives
frontend/src/features/{overview,about}/ # Ammar's screens
frontend/src/features/{landing,tutorial,advisor}/ # Khaled's screens
frontend/src/features/{course-tree,completed,course-details}/ # Abdullah's screens
frontend/src/features/{planner,results}/ # Ammar's screens
frontend/src/lib/{contracts.ts,apiClient.ts} # browser-safe contract and transport
frontend/src/styles/                   # shared CSS tokens and global styles
src/api/                               # Ammar's local catalog/Core API adapter

## Integration rules
1. Feature owners start implementation branches from refreshed `origin/integration/Ammar`. Suggested branch names: `feat/ui-khaled-experience`, `feat/ui-abdullah-curriculum`, and `feat/ui-mohammad-planner-results`.
2. Avoid four people editing `App.tsx`, `package.json`, shared CSS, tokens, routes, API adapters. Ammar owns these; feature owners own their respective modules.
3. Feature owners export one page entry from their folder and add route request to Ammar rather than changing router directly.
4. Open PR into `integration/Ammar`; no commits to `main` and no automatic merges. Ammar reviews each; final PR to main only after approval.
5. Never change `src/contracts.py`, `src/core`, `src/knowledge`, or `src/agent` from a UI feature branch.
6. Before changes: git status/branch/fetch/diff. During the current desktop/tablet stage run lint, typecheck, unit tests, build, screenshots at 768/1024/1440px, and desktop/tablet accessibility review. Run 320/375px and 200% zoom/reflow checks in the final mobile stage.

## Local API boundary — development only
- GET `/api/v1/catalog` -> catalog DTO `{course_id, name, category, prerequisite_ids, review_state, coverage}` after safe source filtering.
- POST `/api/v1/eligibility/check` -> body AuditRequest; server invokes `run_advisor` or direct fresh Core checks; response **sanitized** `checks`, `alternatives`, `answer`, `safe_warnings`, `metadata` only.
- POST `/api/v1/advisor/message` -> host-managed thread, plain user text; return only safe answer/clarification/approved operations; no raw graph state.
`GET /api/v1/health`, `GET /api/v1/catalog`, and `POST /api/v1/eligibility/check` exist in `src/api/`. The advisor-message endpoint is not implemented. This local adapter has no authentication, university SIS integration, or public-host security configuration; keep it on loopback. Before any hosted deployment, review authentication/session controls, CSRF/origin policy, rate limits, security headers, error handling, and data-retention requirements. The client never trusts an LLM to set Core status.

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
- Does the tablet web layout preserve the same task flow?
- Are empty/error/loading/reduced-motion/keyboard states finished?
- Are Green and typography used with discipline, not as decoration?
- Can the team explain each component's purpose in one sentence?
