# Ammar — Frontend Lead, Design System & Integration
Foundation branch: `feat/ammar-live-core-workflow`, based on refreshed `integration/Ammar`.

## THINK
- I own shared architecture, design system, router, browser API client and local API adapter, S03 Overview, S10 About, and integration.
- React + TypeScript + Vite, React Router, and CSS Modules with shared CSS tokens are the approved foundation.
- The local API serves the project-reviewed pilot catalog and calls deterministic Core. It does not connect to a university SIS or retrieve student records.
- Avoid rewriting deterministic Core, agent, or knowledge code; make a thin server facade only after reviewing existing Python entrypoints.

## PLAN
- Own the AppShell, navigation, shared components, router, API client, S03 Overview, and S10 About/Limitations.
- Publish one browser-safe DTO and use real project catalog records. Keep course IDs as seven-digit ASCII strings.
- Publish visual tokens and one complete sample layout for other members to copy.
- Agree on named exports to compose teammate feature routes without file conflicts.
- Keep user-entered selections in memory only. Do not fabricate success or calculate eligibility in the browser.

## IMPLEMENT
1. Run `git status --short --branch`, `git fetch origin --prune`, review `AGENTS.md`, roadmap, current integration SHA.
2. Lead FE-AM-02 design planning and compare styling options before freezing the component conventions.
3. In FE-AM-03, maintain `frontend/` with typecheck, lint, unit tests, browser smoke, and the local API connection.
4. Maintain the shared shell, DTO, Overview, and About pages against the live project catalog and deterministic Core response.
5. Compose Abdullah, Khaled, and Mohammad page exports after their feature work; do not rewrite their feature internals.
6. Run the local data journey, contrast and keyboard checks, and desktop/tablet browser review; review one PR at a time. Defer mobile layouts and mobile screenshots to the final UI stage after route and API integration.

## BACKEND CONNECTION
- `src/api/` owns local API input validation and safe DTO mapping. The endpoints are `/api/v1/health`, `/api/v1/catalog`, and `/api/v1/eligibility/check`.
- The check endpoint invokes `load_catalog`, `load_academic_rules`, `check_eligibility`, and `find_alternatives`. It does not invoke an LLM or trust narrative for status.
- The browser receives Core statuses, safe reasons/conditions, alternatives, and the advisory notice. It never receives retrieved evidence, raw AgentState, raw source references, internal diagnostics, keys, or real student records.
- Vite proxies same-origin `/api` requests to a loopback API. Keep it local; the adapter has no authentication or production-host controls. Do not add secrets to `VITE_*` settings.
- Validate seven ASCII digit IDs and fail closed on unavailable catalog/rules. The browser never calculates eligibility.
- Coordinate pending evidence-source authorization before any student-facing syllabus exposure.

## ACCEPTANCE
- Shared UI design tokens documented; overview and about work at desktop/tablet widths. Mobile-specific UI is the final stage.
- Local frontend reads the project catalog; Core endpoint returns its unchanged status; teammate screens use the frozen shared browser DTO and state hook.
- Team design review, accessibility gates, public deployment security, SIS connection, teammate screens, and end-to-end journey remain explicit open gates.
- All PRs reviewed for UX, accessibility, backend safety and diff overlap; only Ammar approves merges.

## CODEX CHAT STARTER
Act as Ammar's RegisterGuard frontend integration engineer. First inspect Git state, AGENTS.md, AMMAR_CODEX_ROADMAP.md, current Python contracts, and frontend gates. Own shared architecture, tokens, router, API client, local API adapter, S03/S10, and integration. Use repository catalog data and in-memory user selections. Do not modify other owners' feature folders or decide eligibility in the browser. Require explicit authorization before commit/push/merge. Give files, tests, screenshots, risks, and next action.
