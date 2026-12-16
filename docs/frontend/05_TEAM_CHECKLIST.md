# Team daily workflow — short checklist

**Frontend ownership:** Ammar — shared architecture/design system/router/mock client, S03/S06/S07/S10, integration, and approved adapter (S06/S07 taken over on 2026-12-13); Khaled — S01/S02/S08; Abdullah — S04/S05/S09. Python module ownership is unchanged.

## Before work
- [ ] Confirm task/owner/approved integration base (`git status --short --branch`; `git fetch origin --prune`).
- [ ] Read `AGENTS.md`, `AMMAR_CODEX_ROADMAP.md` FE-AM backlog, `docs/frontend/00_MASTER_PLAN.md`, and your personal file.
- [ ] Check teammate PRs and current schema/tokens before coding.
- [ ] Begin independent design planning for your assigned screens from the shared DTO and common product direction. Styling is compared in FE-AM-02.
- [ ] Sketch your desktop/tablet screen and loading/empty/error/review states. Keep the interactive course tree central and provide an accessible keyboard list path.
- [ ] Do not scaffold or add dependencies before FE-AM-03 is approved and the shared foundation is ready.

## While building
- [ ] Only change your feature directory.
- [ ] Reuse shared buttons, status styles, forms and typography.
- [ ] Use synthetic mock data labeled DEMO; keep student state in memory only. Mock mode makes no backend request.
- [ ] Use human-centered copy. Make every button action work.
- [ ] Handle Arabic RTL, LTR seven-digit string IDs, keyboard, and reduced motion at desktop/tablet widths (768px and wider).
- [ ] Never invent academic rules or override Core.

## Before PR
- [ ] Format/lint/typecheck/unit tests/build pass (record exact command and count).
- [ ] Screenshots for the current stage: 768px tablet, 1024px, and 1440px desktop.
- [ ] Empty, slow, error, mixed-status and accessibility scenarios tested.
- [ ] PR only feature-owned files, explain changed files and integration needs.
- [ ] Target `integration/Ammar`; Ammar merges after explicit review.

## Final UI stage — mobile
- [ ] Begin only after all desktop/tablet screens, shared routes, and the FastAPI end-to-end flow are integrated.
- [ ] Add mobile navigation and screen layouts, then capture 320px and 375px screenshots.
- [ ] Check 200% zoom/reflow and repeat keyboard/accessibility review on the mobile layout.

## Done means
✅ Clean visuals + usable actions + responsive + accessibility + synthetic in-memory mock flow + reproducible tests. Backend approval is a separate later gate, not a condition for mock-only work.
