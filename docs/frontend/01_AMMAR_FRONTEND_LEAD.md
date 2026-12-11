# Ammar — Frontend Lead, Design System & Integration
Proposed branch: `feat/ui-ammar-foundation` from refreshed `integration/Ammar` after the foundation task is approved.

## THINK
- I own shared architecture, design system, router, mock client, S03 Overview, S10 About, integration, and any approved backend adapter.
- React + TypeScript + Vite and React Router are approved as the foundation direction. FE-AM-02 compares CSS Modules with Tailwind and shadcn/ui before styling is frozen.
- Check latest backend contract and git status before implementation. This repository has Python functions, not a verified REST API.
- Avoid rewriting deterministic Core, agent, or knowledge code; make a thin server facade only after reviewing existing Python entrypoints.

## PLAN
- Own the AppShell, nav, shared components, router, mock client, S03 Overview, and S10 About/Limitations.
- Publish one browser-safe UI DTO and synthetic fixtures for all four statuses. Keep course IDs as strings.
- Publish visual tokens and one complete sample layout for other members to copy.
- Agree on named exports to compose teammate feature routes without file conflicts.
- Keep student selections in memory only; mock requests make no backend call and every result is marked DEMO.

## IMPLEMENT
1. Run `git status --short --branch`, `git fetch origin --prune`, review `AGENTS.md`, roadmap, current integration SHA.
2. Lead FE-AM-02 design planning and compare styling options before freezing the component conventions.
3. In FE-AM-03, scaffold `frontend/` with typecheck, lint, unit tests, browser smoke, and the shared mock client.
4. Make the shared shell, DTO, synthetic fixtures, Overview, and About pages.
5. Compose Abdullah, Khaled, and Mohammad page exports after their feature work; do not rewrite their feature internals.
6. Run the mock journey, contrast and keyboard checks, and responsive browser review; review one PR at a time.

## BACKEND CONNECTION
- You alone own API DTO validation and any separately approved server adapter. Existing repo does NOT expose a verified REST service.
- Server invokes current `run_advisor(AuditRequest)` for resolved checks, or validated Core path; NEVER infer status from LLM narrative.
- Allowlist only fresh Core checks, alternatives, safe answer, reviewed warning codes, and approved public names. Strip retrieved_evidence, raw AgentState, internal reasons/history, keys.
- A public client mode setting may label DEMO or LIVE, but it is not access control. Vite `VITE_*` values are bundled into browser code; never place secrets there. Mock remains the default until an adapter is approved.
- Validate 7-digit string IDs; reject malformed inputs; guard unknown facts, session separation, CORS and timeouts. Label all mock results DEMO.
- Coordinate pending evidence-source authorization before any student-facing syllabus exposure.

## ACCEPTANCE
- Shared UI design tokens locked and documented; overview and about responsive at 320/375/768/1440.
- Mock app builds/runs/tests; all teammates consume frozen fixture schema without editing shared files.
- API adapter contract approval includes example request/error/response and security allowlist before any connection.
- All PRs reviewed for UX, accessibility, backend safety and diff overlap; only Ammar approves merges.

## CODEX CHAT STARTER
Act as Ammar's RegisterGuard frontend integration engineer. First inspect Git state, AGENTS.md, AMMAR_CODEX_ROADMAP.md, current Python contracts, and the frontend readiness gates. Own shared architecture, tokens, router, mock client, S03/S10, integration, and an approved backend adapter. Use synthetic fixtures and in-memory student state. Do not modify other owners' feature folders or decide eligibility. Require explicit authorization before commit/push/merge. Give files, tests, screenshots, risks, and next action.
