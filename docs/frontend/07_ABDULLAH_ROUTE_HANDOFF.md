# Abdullah S04/S05/S09 Route Handoff

**Status:** Ammar's integration proposal; Abdullah confirmation is still needed.
**Shared base:** `integration/Ammar` after AM-32 (PR #18).

## Existing shared routes

These paths already exist in `frontend/src/app/App.tsx` and
`frontend/src/app/router/routes.ts`. Keep them stable for the first integration:

| Screen | Route | Feature folder | Navigation |
| --- | --- | --- | --- |
| S04 Course Tree | `/workspace/tree` | `frontend/src/features/course-tree/` | Primary navigation |
| S05 Completed Courses | `/workspace/completed` | `frontend/src/features/completed/` | Primary navigation |
| S09 Course Details | `/workspace/course/:courseId` | `frontend/src/features/course-details/` | Deep link only; opened from a course row/node as a desktop detail surface |

The design handoff also mentions `/workspace/courses`. For integration, the
current router and README path `/workspace/completed` is the proposed canonical
S05 route. Confirm this with Abdullah before his PR depends on it. S09 stays
addressable directly but is not a permanent sidebar item.

## Page and state interface

- Export named React components, following the current feature convention:
  `CourseTreePage`, `CompletedCoursesPage`, and the S09 route/drawer component.
- S04 and S05 should take no required props and read shared data with
  `useAppState()` from `frontend/src/app/state/useAppState.ts`.
- Use `catalog`, `catalogLoading`, `catalogError`, and `reloadCatalog` for
  catalog states; do not ship production mock course data.
- S04/S05 actions use `selection`, `addCompletedCourse`,
  `removeCompletedCourse`, `setCompletedCourses`, and `toggleDesired`.
  Keep IDs as seven-character strings, including leading zeroes.
- S09 reads the course ID from the existing route and resolves the record from
  the shared catalog. It may offer completed/desired actions through the same
  shared actions. A desktop detail surface may use local presentation state,
  but must not create a second course-selection store.
- Course graph edges come only from each catalog record's
  `prerequisite_ids`. Preserve a keyboard-accessible list alternative. Mobile
  graph layout and navigation are deferred to the final UI stage.
- These screens do not calculate eligibility. Core checks remain in the
  shared API path used by the planner/results flow.

## Advisor course-context handoff

AM-55 adds the Ammar-owned receiver in `frontend/src/app/App.tsx`. When a
student explicitly opens the Advisor for one course from S04, navigate to
`/workspace/advisor` with this React Router state:

```tsx
state={{ course_context: { course_id: course.course_id } }}
```

The route accepts only one exact seven-digit string. The Gateway sends it as
`course_context` on each message; the API still checks Catalog membership and
returns a clarification for an unknown course. Do not infer context from the
student's whole desired-course list or send eligibility data through this
route. Adding the S04 action remains Abdullah-owned and needs his confirmation.

The route mounts the live Gateway only when readiness reports both
`status: "configured"` and `content_release: "approved"`. The current API says
`review_pending`, so student messaging remains disabled. Do not change that
release status until source, academic, and citation display approvals are
complete.

## PR and router hookup

1. Abdullah syncs from refreshed `origin/integration/Ammar` and changes only
   his three feature folders, plus their focused tests and visual artifacts.
2. His PR targets `integration/Ammar` and records the exact checks and
   screenshots required by `docs/frontend/05_TEAM_CHECKLIST.md`.
3. Ammar reviews the current PR head, interfaces, styles, route overlap,
   accessibility, and test output. After approval/integration, Ammar imports
   the named page components into `frontend/src/app/App.tsx` and replaces the
   three placeholders at the existing paths.
4. Confirm whether S09 is a route-rendered drawer/page or an in-page drawer
   with a deep-link route before wiring its close/back behavior.

No Abdullah UI branch or S04/S05/S09 PR was present in the refreshed local
remote refs / open PR search on 2026-12-12. Therefore no feature component has
been imported yet, and this proposal is not a completed teammate agreement.
