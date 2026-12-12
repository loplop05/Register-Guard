# Abdullah Curriculum Frontend Handoff

Status: follow-up fixes ready for Ammar review and route integration.

## Scope

This branch implements the three assigned curriculum screens:

| Screen | Named export | Canonical route |
| --- | --- | --- |
| S04 — Interactive Course Tree | `CourseTreePage` | `/workspace/tree` |
| S05 — Completed Courses | `CompletedCoursesPage` | `/workspace/completed` |
| S09 — Course Details | `CourseDetailsPage` | `/workspace/course/:courseId` |

All components use the real browser-safe catalog through `useAppState()`.
The catalog currently contains 61 courses and 37 prerequisite relationships.
No production mock courses or internal evidence are used.

## Architecture

- `course-tree/CourseTree.tsx` renders the React Flow graph, accessible list alternative, filters, focus mode, and desktop inspection panel.
- `course-tree/courseTreeModel.ts` owns catalog filtering, edge mapping, relationship lookup, shared course-name fallback, and Dagre layout.
- `completed/CompletedCourses.tsx` renders completed selections, searchable/sortable catalog rows, bulk add, remove, and undo.
- `course-details/CourseDetails.tsx` resolves the route ID from the shared catalog and renders facts, direct relationships, review state, and selection actions.
- All actions use the existing `AppState` methods. No feature creates a second selection store or calculates eligibility.

## Data and safety behavior

- Course IDs remain seven-character strings with leading zeros.
- English names are used when supplied; otherwise the reviewed Arabic name is shown.
- Missing credits are shown as unavailable.
- Incomplete prerequisite coverage is explicitly marked as needing review. An empty list is not treated as proof that no prerequisites exist.
- Completed, desired, and exemption states remain separate. The shared state prevents completed/desired overlap.
- S09 does not render stale eligibility results and does not call the Eligibility API.
- Direct deep links with an unknown ID show a safe not-found state.

## Design and accessibility

The screens follow the approved Hybrid Signature system: Forest Green, Paper, Ink, Inter, and IBM Plex Sans Arabic. Arabic uses RTL layout while IDs remain isolated LTR.

S04 uses a horizontal Dagre layout. On the real 61-course catalog, the final layout is approximately `1768 × 5008`; the previous version was approximately `2073 × 5964`. The horizontal layout was selected because the vertical alternative was approximately `9164 × 1473`, which is too wide for desktop exploration.

Implemented states include loading, error/retry, empty, review-needed, selected, completed, desired, exempted, keyboard list navigation, and reduced-motion CSS behavior. Mobile-specific UI is outside this desktop/tablet handoff.

This follow-up is desktop/tablet-only. Mobile implementation and mobile QA are outside Abdullah's assigned scope and are not part of this handoff.

The follow-up also makes prerequisite direction explicit with arrowheads, prevents Undo from overwriting a newer desired selection, waits for the filtered graph to render before Reset fits the viewport, and shares the incomplete-coverage wording across S04 and S09.

Representative screenshots:

- [S04 desktop English](visuals/previews/abdullah/s04-desktop-en.png)
- [S05 selected completed course](visuals/previews/abdullah/s05-completed-selected-en.png)
- [S09 Arabic course details](visuals/previews/abdullah/s09-course-details-ar.png)

## Cross-feature verification

The integration test exercises:

`S04 → mark completed → S05 → open details → S09`

The same selection remains visible in S05 and S09. S04 and S05 links pass a return hint to S09; a direct S09 URL safely falls back to `/workspace/tree` on close.

## Verification evidence

- Python pytest: `514 passed`
- Python compileall: PASS
- Frontend unit tests: `9 files, 40 tests passed`
- `npm run lint`: PASS
- `npm run typecheck`: PASS
- `npm run build`: PASS
- `npm audit`: `0 vulnerabilities`
- `git diff --check`: PASS

The real local API was checked directly: 61 courses, 37 prerequisite links, and browser-safe catalog fields. Visual review covered English and Arabic at 1024px, 1280px, and 1440px where the browser fallback completed; the S04 1280px capture timed out, while S04 1024/1440 and S05/S09 desktop captures completed. Chrome fallback screenshots were available, but its URL mode could not provide full DOM measurement or console capture; React tests and direct API checks cover the behavior that fallback could not measure.

## Required Ammar integration

Do not change the feature files when wiring the routes. In `frontend/src/app/App.tsx`, Ammar should:

```tsx
import { CourseTreePage } from '../features/course-tree/CourseTree';
import { CompletedCoursesPage } from '../features/completed/CompletedCourses';
import { CourseDetailsPage } from '../features/course-details/CourseDetails';
```

Then replace the three placeholders:

```tsx
<Route path="/workspace/tree" element={<CourseTreePage />} />
<Route path="/workspace/completed" element={<CompletedCoursesPage />} />
<Route path="/workspace/course/:courseId" element={<CourseDetailsPage />} />
```

The route metadata in `frontend/src/app/router/routes.ts` can then mark S04, S05, and S09 as non-placeholder. AppShell, shared state, contracts, API adapters, and global tokens do not need changes for this feature handoff.

## Limitations

- Official production routing is not wired on this branch by ownership agreement.
- S09 is a route-compatible details page; Ammar's final shell can choose whether to present it as a page or desktop drawer without changing the feature contract.
- Mobile implementation and mobile QA are outside this desktop/tablet handoff and remain another owner's scope.
- No official university policy or eligibility decision is inferred from catalog data.
