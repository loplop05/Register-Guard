# Top navigation redesign plan

**Task:** AM-49, shared navigation and responsive shell. **Base:** `origin/integration/Ammar` at `88a5f6c` (refreshed 2026-12-12). **Branch:** `feat/ammar-top-navigation`.

**Review:** [Draft PR #22](https://github.com/loplop05/Register-Guard/pull/22) targets `integration/Ammar`; no merge has occurred.

## Baseline and design decision

The running frontend has a 248px workspace sidebar (220px below 1120px), a separate 72px topbar, and a 1024px document minimum. The public routes use a separate horizontal header. `AppStateProvider` wraps the router. Planner S06 and Results S07 are still honest placeholders; the other eight screens are mounted. The live local API returned health `ok` and 61 project-reviewed courses. Before-edit checks passed: frontend lint, typecheck, 42 unit tests and build; Python 519 tests and compileall. Baseline captures are under `frontend/artifacts/screenshots/navigation/before/`.

Use the pack's white, compact, sticky header with the existing forest palette and local Inter/IBM Plex Sans Arabic fonts. The identifying move is one continuous brand-to-destination row that frees workspace width; Planning and More group routes without hiding the current location. The [Linear](https://www.navbar.gallery/navbar/linear), [Stripe](https://www.navbar.gallery/navbar/stripe), and [Vercel](https://www.navbar.gallery/navbar/vercel) galleries are visual references only. `WIREFRAMES.html` is not production code. This plan follows `DESIGN_SPEC.md`, with breakpoints tuned to actual English and Arabic labels.

## File-level implementation

1. `frontend/src/components/layout/AppShell.tsx`: replace the workspace aside/topbar with one shared header. Keep the public header and its existing Home, How it works, Start planning, and About links. Use route metadata for destination URLs. Direct links: Overview, Course tree, Results, AI Advisor. Planning: Completed courses and Semester planner. More: Home, How it works, About & limitations, plus Results and Advisor at compact widths. S09 stays contextual only. Use exact path matching, standard `NavLink`/`Link`, and a single EN/AR label map. Add `aria-expanded`, `aria-controls`, Escape, outside-click, route-change and locale-change close behavior, with focus returning to the trigger on Escape. Compact mobile disclosure shows every destination.
2. `frontend/src/components/layout/AppShell.module.css`: implement 64px desktop / 60px narrow sticky header, logical alignment, 44px targets, selected/focus/hover/open states, menu animation and reduced-motion handling. Remove permanent rail dimensions. Give wide workspace routes more usable width while keeping reading pages bounded. Keep the skip link and main landmark.
3. `frontend/src/styles/global.css`: remove the 1024px document minimum. `frontend/src/features/overview/Overview.tsx` and CSS: wrap the existing Ammar-owned heading/action and course metadata on small screens and translate the exact current API advisory notice for Arabic without changing its meaning. Keep wide feature content inside its own scroller where possible.
4. `frontend/src/app/router/ScreenPlaceholder.tsx` and its CSS: keep S06/S07 honest while replacing student-facing developer IDs/owner labels with localized copy and useful links. `frontend/src/app/App.test.tsx` and focused navigation tests: update the old no-mobile-menu assertion and verify exact active state, all destinations, contextual details, disclosures, keyboard/focus, locale/RTL, history/deep links, and shared course state across navigation. No backend, data, contracts, provider, or teammate feature files change.
5. `frontend/scripts/` and `frontend/artifacts/screenshots/navigation/`: use the real Vite frontend and local FastAPI catalog for reproducible before/after captures and measurements. Keep only useful evidence, including EN/AR desktop, tablet and mobile closed/open states.
6. `AMMAR_CODEX_ROADMAP.md`: mark this task accurately and append a dated result after verification. Update this document with the actual matrix and deviations.

## Route and state contract

| Destination | URL | Placement | Active behavior |
| --- | --- | --- | --- |
| Home / الرئيسية | `/` | More and public | Exact |
| How it works / طريقة الاستخدام | `/how-it-works` | More and public | Exact |
| Overview / نظرة عامة | `/workspace` | Brand and direct | Exact |
| Course tree / شجرة المقررات | `/workspace/tree` | Direct | Exact |
| Completed courses / المقررات المكتملة | `/workspace/completed` | Planning | Exact child; Planning selected |
| Semester planner / مخطط الفصل | `/workspace/planner` | Planning | Exact child; Planning selected |
| Results / النتائج | `/workspace/results` | Direct, compact More | Exact child; compact More selected |
| AI Advisor / المساعد الذكي | `/workspace/advisor` | Direct, compact More | Exact child; compact More selected |
| Course details / تفاصيل المقرر | `/workspace/course/:courseId` | Context only | No permanent active link |
| About & limitations / حول الأداة وحدودها | `/about` | More and public | Exact child; More selected |

The locale control uses the existing provider; it changes document `lang`/`dir` without a route or page reload. Provider mounting, catalog, selection, academic context, audit result/freshness, and Advisor lifecycle must stay as implemented. Course IDs remain seven-character strings. This work does not change the Core's four statuses or evidence limits.

## Responsive and interaction strategy

- Wide: brand, full primary navigation, locale and More.
- Compact: brand, Overview/Course tree/Planning, locale and More containing Results, Advisor and public destinations.
- Narrow: brand, locale and Menu; the non-modal panel below the header lists all destinations and planning/public groups. The panel closes on navigation, locale change, Escape and outside click. Menus are removed from tab order while closed. Breakpoints will be measured in both languages.
- Header stays in document flow and sticks at block start. A scrollable mobile menu and bounded wide content avoid document-wide horizontal scrolling. Focus must remain visible, and sticky positioning must not cover focused targets. CSS motion is restrained and disabled by `prefers-reduced-motion`.

## Verification matrix and limits

- Frontend: lint, typecheck, focused navigation/unit tests, full `test:unit`, build. Root: `python -m pytest -q`, compileall, diff check.
- Browser with real API: EN/AR at 360, 390, 768, 1024, 1280, 1440 and 1920px; 200% zoom/reflow; reduced motion; open/closed menus; sticky scroll; Course tree, Completed, Planner, Results, Advisor and deep-linked Course details. Measure shell/main widths and document overflow before/after. Capture relevant screenshots.
- Keyboard: Tab order, Enter/Space disclosure, Escape focus return, outside click, route change, back/forward and deep links; verify exact `aria-current` and mobile reachability.
- API: live health/catalog and synthetic eligibility request through the existing FastAPI endpoint. The Planner-to-Results journey cannot be claimed complete while S06/S07 are placeholders; record this as an existing product blocker rather than fabricate functionality.
- Risks: compact Arabic labels can exceed the header; feature-specific graph/table layouts may retain narrow-screen limits; PR #21 targets `main` and does not provide S06/S07. Adjust only shared shell/layout code and document any remaining feature limitation.

## Implemented result and measured evidence

The production shell now uses one sticky white header. The current page is marked only on its exact link. Planning/More and the mobile panel keep all non-contextual destinations reachable; the public header retains Home, How it works, Start planning, and About. The existing provider and route structure remain mounted. The main landmark, skip link, reviewed-catalog context, local fonts, and same-origin API usage remain in place. S06/S07 still say they are being prepared in both languages, with links to working catalog screens. No academic result is invented.

Headless Edge measured the previous built app and the changed live Vite app. Widths below are CSS pixels at a 1440px browser viewport; the vertical scrollbar leaves a 1425px client width on the long Overview and Course tree pages.

| Page | Before main / inner | After main / inner | Inner gain |
| --- | ---: | ---: | ---: |
| Overview | 1177 / 1081 | 1320 / 1224 | +143 |
| Course tree | 1177 / 1081 (same old shell geometry) | 1425 / 1329 | +248 |

The earlier 1024px document minimum caused 679px of document overflow at a 360px viewport, 649px at 390px, and 271px at 768px. The final browser run measured zero document overflow in 82 cases. It covered Overview in EN/AR at 360, 390, 720, 768, 1024, 1280, 1440, and 1920px, and Home, tutorial, About, tree, completed, planner, results, Advisor, and contextual course details in EN/AR at 390, 768, and 1440px. The 720px case is a **reflow proxy** for a 1440px window at 200% zoom; native browser zoom remains unverified because the Windows browser access host blocked Computer Use. No claim of native zoom acceptance is made.

Browser interactions passed: open menus in both languages, sticky header top = 0 after scroll, reduced-motion transition effectively zero, Escape closing with focus return, Enter opening Planning and Tab reaching its first child, public menu visible at 768px, and a synthetic completed course `0101101` retained across route navigation, locale change, and back/forward. The local API returned health `ok`, 61 catalog courses, and Core `needs_review` for synthetic request `0420101`; a live Advisor question returned safe kind `review`, and reset returned HTTP 204.

Final gates: frontend lint PASS; typecheck PASS; unit tests **49/49 PASS**; production build PASS with a pre-existing non-blocking large-chunk warning (684.29 kB); Python tests **519/519 PASS**; compileall PASS. The browser measurements and captures are in `frontend/artifacts/screenshots/navigation/`. Representative before/after images are `before/overview-desktop-en.png` and `after/overview-1440-en.png`; Arabic, compact, mobile, open-menu and feature captures are adjacent. All browser screenshots used the real local catalog through FastAPI and Vite; the baseline geometry measurements also used the pre-change build.

## Deviations and remaining gates

- The compact public header uses its own Menu at 900px and below so its four links remain reachable. Workspace mobile mode begins below 768px. Both use the same brand, palette, locale control, and disclosure styling.
- The existing Overview layout needed a small-screen wrap fix; the current API advisory notice received an exact-match Arabic translation. Any future changed API notice falls back to the original server text.
- S06/S07 are still Mohammad-owned placeholders. The complete planner-to-results journey therefore cannot pass; this navigation PR does not implement those screens or claim product release readiness.
- Native 200% zoom, screen-reader interpretation, and independent visual review remain open. The headless browser run verified reflow, DOM semantics, focus behavior, and reduced motion, but is not a screen-reader certification.
