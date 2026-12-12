# FE-AM-02 design handoff — completed package

**Owner:** Ammar
**Date:** 2026-12-11
**Status:** FE-AM-02 design handoff completed on 2026-12-12 at Ammar's request. The rendered S03/S10 and shared-component proposals were reviewed; decisions and remaining integration gates are recorded in section 11. The local HTML/CSS prototype is the review artifact; an editable Figma file is not required because the connected seat is view-only. This closes the design specification package, not integrated accessibility acceptance.
**Scope:** Shared visual system and shell; detailed low-fidelity and high-fidelity S03 and S10 proposals. Other owners retain their screen designs.

## 1. Product direction and boundaries

RegisterGuard helps a student explore a limited AI-specialization pilot catalog and prepare a course eligibility request. Its visual signature is the inspectable course tree. The interface should read like an academic planning desk: warm paper, precise rules, clear course names and IDs, and restrained forest green. It should not resemble a metrics dashboard. One page has one obvious next action.

The prototype uses synthetic content labeled **DEMO**. A selection means “the student selected this course”; it never means eligible. Only the deterministic Core can set `eligible`, `ineligible`, `already_completed`, or `needs_review`. Unknown or incomplete information is shown as `needs_review`, never inferred as green. Neither the pilot catalog nor screenshots are official policy. No seat, timetable, registration, or student-record claim appears.

Design principles: prioritize task clarity, hierarchy, restraint, consistency, and cultural context from [58 rules for beautiful UI design](https://uxdesign.cc/58-rules-for-stunning-and-effective-user-interface-design-ea4b93f931f6). Use the [Apple Design Skill](https://github.com/dickwu/apple-design-skill) as a review lens for legibility, platform conventions, and accessibility, without copying its visual language. The installed `frontend-design` skill informs content discipline: every label must identify a real action or clearly marked example.

## 2. Foundation tokens

Token names below are design names; FE-AM-03 may map them to CSS custom properties. Values are a light-theme proposal. A dark theme is outside this pilot and should not be implied by an untested palette.

| Role | Token | Value | Rule |
| --- | --- | --- | --- |
| Brand text / shell | `brand-900` | `#123A2A` | Header, sidebar text, important heading accent. |
| Primary action | `brand-700` | `#166534` | Primary button; white label has 7.13:1 contrast. |
| Active accent | `brand-600` | `#20804C` | Small accent on a light surface; not the only status signal. |
| Success tint | `brand-100` | `#DDF2E4` | `eligible` background only when a Core/mock check says so. |
| App canvas | `canvas` | `#F8FAF7` | Paper-like page background. |
| Surface | `surface` | `#FFFFFF` | Main work area and dialog surface. |
| Primary ink | `ink` | `#16231D` | Body copy; 16.25:1 on white. |
| Secondary ink | `muted` | `#61736A` | Secondary copy; 5.04:1 on white. Do not lower opacity. |
| Hairline | `line` | `#DEE7E0` | Dividers only; 1.26:1, so it cannot be the sole control boundary. |
| Control border | `control-border` | `#61736A` | Input and quiet-button boundary on white; 5.04:1. |
| Review ink/tint | `review-ink` / `review-bg` | `#865A00` / `#FFF4D6` | `needs_review`; ink/tint 5.51:1. |
| Blocked ink/tint | `blocked-ink` / `blocked-bg` | `#B42318` / `#FDE8E6` | `ineligible`; ink/tint 5.59:1. |
| Completed ink/tint | `completed-ink` / `completed-bg` | `#47718A` / `#EAF3F8` | `already_completed`; ink/tint 4.67:1. |
| Focus | `focus-ring` | `#123A2A` | 2 px solid outline plus 2 px surface gap on light surfaces, never clipped. Use a white ring on dark surfaces. |

The listed contrast ratios are mathematical checks for these exact pairs, not a visual accessibility audit. In FE-AM-03, check rendered text, disabled states, borders, hover states, and forced colors against [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Normal text target is at least 4.5:1 and large text at least 3:1. Give focus a visible 2 px ring. Prefer 44 × 44 px touch targets; 24 × 24 px is the WCAG 2.2 minimum subject to its spacing exceptions. Never rely on tint or icon alone for status.

### Type, space, and shape

| System | Specification |
| --- | --- |
| Latin | Inter, weights 400/500/600/700. |
| Arabic | IBM Plex Sans Arabic, weights 400/500/600/700; Noto Sans Arabic fallback. Confirm font licensing and delivery in FE-AM-03. |
| Course ID | System monospace, tabular numerals, `dir="ltr"` and bidirectional isolation; always seven ASCII digits, including leading zeros. |
| Type scale | Display 36/44, page title 30/38, section title 24/32, subsection 20/28, body 16/24, small 14/21, caption 12/18 only for secondary metadata. Arabic body line height 1.65; allow headings to wrap. |
| Space scale | 4, 8, 12, 16, 24, 32, 48, 64 px. Page gutter 24 desktop, 20 tablet, 16 mobile. Section gap 32 desktop, 24 mobile. |
| Controls | 44 px minimum touch height; 48 px primary button; input height 48 px; icon-only target 44 × 44 px. |
| Radius | 6 px tags, 8 px controls, 12 px content surfaces, 16 px dialogs/drawers. Avoid pill shapes for every control. |
| Elevation | Prefer 1 px border and surface contrast. One subtle dialog shadow only; no card shadow system. |
| Content measure | 1200 px shell content max; reading column 720 px; About long copy 65–75 characters per line. |
| Icons | One consistent 20 px stroke set with 2 px strokes and round joins; icons support visible text labels. Use a small hand-authored SVG set if possible; choose a library only if FE-AM-03 proves a need. |

### Breakpoints and motion

| Width | Shell behavior |
| --- | --- |
| 320–767 px | One column, 16 px gutters, compact topbar, four-item bottom navigation plus a labelled More drawer. No horizontally panned tree canvas as the only path. |
| 768–1199 px | Collapsible 72 px navigation rail, 20 px gutters; two columns only when content remains readable. |
| 1200 px and up | 240 px sidebar; content max 1200 px; optional 300 px contextual panel only when the main column still has room. |

Breakpoints are layout thresholds, not device labels. Inspect at 320, 375, 768, 1024, and 1440 CSS px and at 200% zoom. At 200% zoom, the shell must reflow and the fixed bottom navigation must not cover content. Tree data needs a focused list or dependency drill-down at narrow widths and at zoom.

Hover/focus color change: 120–180 ms. Drawer/dialog reveal: 180–240 ms, opacity and at most 8 px transform. No automatic graph rearrangement while reading. Under `prefers-reduced-motion: reduce`, remove nonessential transitions and movement. Loading indicators must reflect actual loading; never delay a response to show animation.

## 3. Shared components and state contract

All shared components belong to Ammar in FE-AM-03. Feature-specific tree, planner, results, tutorial, and advisor components remain with their owners. Each component receives data and callbacks; it does not decide eligibility.

| Component | Variants and key behavior |
| --- | --- |
| `AppShell`, `SidebarNav`, `Topbar`, `MobileNav` | Public/workspace layouts; active route uses text plus indicator and `aria-current="page"`; full labels in desktop/rail tooltip/mobile More. Skip link targets main. |
| `PageHeader` | Title, one-sentence context, optional breadcrumb, primary action. Title is one `h1`. |
| `Button`, `IconButton`, `TextLink` | Primary, secondary, quiet, danger; default/hover/focus/pressed/disabled/loading. Loading retains label and width. Dangerous actions require specific wording. |
| `StatusBadge` | Exactly four Core statuses with visible label and symbol: Eligible for review, Not eligible under available rules, Already completed, Needs review. Never use a generic green “Approved”. |
| `CourseID`, `CourseRow` | ID is isolated LTR; row shows name, ID, category, and selection state. Status appears only when supplied in a check. |
| `DemoBanner`, `AdvisoryNotice` | Persistent DEMO marker in mock mode; advisory note near results and in About. Never hide critical caveats in a tooltip. |
| `Field`, `SearchField`, `Select`, `Checkbox` | Label, help text, error text and announced error; 44 px target. Required vs unknown academic facts stay distinct. |
| `Tabs`, `Breadcrumb`, `StepIndicator` | Tabs only for peer views; preserve keyboard behavior and visible selected state. Steps describe a process, not a fabricated progress percentage. |
| `Dialog`, `Drawer` | Labelled heading, visible close action, Escape close where safe, focus enters and returns to trigger, background inert. Mobile details use a full-height sheet/page when needed. |
| `LoadingState`, `EmptyState`, `ErrorState`, `Toast` | Skeleton follows final content shape; empty state gives the next action; error says what failed and offers Retry only when meaningful; toasts do not contain the sole record of an action. |

Shared status mapping is a display mapping only. The browser-safe mock DTO from `00_MASTER_PLAN.md` is the input: `CourseCheck.course_id` (seven-character string), exact `status`, safe `reason`, `missing_prerequisites`, optional safe `unmet_conditions`; `BrowserAuditResult` also carries `data_mode`. No view reads raw Agent state, retrieval evidence, internal diagnostics or fingerprints. In-memory selection counts may be derived from synthetic user selections, but never labelled “progress toward eligibility.”

## 4. Shell, routes, and interactions

Route names below are a proposal for Ammar's router in FE-AM-03. Owners export their page entry; they do not edit the shared router. S09 is a details surface from tree/search/results, not a permanent primary navigation item.

| Navigation label | Proposed path | Screen / owner |
| --- | --- | --- |
| Home | `/` | S01 / Khaled |
| How it works | `/how-it-works` | S02 / Khaled |
| Overview | `/workspace` | S03 / Ammar |
| Course Tree | `/workspace/tree` | S04 / Abdullah |
| My Courses | `/workspace/courses` | S05 completed / Abdullah; S06 desired / Mohammad through explicit tabs or subroutes agreed before FE-AM-03. |
| Eligibility | `/workspace/eligibility` | S07 / Mohammad; no result before a check exists. |
| Ask RegisterGuard | `/workspace/help` | S08 / Khaled; explanation only. |
| About & Limitations | `/about` | S10 / Ammar, linked from public footer and workspace navigation. |

Desktop shell: sidebar on the start edge, product name and DEMO label at top, workspace links in a single group, About near the foot. Topbar has page context, language switch (English / العربية), and optional help link. No fake account avatar or notification bell. Main content begins with breadcrumb when needed, page header, then one primary region. On 768–1199 px the sidebar becomes a labelled expandable rail. On mobile the topbar has product name, DEMO, language switch, and More; bottom navigation holds Overview, Tree, My Courses, Eligibility. Ask and About live in the More drawer. The selected route stays visible by text and shape, not color alone.

Language switching keeps the same route and in-memory selection, changes copy and document `lang`/`dir`, and moves start/end alignment. It must not turn selected courses or statuses into new data. If a name is unavailable in the chosen language, show its reviewed available name without machine-invented translation and label the language fallback. For Arabic, sidebar appears on the right and the interface reads right-to-left. Course IDs, numbers and code-like tokens remain isolated left-to-right. In the tree, visual flow mirrors while prerequisite semantics and keyboard reading order remain prerequisite → dependent.

Dialogs are reserved for consequential actions such as clearing selections. Quick course details use a drawer on desktop and full-screen sheet/page on mobile. A loading surface reserves the page header and list/tree geometry. Empty state is specific to the task; error state identifies unavailable data and offers a safe retry. A failed or missing result never yields an eligibility badge.

### Shell wireframes (layout, not finished visuals)

```text
DESKTOP ≥1200                                      TABLET 768–1199
┌──────────240──────────┬──────────────────────┐   ┌─72─┬─────────────────────┐
│ RegisterGuard  DEMO    │ Topbar  English/العربية│   │nav │ Topbar    language   │
│ Overview              ├──────────────────────┤   ├────┼─────────────────────┤
│ Course Tree           │ Breadcrumb / Page H1 │   │    │ Page H1 + action    │
│ My Courses            │ Main task region      │   │    │ Main task region    │
│ Eligibility           │ Optional context pane │   │    │ Context stacks      │
│ Ask RegisterGuard     │                      │   │    │                     │
│ About & Limitations   │ Advisory / footer     │   │    │ Advisory / footer   │
└───────────────────────┴──────────────────────┘   └────┴─────────────────────┘

MOBILE 320–767
┌───────────────────────────────────┐
│ RegisterGuard  DEMO   العربية More│
├───────────────────────────────────┤
│ Page H1                           │
│ One-sentence context              │
│ Primary action                    │
│ Main task, one column             │
│ Advisory / footer                 │
├───────────────────────────────────┤
│ Overview  Tree  My Courses  Check │
└───────────────────────────────────┘
```

## 5. S03 — Planning Workspace / Overview

**User objective:** Resume a synthetic planning session, inspect selected courses, and choose the next useful action. The overview is a task hub, not a transcript, grade report, or eligibility dashboard.

**Hierarchy:** (1) DEMO and advisory boundary; (2) page title and a single recommended next action; (3) current selections grouped as Completed and Desired; (4) a small course-path preview leading to the full tree; (5) last check summary only if a browser-safe result exists. No percentage completion, GPA, academic standing, or invented “recommended credits.”

**Desktop, 1440 px:**

```text
┌─ Sidebar ────────────┬─ Topbar / language ─────────────────────────────┐
│ Overview [active]    │ Workspace / Overview                            │
│ Course Tree          │ Planning workspace                [Open tree]    │
│ My Courses           │ DEMO · Synthetic selections · Advisory only     │
│ Eligibility          ├────────────────────────────┬───────────────────┤
│ Ask                  │ Next step                   │ Your selections   │
│ About                │ Review course paths        │ Completed [list]  │
│                      │ [Open course tree]          │ Desired [list]    │
│                      ├────────────────────────────┴───────────────────┤
│                      │ Course path preview: 3 labelled DEMO nodes      │
│                      │ A ─ prerequisite → B ─ prerequisite → C         │
│                      │ [Explore full tree] [View as list]              │
│                      ├────────────────────────────────────────────────┤
│                      │ Last check (only if one exists) [View results]   │
│                      │ Advisory: no seats or official registration     │
└──────────────────────┴────────────────────────────────────────────────┘
```

**Tablet, 768/1024 px:** rail, full-width header, next-step and selections in two columns only at 1024 when both fit; path preview below. At 768, all regions stack. The contextual pane disappears.

```text
┌─ Rail ─┬─ Topbar / language ─────────────────────────┐
│       │ Planning workspace         [Open tree]       │
│       │ DEMO · Advisory only                         │
│       │ Next step / selections (side by side at 1024)│
│       │ Course path preview + list alternative       │
│       │ Last check only if present; advisory notice  │
└───────┴──────────────────────────────────────────────┘
```

**Mobile, 320/375 px:**

```text
┌──────────────────────────────┐
│ RegisterGuard DEMO  Lang More│
│ Planning workspace           │
│ Advisory only                │
│ [Open course tree]           │
│ Next step: explore paths     │
├──────────────────────────────┤
│ Your selections              │
│ Completed [course rows]      │
│ Desired [course rows]        │
│ [Edit my courses]            │
├──────────────────────────────┤
│ Path preview: dependency list│
│ [Explore full tree]          │
├──────────────────────────────┤
│ Last check, if present       │
│ [View results]               │
├──────────────────────────────┤
│ Overview Tree Courses Check  │
└──────────────────────────────┘
```

**Actions and flow:** Primary `Open course tree` → S04. Secondary `Edit my courses` → S05/S06, `View results` → S07 when a check exists, `How it works` → S02. If there are desired selections but no check, the recommended next action becomes `Check eligibility`; this is navigation, not a calculation. If a check is stale after selections change, label it `Previous check — selections changed` and offer `Check again`; do not display its statuses as current.

**Interaction behavior:** Course rows open details through Abdullah's S09 surface. Preview edges are synthetic and explicitly DEMO; they link to corresponding full-tree nodes only when present. No drag or graph pan is required for preview use. Empty state says `No courses selected yet` with `Explore course tree`. Loading reserves list/preview shapes; unavailable catalog says `Course paths are unavailable` with Retry, while existing in-memory selections remain visible. If the mock result is malformed or unavailable, omit the summary and show an error link, never a default eligible state.

**Arabic RTL:** Main column begins at the right, sidebar/rail on the right, path preview mirrors direction. The three-step dependency remains spoken in prerequisite-first order. Seven-digit IDs use LTR isolation in every row. Use Arabic labels that fit at 320 px without truncating the only action.

**Mock data:** `data_mode: DEMO`; a synthetic catalog subset with safe names, seven-digit string IDs and known synthetic prerequisite edges; in-memory `completed_ids` and `desired_ids`; optional last `BrowserAuditResult` plus a local selection revision to identify stale results. Render counts only as `N selected` from in-memory arrays, never as degree progress. No real student name, GPA, credits, or inferred Core outcome.

**Accessibility:** Main landmark and one `h1`; skip link; logical heading sequence; labelled tree-preview list alternative; each course row keyboard-operable; async result summary announced politely; stale result announced as stale; focus remains on the trigger after drawer close. At 320 px and 200% zoom, actions wrap without clipping or horizontal page scroll.

## 6. S10 — About & Limitations

**User objective:** Understand what RegisterGuard can and cannot tell them before relying on a result, then return to planning.

**Hierarchy:** (1) plain definition and advisory status; (2) `What this pilot covers`; (3) `What a result means` with all four labels; (4) `What is not checked`; (5) `How decisions are made`; (6) `Return to workspace`. Avoid legalistic accordions that hide the limits.

**Desktop, 1440 px:**

```text
┌─ Sidebar ────────────┬─ Topbar / language ─────────────────────────────┐
│ About [active]       │ About & Limitations                             │
│                      │ A planning aid for a limited pilot catalog      │
│                      │ [Advisory notice: not official registration]    │
│                      ├─ Reading column ≤720 ────┬─ On this page ──────┤
│                      │ What this pilot covers   │ Coverage            │
│                      │ What results mean        │ Results             │
│                      │ 4 text-labelled states   │ Limits              │
│                      │ What is not checked      │ Method              │
│                      │ How decisions are made   │                    │
│                      │ [Return to workspace]    │                    │
└──────────────────────┴──────────────────────────┴────────────────────┘
```

**Tablet, 768/1024 px:** rail, one reading column; `On this page` moves above the content as short anchor links.

```text
┌─ Rail ─┬─ Topbar / language ─────────────────────────┐
│       │ About & Limitations                          │
│       │ Advisory notice                              │
│       │ On this page: anchor links                   │
│       │ Reading column ≤720: coverage → results →   │
│       │ limits → method → Return to workspace       │
└───────┴──────────────────────────────────────────────┘
```

**Mobile, 320/375 px:**

```text
┌──────────────────────────────┐
│ RegisterGuard DEMO  Lang More│
│ About & Limitations          │
│ Advisory only               │
│ [On this page: anchor links] │
│ What this pilot covers       │
│ What results mean           │
│ Four text-labelled statuses  │
│ What is not checked          │
│ How decisions are made       │
│ [Return to workspace]        │
│ Overview Tree Courses Check  │
└──────────────────────────────┘
```

**Copy requirements:** State that the catalog is a limited reviewed pilot and is not verified university policy. `Eligible` means only “eligible for review under available rules,” never registration approval. `Ineligible` points to displayed missing prerequisites or unmet conditions. `Already completed` reflects the supplied record. `Needs review` covers incomplete, unknown, or ambiguous rules/data. Explain that the deterministic Core supplies statuses; Agent/RAG may coordinate or explain but cannot change them. State that seat availability, timetable fit, official enrollment, and real student records are outside the product. Do not imply that a blank prerequisite cell proves none exist. Source coverage may be shown only as approved public wording; no raw retrieval evidence or source refs.

**Actions and flow:** Primary `Return to workspace` → S03. Secondary `Explore course tree` → S04 and anchor links within S10. Language switch retains current section where possible. About is reachable from public and workspace layouts without logging in. Browser Back returns to the previous screen.

**Interaction behavior:** Mostly static. Anchor navigation moves focus to the target heading and respects fixed topbar offset. Long copy is readable without accordions. Loading state only applies if content is genuinely loaded asynchronously; planned FE-AM-03 static copy needs none. If later approved coverage data fails, keep the static limitations and show a specific error for the dynamic coverage fragment, not an empty About page.

**Arabic RTL:** Entire reading column aligns right with natural Arabic punctuation and line height. Status names use reviewed Arabic translations with English contract names only in an optional technical note. Course IDs shown in examples remain isolated LTR. Avoid left/right directional metaphors; use “previous” and “next.”

**Mock data:** Static reviewed copy, `data_mode: DEMO` when viewed inside mock app, and four labels mapped to exact status keys. No student data or generated policy examples are needed. If a course example is used during review, mark it explicitly synthetic and use a seven-digit ID.

**Accessibility:** Landmarks, one `h1`, heading links with visible focus, meaningful link text, readable 16 px body, status labels written as text, no hidden limitations, and 320 px/200% zoom reflow. The notice is visible in the normal reading order and cannot be dismissed.

## 7. Figma-ready file plan

The Figma connector reports a **View** seat for the connected team; [Figma's seat permissions](https://help.figma.com/hc/en-us/articles/360039960434-Compare-and-manage-seats-in-Figma) do not permit editing Design files with that seat. No RegisterGuard design file was provided. An editable Figma handoff is therefore blocked. The local HTML/CSS design study in section 10 is an actual rendered visual prototype, separate from production frontend code; it is not a Figma file.

When an editable workspace is approved, create one file named `RegisterGuard · FE-AM-02 Design Foundation` with these pages:

1. `00 Read me`: scope, owners, DEMO/safety rules, review checklist, link to this document.
2. `01 Foundations`: color variables, typography styles, spacing/radius table, breakpoint and motion notes, English and Arabic examples.
3. `02 Components`: auto-layout components and variants listed in section 3; document anatomy, keyboard order, focus, disabled/loading/error, and RTL.
4. `03 Shell`: desktop 1440, tablet 1024/768, mobile 375/320, each in English LTR and Arabic RTL; navigation and overlay states.
5. `04 S03 Overview`: six low-fidelity frames (desktop/tablet/mobile × LTR/RTL), plus empty/loading/error/stale-result variants.
6. `05 S10 About`: six low-fidelity frames, plus long Arabic copy and 200% zoom/reflow notes.
7. `06 Tree interaction contract`: Abdullah-owned full tree prototype placeholder, keyboard list path, mobile drill-down, and data safety annotations. Abdullah owns actual S04/S09 design decisions.
8. `07 Review and handoff`: decisions, unresolved questions, owner sign-off, and FE-AM-03 implementation mapping.

Use reusable components and variable modes for LTR/RTL examples, with meaningful frame names and annotations. Prototype only navigation, language switching, drawer/dialog focus flow, and S03 → tree/results → S03 paths after screen owners agree. Do not draw unverified prerequisite edges as real data. Figma drawings alone cannot verify keyboard behavior or zoom; FE-AM-03/07 browser checks remain required.

## 8. Review against FE-AM-02 criteria

| Criterion | S03 review | S10 review | Follow-up evidence |
| --- | --- | --- | --- |
| Visual hierarchy | Course path dominates the overview; next action remains prominent. | Advisory statement precedes coverage and limitations. | Rendered 320–1440 frames are available; team review remains. |
| Consistency | Uses shared shell, course rows and action variants. | Uses shared shell, notice and status labels. | Rendered component sheet is available; team review remains. |
| Usability | Resume or explore without needing a previous check. | Limits are visible in reading order and return action is clear. | Usability walk-through with owners. |
| Accessibility | Preview has list alternative; course rows and stale notice are keyboard/readable. | Anchors, headings and notices remain available to keyboard and screen reader. | Browser keyboard, screen reader and zoom checks. |
| Responsive quality | Selection regions stack and preview becomes dependency list. | Reading column and anchors stack without narrow side rail. | 320/375/768/1024/1440 and 720 px reflow proxy exported without horizontal overflow; actual 200% zoom remains to test. |
| Product identity | Compact course-path preview points to the full tree. | Academic scope and methodology build trust through plain language. | Visual review. |
| Anti-slop | No fake progress, empty dashboard cards, stock AI art or heavy shadows. | No marketing metrics, hidden caveats or ornamental motion. | Inspect actual mock copy and screens. |
| Backend safety | Stale/unavailable check cannot appear current or eligible. | Explains Core authority and pilot limits without exposing internal evidence. | DTO tests in FE-AM-03 and adapter review in FE-AM-08. |

The rendered proposals pass a visual self-review: the path-first S03 composition keeps the course tree prominent, the paper/ink contrast and restrained rules support reading, and RTL layout mirrors navigation while course IDs remain LTR. Calculated contrast for key text pairs is 15.48:1 (ink/paper), 7.13:1 (white/action), 4.80:1 (muted/paper), and at least 4.67:1 across the three status tint pairs; these checks do not cover every rendered state. The split-layout alternative compresses the tree and is not recommended. Browser screenshots are not a screen-reader, keyboard, or actual 200% zoom audit. Abdullah's desktop tree and accessible list prototype are present; Ammar's final design sign-off is recorded in section 11. Integrated accessibility checks remain required.

## 9. Styling decision and team handoff

| Choice | Fit for this project | Cost / risk | Decision |
| --- | --- | --- | --- |
| CSS Modules + CSS custom properties | Vite supports `.module.css` directly; component styles stay close to owner code; logical properties make RTL explicit; plain CSS preserves this restrained identity. | Team must maintain a small token and component convention. | **Approved by Ammar** for FE-AM-03; integration and accessibility gates remain separate. |
| Tailwind | Fast responsive utilities with theme variables and consistent scales. | Another styling dependency/configuration layer and long class strings across four owners; custom graph/RTL states still need review. | Defer. |
| Tailwind + shadcn/ui | Gives editable component source and useful primitive patterns. | Adds Tailwind and copied component source to maintain; default kit styling risks generic product identity; integration work is larger than current shared component need. | Defer; reconsider only for a proven complex primitive need. |

The comparison uses [Vite CSS Modules](https://vite.dev/guide/features.html#css-modules), [Tailwind theme/responsive documentation](https://tailwindcss.com/docs/theme), and [shadcn/ui introduction](https://ui.shadcn.com/docs). No package was installed. The disposable prototype uses plain CSS to show the design; it is not production CSS Modules architecture.

**Ammar to FE-AM-03:** Publish the approved tokens and shared component contracts first. Own shell/router, mock DTO/client/fixtures, and S03/S10. Preserve synthetic state in memory and use exact status strings. Keep route names and responsive rules in one shared contract. Treat the disposable visual study as a reference, not code to copy into production.

**Abdullah:** Design the complete S04 tree with keyboard list and mobile dependency drill-down, and S09 details surface. Confirm tree/list parity and seven-digit IDs. Return component interface needs to Ammar; do not alter shared shell/router.

**Khaled:** Design S01/S02/S08 against shell, type and language rules. Keep assistant explanation separate from eligibility decision and show unavailable fallback. Return route/export and shared-component needs.

**Mohammad:** Design S06/S07 with explicit unknown fields and all four exact status labels. Distinguish selections from checks, show stale/error states, and use the advisory/DEMO boundary. Return route/export and shared-component needs.

**Remaining integration checks:** run desktop/tablet keyboard and screen-reader review, inspect rendered contrast and focus states, and test actual 200% zoom. Abdullah's desktop tree and accessible list prototype are present in PR #19; mobile dependency drill-down remains deferred to AM-35. Mohammad's Planner/Results screens require their own design review when delivered.

## 10. Rendered visual artifacts

Open [the disposable visual prototype](visuals/fe-am-02.html) locally in a browser. The topbar and footer controls switch between S03, S10, English/Arabic, and the component sheet. The `previews/` directory contains fixed-viewport PNG exports, including:

| Review surface | Low fidelity | High fidelity |
| --- | --- | --- |
| S03 desktop / mobile | [Desktop](visuals/previews/overview-wireframe-desktop.png) · [Mobile](visuals/previews/overview-wireframe-mobile.png) | [Desktop EN](visuals/previews/overview-desktop-en.png) · [Desktop AR](visuals/previews/overview-desktop-ar.png) · [Mobile EN](visuals/previews/overview-mobile-en.png) · [Mobile AR](visuals/previews/overview-mobile-ar.png) |
| S10 desktop / mobile | [Desktop](visuals/previews/about-wireframe-desktop.png) · [Mobile](visuals/previews/about-wireframe-mobile.png) | [Desktop EN](visuals/previews/about-desktop-en.png) · [Desktop AR](visuals/previews/about-desktop-ar.png) · [Mobile EN](visuals/previews/about-mobile-en.png) · [Mobile AR](visuals/previews/about-mobile-ar.png) |
| Shared components / overlays | — | [Desktop library](visuals/previews/components-desktop-en.png) · [Mobile Arabic](visuals/previews/components-mobile-ar.png) · [Dialog](visuals/previews/components-dialog-desktop.png) · [Mobile More](visuals/previews/overview-more-mobile-ar.png) |
| Responsive and states | — | Tablet 1024 and 768 px EN/AR for both screens; mobile 320 px; [S03 empty](visuals/previews/overview-empty-mobile.png), [error](visuals/previews/overview-error-desktop.png), and [split alternative](visuals/previews/overview-layout-alternative.png). |

The prototype uses only synthetic course names and seven-character IDs, visibly labels examples **DEMO**, and makes no backend request or eligibility decision. It includes a focusable native dialog, a mobile More sheet, a list alternative to the small path preview, and a reduced-motion rule. `capture.py` reproduces previews with local Edge and the already available Python `websocket-client` module; no production dependencies were installed. The font files are local copies of Inter and IBM Plex Sans Arabic with their OFL licenses in `visuals/assets/`.

## 11. Completion review — 2026-12-12 (AM-43)

### Ammar's FE-AM-02 package

- S03 and S10 low- and high-fidelity English/Arabic proposals, shared components, RTL behavior, and shell direction are documented and rendered in section 10.
- The visual choice is fixed to the existing academic-planning identity: light paper-like canvas, forest green, clear rules, and bilingual humanist sans typography.
- S05 Completed Courses stays at `/workspace/completed`; S06 Planner stays at `/workspace/planner`. They are separate tasks with separate navigation labels, not tabs inside a shared “My Courses” page.
- The four Arabic status labels follow the shared display mapping: `eligible` = `مؤهل للمراجعة` (eligible for review), `ineligible` = `غير مؤهل`, `already_completed` = `مكتمل مسبقًا`, and `needs_review` = `يحتاج إلى مراجعة`. The `eligible` wording remains advisory and does not imply registration approval.
- The provided local prototypes and screenshots are the handoff format. No editable Figma file was supplied, and the connected seat is view-only, so Figma editing is not an acceptance requirement.
- Ammar's instruction to complete this package is recorded as final approval of the documented design direction. Team-specific component and accessibility gates remain part of integration, not FE-AM-02 design authorship.

### Khaled's S01/S02/S08 requirements

- S01 Landing and S02 Tutorial use the public header; S08 Advisor uses the workspace shell. They are mounted at `/`, `/how-it-works`, and `/workspace/advisor` and marked non-placeholder in route metadata on `integration/Ammar` at `9a85dde`.
- Khaled's feature components remain unchanged and use the shared locale state, Button component, and established type/color tokens.
- The Advisor separates guidance from eligibility. Its no-gateway state explains that live service is unavailable, disables sending, and presents no fabricated answer. A live gateway remains unconnected until a safe transport is agreed.
- Khaled's screen-level QA and browser screenshots remain his evidence. AM-41 adds route coverage and the public shell; it does not claim live gateway or full integrated screen-reader/zoom approval.

### Remaining product integration gates

- Abdullah's S04/S05/S09 components and desktop/Arabic artifacts are present in merged PR #19; PR #20 was merged into `integration/Ammar` at `6d63c70`. AM-41 connects these pages on `integration/Ammar` at `9a85dde`.
- Mohammad's S06/S07 screens and owner review remain outstanding.
- Integrated desktop/tablet browser review, keyboard/screen-reader checks, and actual 200% zoom remain under AM-09. The FastAPI planner-to-results journey is also open. Mobile remains deferred to AM-35.
