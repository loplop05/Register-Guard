# RegisterGuard web frontend

The browser reads the project-reviewed pilot catalog through the Python API and
sends eligibility requests to the deterministic Core. It does not calculate
eligibility. The pilot catalog is project data, not a university SIS feed or
official registration policy. User-entered course selections remain in memory
and are not persisted by this API.

## Run locally

For the complete local Advisor workflow, install dependencies below, configure
the ignored root `.env`, and run this command from PowerShell or CMD:

```text
powershell -NoProfile -File scripts/start-registerguard-local.ps1
```

The launcher uses `.venv/Scripts/python.exe`, backend port 8018 and frontend
port 4188. It validates private artifacts, starts both servers, checks health
and messaging through the proxy, and opens the browser. Ctrl+C stops its owned
process trees. Existing port occupants are never terminated. Use `-NoBrowser`
to suppress opening and `-CheckOnly` for artifact validation without servers.
Use `-BackendPort` and `-FrontendPort` to choose other free ports.

Supply `-EvaluatedIndex <path>` (or inherited `RG08_INDEX`) and
`-ProjectIndex <path>` for the approved private artifacts. Optional
`-BackendEnvironment`, `-PythonPath`, `-ReferenceDirectory` and
`-DisplayManifest` select other local resources. `-WithoutProjectInformation`
disables the separate local projection while retaining strict-index checks.
Missing artifacts fail visibly; they must be obtained through restricted handoff.
The evaluated index was recovered under the user's `RG08_Backups` directory
and verified against its pin. The private V6 projection remains missing.
Readiness is not live-provider verification; publication stays `review_pending`.
Diagnostic `-Mode backend`, `-Mode frontend`, and `-Mode verify` remain available.

For manual diagnosis, use two terminals from the repository root. Python 3.11 is the supported
runtime. In PowerShell, create the project virtual environment if it does not
exist, then install the API requirements into that environment:

Terminal 1 starts the API from the real project catalog and rules:

```powershell
if (-not (Test-Path .venv\Scripts\python.exe)) { py -3.11 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

Terminal 2 starts the web client and its same-origin `/api` proxy:

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open the URL printed by Vite. The application needs both processes. If the API
is unavailable, catalog loading and checks show an error with a retry path.
The shared header has desktop and compact navigation in English and Arabic.
Planning and More are disclosure buttons; Course details remains a contextual
route. Planner and Results are integrated with the deterministic Core API;
they remain advisory preparation tools, not official registration. Mobile
accessibility and the broader release gates remain tracked under AM-09 and
AM-35. The navigation implementation plan,
browser measurements and before/after captures are in
`docs/frontend/TOP_NAVIGATION_REDESIGN.md` and
`frontend/artifacts/screenshots/navigation/`.
Advisor messaging defaults to disabled. For an authorized local full-stack
session, copy `.env.example` to the ignored root `.env` and configure
`OPENAI_API_KEY` for the backend only. The production model is fixed to
`gpt-6-luna`; tests and dependency installation do not call OpenAI. Set
`RG08_INDEX` to the evaluated index when local Knowledge content is needed.
Set these variables in the API PowerShell session before starting Uvicorn:

```powershell
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4180'
python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

Readiness reports whether the API key is configured; it does not verify live
provider availability. Missing credentials, provider errors, and invalid
outputs use the deterministic fallback. Do not place the key in frontend
variables or browser storage.

Use the same loopback origin in the browser. Set the origin to your actual
Vite port if it differs. Readiness starts an HttpOnly, same-site local
conversation session. The backend requires that session and the exact
browser origin for message and reset requests. GitHub Pages keeps messaging
disabled. RG08 candidate evidence remains private under `review_pending`.
Conversational positive eligibility claims are held for review while Agent
fact grounding receives broader validation. Use the structured Core check for
course status based on explicitly entered facts.
### Authenticated full-stack deployment

Leave messaging disabled until the team approves the deployment. For an
approved deployment, serve the frontend and API on the same HTTPS origin.
Keep the API on a private listener behind an identity-aware proxy. The proxy
must authenticate and authorize each user, strip inbound
`X-RG-Advisor-Subject` and `X-RG-Proxy-Secret`, then inject the authenticated
subject and a separate server-to-server secret. Configure
`RG_ADVISOR_MESSAGING=proxy`, the exact HTTPS `RG_ADVISOR_ORIGIN`, and the
matching random `RG_ADVISOR_PROXY_SECRET` (at least 32 ASCII characters) in
backend and proxy secret storage. Keep both secrets out of browser code,
build variables, and logs.

Deploy as one API worker until shared quotas and conversation storage are
available. Admission allows six messages per minute per identity and 30
total, with two concurrent jobs. The Advisor shares one 30-second deadline
across routing, lookups, Knowledge generation, retries and drafting. A worker
slot remains counted until timed-out work finishes. Enforce additional ingress
rate and body-size limits, access revocation, TLS and log redaction at the
proxy. Verify header stripping and direct-access prevention, run an
authenticated acceptance test, and resolve production dependency findings
before public operation. Academic release remains a separate approval.
[OWASP REST security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
[OWASP CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## API and shared state

- `GET /api/v1/health` confirms that the project catalog loads.
- `GET /api/v1/catalog` returns browser-safe course data from `data/plan/`.
- `POST /api/v1/eligibility/check` calls the deterministic Core and returns
  its exact course status values plus safe alternatives.
- `GET /api/v1/advisor/readiness` reports runtime configuration, caller
  messaging availability, and academic publication separately.
- `POST /api/v1/advisor/message` accepts a question and optional conversation
  ID; it returns only a reply kind, text, and opaque conversation ID.
- `POST /api/v1/advisor/reset` clears a conversation owned by the caller.
  Conversations expire after 30 minutes, allow 20 turns, and stay in process memory.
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
| Ammar | S01 `/`, S02 `/how-it-works`, S03 `/workspace`, S06 `/workspace/planner`, S07 `/workspace/results`, S10 `/about`, shared shell/state/API/router | `src/features/landing/`, `tutorial/`, `overview/`, `planner/`, `eligibility/`, `about/`, `src/app/`, `src/components/`, `src/lib/`, `src/styles/` |
| Khaled | S08 `/workspace/advisor` | `src/features/advisor/`, `src/knowledge/`, `data/knowledge/`, `data/plan/` |
| Abdullah | S04 `/workspace/tree`, S05 `/workspace/completed`, S09 `/workspace/course/:courseId` | `src/features/course-tree/`, `completed/`, `course-details/` |
| Mohammad | Future UI work, pending confirmation | To be agreed |

Feature owners should change only their assigned feature folders and export
page components. Coordinate with Ammar to connect reviewed exports to the
shared router. The shared browser data boundary is `src/lib/contracts.ts`,
`src/lib/apiClient.ts`, and `useAppState()` from `src/app/state/useAppState.ts`.
The provider exposes the catalog, in-memory selection, completed-course
actions, optional academic context, result freshness, and
`checkEligibility(message?)`. It builds the canonical API request from the
shared state. The shared route composition is in `src/app/App.tsx`; route
metadata and temporary owner placeholders are in `src/app/router/`.
Abdullah's proposed S04/S05/S09 exports and current route contract are recorded
in `docs/frontend/07_ABDULLAH_ROUTE_HANDOFF.md`; confirm the open S05/S09
presentation decisions before relying on them.

### Abdullah and Mohammad shared-state contract

- `selection.completed` and `selection.desired` are shared course ID lists.
  Use `addCompletedCourse`, `removeCompletedCourse`, `setCompletedCourses`,
  and `toggleDesired`. IDs remain seven-character strings with leading zeroes,
  and a course cannot be in both lists.
- `academicRecord.status` starts as `unknown`. Missing facts stay unknown. Use
  `setAcademicContext(context)` for user-entered facts or
  `setAcademicContext(null)` to mark the record unknown again. This is only
  in-memory user input; it does not mean a university transcript was verified.
  Exemptions stay in `academic_context.exempted_course_ids` and do not become
  completed or passed credit hours.
- `isAuditResultFresh` is true only while the current selection, academic
  context, and catalog revision match the inputs used for the last Core check.
  Input changes mark an existing result stale. Responses that return after an
  input change are ignored. Never present a stale status as current.
- `checkEligibility(message?)` sends `completed_course_ids` and
  `desired_course_ids` to the local API. The API accepts `completed` and
  `desired` as a compatibility bridge; new feature screens should use the
  shared provider.
- `CatalogCourse.name_en` is optional and may be `null`. Show it when supplied;
  otherwise show `name_ar`. Khaled owns adding reviewed English names to the
  catalog. Do not invent translations in frontend screens.
- S04 can use `@xyflow/react` for the interactive graph and `dagre` for layout;
  import `@xyflow/react/dist/style.css` in its feature entry. Keep a
  keyboard-accessible list alternative. Shared mobile navigation and reflow
  have browser coverage; native zoom and full feature-screen mobile acceptance
  remain open.

Do not change routes, API transport, global tokens, or shared app state without
coordinating with Ammar. The shared route composition is in `src/app/App.tsx`;
route metadata and temporary owner placeholders are in `src/app/router/`.

## Branch workflow

Team feature branches start from refreshed `origin/integration/Ammar` and open
PRs back to `integration/Ammar`. Do not push or merge to `main`. Before syncing,
commit or preserve personal work; then fetch and create the feature branch from
the current integration tip. Ask Ammar to register a new route before adding
one so routing remains a shared responsibility.

FE-AM-02 team design review and accessibility gates remain open. This foundation
does not mark those gates complete.
