# RegisterGuard - Khaled Final UI Handoff

> **Historical UI handoff:** The backend-provider notes below describe the December 2026 integration snapshot. Ollama/DeepSeek are not current setup instructions or production fallbacks. The production Advisor now uses GPT-6 Luna through OpenAI Responses; see [the current user guide](ADVISOR_USER_GUIDE.md) and [migration plan](../../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

## 1. Delivery Information

- Owner: Khaled
- Branch: feat/ui-khaled-experience
- Baseline: e7d0ca480d9d3a97f1ce19456d1033320015a588
- Date: 2026-12-11
- Target branch: integration/Ammar
- Status: Feature implementation and automated QA complete
- Integration approval: Pending

## 2. Delivered Screens

### S01 - Landing Page

Route: /

- Project introduction and problem statement.
- RegisterGuard value proposition.
- Academic planning journey.
- Course planning visual structure.
- Navigation calls to action.
- Arabic and English support.
- Responsive feature layout.

### S02 - Guided Tutorial

Route: /how-it-works

- Interactive four-step onboarding experience.
- Course tree explanation.
- Completed and desired courses explanation.
- Eligibility results explanation.
- Practice interactions.
- Progress indicator.
- Next, Back, Skip, Finish and Restart.
- Tutorial practice does not modify actual student data.

### S08 - AI Advisor

Route: /workspace/advisor

- Advisor conversation interface.
- Suggested questions.
- Message composer.
- Loading and response presentation.
- Error, retry and clarification states.
- Explicit unavailable-service behavior.
- Gateway integration boundary.
- Arabic and English support.
- No fabricated live AI responses.

## 3. Source Files

frontend/src/features/landing/
- Landing.tsx
- Landing.module.css
- Landing.test.tsx

frontend/src/features/tutorial/
- Tutorial.tsx
- Tutorial.module.css
- Tutorial.test.tsx

frontend/src/features/advisor/
- Advisor.tsx
- Advisor.module.css
- Advisor.test.tsx

Total: 9 feature source and test files.

## 4. Design and Architecture

- React and TypeScript.
- CSS Modules.
- Existing shared design tokens.
- Existing green visual identity.
- Existing shared state integration.
- Arabic RTL and English LTR.
- Feature-scoped responsive behavior.
- Reduced-motion support.
- No new project dependencies.
- No changes to shared architecture.
- No changes to Python backend.

## 5. Final Automated Validation

### Frontend

- Typecheck: PASS
- Lint: PASS
- Lint warnings: 0
- Lint errors: 0
- Unit tests: 14/14 passed
- Production build: PASS
- npm audit: 0 vulnerabilities

### Backend

- Regression tests: 512/512 passed
- Runtime: 11.74 seconds
- Python dependency check: PASS

### Browser QA

- Initial run: 24/54 passed
- Final run: 54/54 passed

Coverage:

- 30 responsive layout checks.
- 6 reflow proxy checks.
- 6 keyboard and visible focus checks.
- 6 reduced-motion checks.
- Landing CTA navigation.
- Tutorial interactions in English and Arabic.
- Advisor unavailable behavior in English and Arabic.
- Uncaught JavaScript exceptions check.

Viewport widths:

1440px, 1024px, 768px, 375px, 320px.

Reflow proxy: 720px.

## 6. QA Evidence

Expected final evidence directory:

docs/frontend/khaled/qa/final/

Original successful browser QA run:

Khaled_Browser_QA_2026-12-11T13-18-56-041Z

See the browser QA report, JSON results and screenshots.

## 7. Integration Responsibilities

### Ammar - Integration Lead

- Register S01, S02 and S08 in the application router.
- Coordinate public landing and tutorial layouts.
- Connect shared navigation and application state.
- Coordinate Advisor gateway integration.
- Review the shared 1024px minimum-width restriction.
- Validate the integrated responsive application shell.
- Coordinate the requested purple theme option.
- Perform integrated regression testing.

### Abdullah

- Coordinate Course Tree and Completed Courses links.
- Coordinate Course Details links.
- Support Advisor and Agent integration contracts.
- Preserve authoritative eligibility decision boundaries.

### Mohammad

- Coordinate Planner and Results navigation.
- Verify the tutorial-to-planner user journey.
- Ensure consistent integrated screen behavior.

### Khaled

- Support review of delivered feature components.
- Resolve confirmed feature-level integration defects.
- Preserve knowledge and RAG implementation boundaries.

## 8. Open Integration Items

- KUI-I01: Public application layout.
- KUI-I02: Live Advisor gateway.
- KUI-I03: Shared component coordination.
- KUI-I04: Curriculum navigation coordination.
- KUI-I05: Planner and Results navigation.
- KUI-I06: Shared responsive layout restriction.
- Theme switcher: Shared design-system coordination.

See KHALED_UI_INTEGRATION.md for details.

## 9. Known Limitations

- Screens were tested in an isolated React preview.
- The production router has not yet registered these screens.
- Successful production build does not prove route integration.
- Live Advisor connectivity is not yet verified.
- No mock AI response is presented as a real response.
- Shared minimum width was overridden only in temporary QA.
- Integrated responsive shell verification remains open.
- 720px reflow is a proxy, not actual 200% browser zoom.
- Automated accessibility checks are not full WCAG certification.
- Manual visual evidence review remains a separate check.

## 10. Temporary Preview Cleanup

Removed:

- frontend/khaled-preview.html
- frontend/src/khaled-preview.tsx

Final typecheck, lint, unit tests, production build
and backend regression passed after cleanup.

## 11. Supporting Documents

- KHALED_UI_BASELINE_REPORT.md
- KHALED_UI_DESIGN_PROPOSAL.md
- KHALED_UI_IMPLEMENTATION_HANDOFF.md
- KHALED_UI_INTEGRATION.md
- KHALED_UI_PREVIEW_REPORT.md
- KHALED_UI_REFINEMENT.md
- KHALED_UI_TEST_REPORT.md
- KHALED_UI_WORKLOG.md

## 12. Delivery Decision

Feature implementation: COMPLETE.
Automated feature QA: PASSED.
Final regression: PASSED.

Integrated product acceptance: PENDING.
Integration lead approval: PENDING.
Commit, push and PR: Subject to authorized review.
## Context-aware Advisor acceptance (2026-12-16)

The [Advisor guide](ADVISOR_USER_GUIDE.md) covers the local runtime and General and Personalized modes. The [G01–G11 fixture](../../../data/demo/advisor_product_cases.json) is a development regression set. The previous manual baseline was 1 pass, 2 partial, and 8 fail. The combined candidate passed all eleven over authenticated loopback HTTP using the real catalog. These cases are separate from K2 and K3.

| Case | Baseline failure layer | Verified change |
| --- | --- | --- |
| G01 | Project introduction routed out of scope. Reproduced through HTTP. | Explains reviewed catalog, planner, eligibility and registration limits. |
| G02, G03, G05, G06 | Correct course resolution followed by generic catalog projection. G02 was reproduced through HTTP. | Projects verified direct prerequisites or dependents for each resolved course. |
| G04 | Earlier credit and identification result passed. | Retains canonical Machine Learning ID and three credits. |
| G07 | Manual clarification. The baseline rerun resolved the ID but returned a generic card. | Uses prerequisite coverage to explain the verified absence. |
| G08 | Manual generic clarification instead of the applicable rule. | Explains the verified final-semester requirement for 0420101. |
| G09 | Manual generic clarification and no current plan on the wire. | Resolves Machine Learning, shows its prerequisite, and requests the current plan or missing facts. |
| G10 | Unknown ID fell through to generic clarification. | Identifies the supplied ID as absent from the reviewed catalog. |
| G11 | General planning supported only literal shortcut wording. | Provides planning guidance for a new student without asking for an ID. |

The general route recognizes reviewed catalog names, IDs, and aliases and renders trusted facts. The personalized route uses a strict per-turn snapshot, never browser-supplied decisions. Core recomputes each check. Positive conversational eligibility stays gated. Plan facts stay out of model prompts and conversation storage. Remaining requests use the existing LangGraph and Knowledge path with the same release projection. Public messaging remains disabled and academic content stays at `review_pending`.

- The Core suite preserved the two manual plans and passed final-semester, training approval, placement, and elective-cap scenarios. The web adapter had turned omitted exemptions into an explicit empty list. Preserving omission restored Edge score-80 behavior without changing Core. Results showed reviewed exemptions and Completed remained at zero. Explicitly empty exemptions still produce review when they conflict with the score.
- Edge passed real general, opt-in, hypothetical, updated-plan, and Arabic opt-out turns. Chrome passed offline draft retention and a real retry. Both browsers passed the bilingual website journey, stale-result suppression, navigational Back, and fullscreen exit with no mounted blank frames. The first responsive run found mobile overflow in the course picker. The fix passed 12 targeted language, theme, and mobile/desktop layout checks in each browser. Native 200% zoom set through each browser's own Settings passed all ten routes in both languages. Spoken screen-reader behavior was not evaluated.
- A cold concurrent browser run did not finish its J02 turn before the harness deadline. After the API began sharing the verified retriever per process, the exact configured HTTP J02 completed in 132.8 seconds with `200/review` and only the public fields. Cold latency remains a limitation. Public operation requires the deployment access checks and resolution of the four transitive `orjson` findings. [OSV advisory](https://osv.dev/vulnerability/PYSEC-2026-4404)

## Focused hardening

The new timing run used the exact J02 question over real loopback HTTP. A fresh Python process without prewarm took 49.21 seconds on its first request and 11.55 seconds on its second. Its first request spent 29.26 seconds initializing the encoder and corpus, 0.017 seconds retrieving, 19.81 seconds across four Ollama calls, and 0.057 seconds in the measured technical validator. Time outside the Knowledge call was about 0.06 seconds. The Ollama daemon was reused across runs, so model residency varied. An exploratory four-thread run did not reduce embedding initialization or steady-state response time.

With background warm-up, initialization took 27.49 seconds before the first request. J02 took 11.90 seconds for the first request and 11.48 seconds for the next. Retrieval took 0.043 and 0.016 seconds. Ollama calls took 11.75 and 11.41 seconds, and technical validation took under 0.02 seconds each. This moves initialization out of the first request once warm-up has finished. It does not materially speed up warm generation. Both runs returned `200/review` with the public field allowlist. Neither pin or evidence-validation rule changed.

The unseen development set initially passed 1 of 11 tests. The follow-up adds self-reported passed hours, broader recommendation phrasing, and guarded topic carry-over between clauses. Missing hours remain unknown. Opting out omits the snapshot. Contradictory statements prompt the student to update the shared plan. The structured Core path can render independently of the model, but a positive conversational response still needs team approval and separate grounding sign-off. Use direct Planner results for positive eligibility. This remains development evidence, separate from K2 and K3.

## Final human acceptance corrections

The replay used the exact seven personalized prompts and the reported general failure. All eight passed through authenticated loopback HTTP with the reported synthetic plan. The fast path took 15–47 ms and called no model. An unseen first-term paraphrase exercised the new semantic fallback once and returned in 2.49 s. The fallback sends only recognized public task words to a closed-enum classifier. Course references and plan facts remain local. Unhandled opted-in turns do not forward the raw question to the Agent.

| Finding | Before | After |
| --- | --- | --- |
| First-semester planning | Generic clarification | Planner steps and questions about placement, exemptions and intended load |
| Completed courses | Generic clarification | The exact five completed IDs from the snapshot |
| Passed hours | Requests a course | Reports the provided 12 or states that hours are unknown |
| Missing prerequisites | Correct prerequisites under a clarification label | Answer with missing prerequisites and separately labeled unknown or unmet conditions |
| Recommendations | Repeated checks and unexplained list | Additional Core-screened options with credits, direct prerequisites and recorded completion context |
| Hypothetical completion | Requests the name despite the stated course | Models completion of 0112220 and identifies the satisfied prerequisite for 0112212. Saved facts stay the same. |

The other two personalized prompts still returned the exact desired-course list and explained the missing 0112220 prerequisite for 0112212. In an Edge replay, the entered 12 hours and explicit No reached the Core request and the Advisor sharing summary. Military Sciences returned ineligible. The original human session payload was unavailable, so its unknown value cannot be attributed to state loss or an omitted input with certainty.
