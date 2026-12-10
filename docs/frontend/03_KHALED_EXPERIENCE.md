# Khaled — Landing, Tutorial & AI Experience
Proposed branch `feat/ui-khaled-experience` after the shared foundation is merged.

## THINK
New students need to understand *why* RegisterGuard exists, how to use it, and when the AI explanation is advisory. The assistant complements Core; it cannot decide status. Keep first screen as a meaningful product story, not a generic AI marketing template.

## PLAN
Own S01 Landing, S02 Guided Tutorial, S08 Advisor / Help.
- Landing: short hero, academic pain, three-step solution, truthful limitation, two CTAs. Signature course-journey connector, no synthetic testimonials/metrics.
- Tutorial: 4 concise steps — find course tree, check completed courses, add desired courses, review results — skip/back/replay, progress display; bot help unobtrusive.
- Advisor: clear chat panel with contextual suggestions, follow-up messages, clarification state, loading/error/fallback and advisor label. No overwhelming persistent right panel on mobile.

## IMPLEMENT
- Create feature folders `landing/`, `tutorial/`, `advisor/`; export page components.
- Use only Ammar's shared components and synthetic DEMO fixtures. Do not create new global colors.
- Build keyboard-friendly Next/Back/Skip, visible step labels and focus management; keep tutorial progress in memory and allow manual restart.
- Advisor mock uses explicitly synthetic text and demonstrates clarification/fallback without claiming verified course facts or a live eligibility result. The mock client makes no network call.
- Arabic labels and right-to-left message rendering; isolate seven-digit codes.
- Add tests for skip, back, restart, no model, clarification, empty/error state; mobile screenshots.

## BACKEND CONNECTION
- Any `/api/v1/advisor/message` path is only a proposal until FE-AM-08 approves it. The existing `build_advisor_graph` entry point stays host-side, with isolated thread IDs.
- The server maps safe `answer`, `clarification_question`, explicit operation status; never send graph state, `retrieved_evidence`, profile metadata or unsafe raw warnings to browser.
- Catalog/syllabus content blocked by verification gates should show a concise unavailable/review message.
- If assistant fails, the planning and eligibility UI still works. Do not synthesize eligibility from chat.

## ACCEPTANCE
- User understands value and app use before reaching workspace; tutorial optional and replayable.
- Advisor is useful without being visually dominant; all states accessible and responsive.
- No generated AI claims are turned into a green 'eligible' card.

## CODEX CHAT STARTER
I am Khaled planning RegisterGuard S01 Landing, S02 Tutorial, and S08 Advisor. Read `AGENTS.md`, `docs/frontend/00_MASTER_PLAN.md`, this file, and the shared browser-safe DTO. Python Knowledge remains Khaled-owned; Python Agent remains Abdullah-owned. Design against shared components, synthetic DEMO fixtures, and in-memory state. Do not edit Core, Knowledge, Agent runtime, shared router/DTO, or other owners' features. Keep the assistant advisory and usable when unavailable. Report design decisions, risks, and later test needs.
