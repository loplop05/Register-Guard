# RegisterGuard frontend foundation

Desktop web foundation for FE-AM-03. It uses React, TypeScript, Vite, React Router, and CSS Modules. The interface is English/Arabic with LTR/RTL switching. This delivery does not define a mobile layout.

## Start

```powershell
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. The default page is `/workspace`. Use the language button in the top bar to switch between English and Arabic.

## Checks

```powershell
npm run lint
npm run typecheck
npm run test:unit
npm run build
npm audit
```

All sample content carries a DEMO label. The mock client returns local, fixed fixtures only. The browser makes no backend calls and does not calculate eligibility. The four status strings in `src/lib/contracts.ts` must remain exact. IDs remain seven-character strings.

## Ownership and routes

| Owner | Routes | Folder |
| --- | --- | --- |
| Khaled | S01 `/`, S02 `/how-it-works`, S08 `/workspace/advisor` | `src/features/landing/`, `tutorial/`, `advisor/` |
| Ammar | S03 `/workspace`, S10 `/about`, shared app | `src/features/overview/`, `about/`, `src/app/`, `src/components/`, `src/lib/`, `src/styles/` |
| Abdullah | S04 `/workspace/tree`, S05 `/workspace/completed`, S09 `/workspace/course/:courseId` | `src/features/course-tree/`, `completed/`, `course-details/` |
| Mohammad | S06 `/workspace/planner`, S07 `/workspace/results` | `src/features/planner/`, `eligibility/` |

Teammates should implement only their feature folders and export a page component. Coordinate the route export with Ammar; do not edit `App.tsx`, `routes.ts`, AppShell, shared contracts, mock fixtures/client, global tokens or shared styles. The current routes are placeholders. Ammar composes the page exports into the shared router after review.

## Shared component inventory

- Layout: `AppShell`, sidebar, topbar, language switch, skip link.
- UI: `Button` variants, `Icon`, `StatusBadge` for the exact four Core statuses.
- Shared state: `AppStateProvider` owns in-memory language and synthetic course selections.
- Contracts and data: browser-safe types in `src/lib/contracts.ts`; fixed synthetic fixtures and asynchronous local mock client in `src/lib/fixtures/` and `src/lib/mockClient.ts`.
- Ammar screens: planning overview and About & Limitations.

## Branch workflow

This foundation starts from `integration/Ammar`. After Ammar publishes and the foundation PR is merged into that integration branch, each owner creates their own branch from refreshed `origin/integration/Ammar`, works only in their assigned feature folder, and opens a PR back to `integration/Ammar`. Do not push or merge directly to `main`. Ask Ammar to register any new route before implementation so the shared router remains a single-owner file.

## Design reference

The FE-AM-02 handoff and its actual HTML/CSS study are in `../docs/frontend/06_FE_AM_02_DESIGN_HANDOFF.md` and `../docs/frontend/visuals/`. FE-AM-02 team design review and accessibility gates remain open. This foundation keeps those decisions reviewable; it does not mark them complete.
