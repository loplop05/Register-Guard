# Khaled UI refinement — review candidate

Baseline: e7d0ca480d9d3a97f1ce19456d1033320015a588. Branch: feat/ui-khaled-experience.

- S01: conceptual branched planning journey, more deliberate spacing and hierarchy. No prerequisite claims.
- S02: local practice selection, reset on step change; no changes to real student selections. Refined progress and step layout.
- S08: clearer unavailable notice, help navigation and disabled composer; unchanged gateway contract. No simulated AI responses.
- Existing forest/paper/ink tokens and shared Button preserved. Purple theme switch is an open coordination request to Ammar (not implemented or assumed approved).
- Prior user-run baseline after first implementation: 13 frontend tests, 512 backend tests, typecheck/lint/build pass. Build did not include new screens because router registration is pending.
- This patch adds one tutorial test; expected total 14, not yet executed. Re-run all gates and inspect actual React preview at 100% browser zoom, 320/375/768/1024/1440 CSS px, both locales, keyboard and 200% zoom.
- Public layout, production routes, real Advisor gateway remain pending owner review. Do not merge yet.
- No shared or backend source edits. Existing temporary preview is local only and should not be staged.
- Restore the prior backup if refinement is rejected; do not reset unrelated files.
