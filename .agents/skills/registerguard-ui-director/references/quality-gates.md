# UI quality gates (evidence-based)

## Gate 1 — Functional fidelity
[ ] Required student journey works, including editing selections and rerunning checks.
[ ] All four decision states handled using actual `AuditReport` data.
[ ] Invalid/empty/unknown input has clear feedback; optional AI failure degrades gracefully.
[ ] No invented official course rules or seat availability claims.

## Gate 2 — Visual fidelity
[ ] Consistent type scale, rhythm, alignment, spacing and purposeful hierarchy.
[ ] Arabic RTL labels wrap correctly, and LTR course codes are readable.
[ ] Desktop/mobile screenshots inspected; no clipping or horizontal overflow.
[ ] Light and mono-dark mode have comparable legibility if both implemented.
[ ] No fake metrics, decorative filler, incoherent icons, generic AI-generated gimmicks.

## Gate 3 — Interaction and accessibility
[ ] Keyboard use and visible focus; labels and error messages are perceivable.
[ ] Status is text + visual distinction, not color alone.
[ ] Contrast is sufficient for text and interactive elements.
[ ] Hover, focus, disabled and loading states exist for primary actions.
[ ] Reduced-motion preference handled; no blocking transitions.

## Gate 4 — Engineering discipline
[ ] No unrelated edits or dependency changes without approval.
[ ] Existing test suite executed and exact result recorded; build/lint run if present.
[ ] At least one desktop and one phone screenshot verified if browser tools available.
[ ] No unnecessary framework or gratuitous abstraction introduced.
[ ] Branch diff reviewed, PR target `integration/Ammar` follows current team agreement.

## Final response template
**Task:** ...
**Changed:** files/frames ...
**Why:** visual/UX issue fixed ...
**Verification:** exact tests and manual checks ...
**Visual audit:** screenshots checked or not available ...
**Team compatibility:** ...
**Merge:** MERGE READY / DO NOT MERGE YET with reason ...
**Next:** one small follow-up task ...
