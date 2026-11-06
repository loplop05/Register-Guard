# Visual system — premium academic product, not template UI

## Visual principles
- Calm, high-contrast, clear, precise. Arabic-first RTL.
- Choose one memorable product motif: prerequisite connection rail, course-code pill, or decision trace. Use it consistently, not as decoration.
- White/off-white and soft gray in light mode; charcoal and grayscale in mono dark. Reserve blue as a modest action accent and semantic status colors for statuses.
- Use a serious Arabic UI typeface with confirmed browser/Figma availability (for example, Cairo or Noto Sans Arabic) and harmonious Latin/numeric type. Do not ship unreadable fallback glyphs.
- Avoid style drift. Define tokens for background/surface/text/border/accent, status colors, spacing, radii, type scale, and shadow. Use 8px-ish rhythm with fine adjustments.

## Component rules
Buttons: prominent primary, quiet secondary, visible focus, disabled and loading. Inputs: search, selected chips, error, empty. Cards: clear headings, succinct reason, stable source placement. Status indicators: text + shape/icon + color. Disclaimers: readable, never hidden in tiny low-contrast text.

## Layout and information density
Use a crisp aligned grid, comfortable line-length, and unambiguous visual hierarchy. Avoid huge empty hero space that pushes work below the fold. Emphasize the student task. Design desktop at 1440px, tablet at 768px, and phone at ~390px. RTL must remain logical at all sizes.

## Motion specification
- Use interaction feedback, staggered appearance only where it clarifies flow, smooth result reveals, gentle focus/fade transitions.
- Limit to roughly 120–250ms for small interactions. Bigger route transitions may be slightly longer if clearly justified.
- Avoid continuous ambient movement, scroll hijacking, parallax, gratuitous hover scale, complex 3D.
- For reduced motion, remove nonessential animations; keep state changes understandable.

## Design critique checklist
Inspect typography hierarchy, alignment, 8px spacing rhythm, contrast, source traceability, status distinctions, RTL/LTR mixing, loading/empty/error states, mobile usability, and whether the design resembles generic dashboard templates. Propose targeted improvements with reasons; never just say 'make it modern'.
