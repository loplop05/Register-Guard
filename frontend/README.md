# RegisterGuard web frontend

The browser reads the project-reviewed pilot catalog through the Python API and
sends eligibility requests to the deterministic Core. It does not calculate
eligibility. The pilot catalog is project data, not a university SIS feed or
official registration policy. User-entered course selections remain in memory
and are not persisted by this API.

## Run locally

Use two terminals from the repository root.

Terminal 1 starts the API from the real project catalog and rules:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

Terminal 2 starts the web client and its same-origin `/api` proxy:

```powershell
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. The application needs both processes. If the API
is unavailable, catalog loading and checks show an error with a retry path.
Run the API on loopback only; this local service does not provide sign-in or
production deployment controls.

## API and shared state

- `GET /api/v1/health` confirms that the project catalog loads.
- `GET /api/v1/catalog` returns browser-safe course data from `data/plan/`.
- `POST /api/v1/eligibility/check` calls the deterministic Core and returns
  its exact course status values plus safe alternatives.
- `src/lib/apiClient.ts` is the browser transport boundary.
- `AppStateProvider` shares the loaded catalog, in-memory course selection,
  request state, and Core result across feature screens.
- Browser response types are in `src/lib/contracts.ts`. IDs remain seven
  ASCII digits represented as strings. No internal evidence or source refs are
  sent to the browser.

Do not add browser-side eligibility rules. Do not route eligibility decisions
through an LLM. The four Core status strings must stay exact. This service does
not access university student records, seats, timetable data, or official
registration systems.

## Checks

```powershell
npm run lint
npm run typecheck
npm run test:unit
npm run build
npm audit
```

Python API and Core checks run from the repository root:

```powershell
python -m pytest -q
python -m compileall -q src tests
```

The frontend unit suite stubs the HTTP boundary to test rendering in isolation.
API tests load the repository's actual catalog and call the real deterministic
Core; test student inputs are synthetic.

## Ownership and routes

| Owner | Routes | Feature folder |
| --- | --- | --- |
| Khaled | S01 `/`, S02 `/how-it-works`, S08 `/workspace/advisor` | `src/features/landing/`, `tutorial/`, `advisor/` |
| Ammar | S03 `/workspace`, S10 `/about`, shared shell/state/API/router | `src/features/overview/`, `about/`, `src/app/`, `src/components/`, `src/lib/`, `src/styles/` |
| Abdullah | S04 `/workspace/tree`, S05 `/workspace/completed`, S09 `/workspace/course/:courseId` | `src/features/course-tree/`, `completed/`, `course-details/` |
| Mohammad | S06 `/workspace/planner`, S07 `/workspace/results` | `src/features/planner/`, `eligibility/` |

Feature owners should change only their assigned feature folders and export
page components. Coordinate with Ammar to connect reviewed exports to the
shared router. The shared browser data boundary is `src/lib/contracts.ts`,
`src/lib/apiClient.ts`, and `useAppState()` from `src/app/state/useAppState.ts`.
It exposes the catalog, in-memory selection, `checkEligibility(request)`, and
request/result/error state. Do not change AppShell, routes, shared contracts,
API transport, global tokens, or app state without coordinating with Ammar.
The shared route composition is in `src/app/App.tsx`; route metadata and
temporary owner placeholders are in `src/app/router/`.

## Branch workflow

Team feature branches start from refreshed `origin/integration/Ammar` and open
PRs back to `integration/Ammar`. Do not push or merge to `main`. Before syncing,
commit or preserve personal work; then fetch and create the feature branch from
the current integration tip. Ask Ammar to register a new route before adding
one so routing remains a shared responsibility.

FE-AM-02 team design review and accessibility gates remain open. This foundation
does not mark those gates complete.
