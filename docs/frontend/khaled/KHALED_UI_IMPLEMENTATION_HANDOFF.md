# FE-AM-04 — Khaled UI implementation candidate

Date: 2026-12-11. Base: `e7d0ca480d9d3a97f1ce19456d1033320015a588`. Target branch: `feat/ui-khaled-experience`. Status: implementation draft for owner review; design approval not independently confirmed; DO NOT MERGE YET.

## Delivered
- S01 `Landing`: bilingual hero, conceptual course journey, problem, three planning steps, advisory notice, navigation to workspace/tutorial/about.
- S02 `Tutorial`: bilingual optional four-step onboarding, back/next/skip/finish/restart, module-memory progress, focus on step changes, instructional examples. Does not modify course selections or invoke an API. No academic data persisted.
- S08 `Advisor`: bilingual help screen, real navigation links, disabled messaging until an approved gateway exists; feature-local proposed gateway interface, plain-text answer/clarification/review rendering, loading, malformed/error response, retry via preserved draft and Send, confirmed reset. Test-only gateway doubles are never used by production page. No direct backend request or eligibility computation.
- Each feature exports its named page and has CSS Modules and unit tests. Uses shared `Button`, `useAppState`, current route strings and existing CSS variables; no new dependencies, global CSS, router, Core, Agent, or Knowledge changes.

## Integration requests (supplements KHALED_UI_INTEGRATION.md, all still open)
| ID | Owner | Request |
|---|---|---|
| KUI-I01 | Ammar | Public shell for `/` and `/how-it-works`; keep shared locale and accessible navigation. |
| KUI-I02 | Ammar + Abdullah | Approve and implement browser-safe Advisor transport; no raw graph state, evidence, diagnostics, keys or fingerprints. Server controls thread isolation, cancellation/timeouts, and reset; RG08 evidence stays gated. |
| KUI-I03 | Ammar | Review shared components; feature-local native form/progress/confirmation used until shared equivalents approved. |
| KUI-I04 | Abdullah + Ammar | Connect actual tree/completed routes to shared selection; tutorial only explains these tasks. |
| KUI-I05 | Mohammad + Ammar | Ensure planner/results destinations work with real Core API and shared state. |

Ammar's router mapping (requested, not applied):
```tsx
import { Landing } from '../features/landing/Landing';
import { Tutorial } from '../features/tutorial/Tutorial';
import { Advisor } from '../features/advisor/Advisor';
// / -> <Landing />
// /how-it-works -> <Tutorial />
// /workspace/advisor -> <Advisor />
```
Default `<Advisor />` is deliberately unavailable. Proposed feature-local interface, NOT an approved API schema:
```ts
interface AdvisorGateway {
  send(message: string, signal: AbortSignal): Promise<unknown>;
  reset(): Promise<void>;
}
// accepted display payload: { kind: 'answer' | 'clarification' | 'review', text: string }
```
Ammar should supply a stable gateway instance (or remount Advisor on gateway/session changes), map verified safe server replies to this narrow type, and implement real reset, timeouts, authorization and isolation. The local client does not sanitize unsafe claims inside text; host is responsible for approving content. Clarification does not create a Core result. The proposed 2000-character question and 16000-character response limits need contract review. No fake network delay. A failed reset preserves history. Send failure preserves draft; before production, review idempotency/retry semantics. No direct Agent import or browser-side eligibility. The client ignores late send responses after unmount; host must handle cancellation and reset lifecycle. No live claims or evidence release approval.

## Validation
User-provided baseline on exact branch: Node v22.18.0, npm 10.9.3, npm ci 144 packages / zero reported vulnerabilities, typecheck/lint/build pass, 3 existing unit tests pass, existing Python requirements installed to resolve missing FastAPI, API exit 0 and 512 Python tests pass in 13.49s. These are PRE-change results.
Candidate local check: all six TSX files transpiled with globally available TypeScript (syntax only). Full TypeScript checking, lint, unit tests (10 new cases), build, live browser screenshots, zoom, screen reader and post-change Python regression NOT RUN here; dependency downloads/GitHub access unavailable in this container. Run on Khaled's machine and record exact outputs. No assertion of release readiness.

## Manual acceptance
- Verify both locales, focus, keyboard, 768/1024/1440 layouts, 320/375 feature reflow and 200% zoom; actual shared shell mobile scope is pending.
- Check every CTA and tutorial transition. Verify shared student selections unchanged.
- Verify disabled Advisor with no gateway and links to tree/planner/about. With approved gateway, test real follow-up, timeout, rejection, cancellation, reset and source gates. No synthetic success in production.
- Existing App tests intentionally expect placeholder routes; don't edit them on Khaled's branch. Ammar should update these during integration.

## Rollback
Remove only the nine new feature files and this handoff if not committed; preserve prior design documentation and all teammate files. If committed, coordinate revert with Ammar; no reset/force-push. No dependencies or migration to roll back.
