# Khaled MVP Knowledge and Agent Integration

> **Historical completion snapshot:** Runtime and provider results in this December 2026 handoff predate AM-81. Any Ollama/DeepSeek notes describe the previous integration experiment, not current configuration or fallback. See [the current Luna migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

**Updated:** 2026-12-12
**Delivery branch:** `feat/khaled-mvp-knowledge-integration`
**Integration base:** `origin/integration/Ammar` at `b435244ca76b4867806f97af8c5a2d6602c95a07`
**Disposition:** catalog-name flow is implemented. Student-facing RG08 answers and citations remain release-gated.

## English course names

All 61 project catalog courses now have a non-empty `name_en`. Values come from the existing per-course Knowledge metadata (`canonical_course_name_en`, when present, otherwise `course_name_en`). Four editorial warnings were removed from the display value for `0142436`, `0142490`, `0142491`, and `0142492`; their meaning is retained in `name_en_classification`.

The classifications describe the project display label. They do not authenticate a university document or assert that a translated label is an official university title.

| Classification | Count | Meaning |
| --- | ---: | --- |
| `source_english_title_unverified` | 5 | English wording recorded in a supplied source; university authorship was not independently authenticated. |
| `project_translation` | 21 | Project translation of the catalog title; not presented as an official English title. |
| `project_descriptor` | 6 | Descriptive project label where the source does not establish the same English course identity. |
| `project_reviewed_label` | 29 | Existing project metadata label with no explicit source-title classification in the alignment notes. |

The complete per-course names and classifications are in `data/plan/course_names_en.csv`. The existing eight-column `data/plan/courses.csv` remains byte-for-byte identical to the integration base; this keeps Abdullah's V2 course-tree CSV assumptions compatible.

Flow: `courses.csv` loads deterministic course data -> the Core catalog loader validates the complete English-name sidecar against the same seven-digit course IDs -> existing `/api/v1/catalog` mapping returns `name_en` -> shared frontend catalog type and course tree use it, with the existing Arabic fallback. If the sidecar is absent or malformed, the Core catalog still loads and the API returns no English names. The Core never uses `name_en` to calculate eligibility.

## RG08 and Advisor status

The documented evaluated index exists locally and matches the pinned SHA-256 `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`. The retrieval pipeline pin also matched during runtime readiness. The index path was supplied only to the smoke-test process; it is not in Git or the process-wide environment.

Live `KnowledgeAPI` smoke used the local `qwen3:4b` model:

| Case | Observed result |
| --- | --- |
| English and Arabic supported course questions | Internal `evidence_review_pending` candidates; empty answer |
| Unsupported sourdough and pottery questions | `no_supported_evidence` |
| Eligibility question | `core_only` |
| Limited course profile | `profile_only` |
| Unknown course ID | `unknown_course` |

Every response kept `student_facing=false`. The live Agent Knowledge adapter mapped these to fixed `review_required`, `delegate_core`, `limited_profile`, and `clarify_input` actions without returning evidence. The HTTP Advisor endpoint returned `503` because `DEEPSEEK_API_KEY` is not configured. Therefore a successful live LangGraph -> Advisor API -> browser answer was **not run**.

The current policy also remains `content_release=review_pending`. The API returns no public citations, and the Advisor UI rejects unknown response fields. No retrieved quotations, private paths, evidence summaries, hashes, prompts, or diagnostics were enabled for students.

The local S08 browser smoke used the integrated Vite proxy and FastAPI app without a DeepSeek key. English and Arabic submissions both showed the generic retryable error for the API's `503`; the page exposed no evidence or source list and made no external requests. The Arabic route remained RTL. This verifies the unavailable-state fallback, not successful answer generation.

## Remaining blockers, attempts, owners, and next steps

| Blocker | Attempt and observed result | Responsible owner | Remaining step |
| --- | --- | --- | --- |
| Successful DeepSeek/LangGraph/Advisor/S08 runtime smoke | Verified the pinned index hash, ran KnowledgeAPI with local Ollama, and tested the no-key Advisor HTTP and S08 fallback. The Advisor returned 503 without `DEEPSEEK_API_KEY`; no secret was committed or displayed. | Abdullah (runtime owner) | Configure the credential locally, then run English and Arabic requests through LangGraph → Advisor API → S08 and record redacted status/grounding outcomes. |
| Independent review of English titles | Populated all 61 names from existing project metadata, normalized four editorial annotations, and recorded classifications (5 unverified source titles, 21 translations, 6 descriptors, 29 project-reviewed labels). This is not independent confirmation of official English titles. | Academic reviewer and release owner, with Khaled supplying source metadata | Verify all 61 titles against an approved current source; record whether each is an official title or project translation and approve the wording/source for display. |
| Source-use authorization and independent semantic review | Checked source metadata and the exact index; local model results stayed `evidence_review_pending` with an empty answer. This is not human approval. | Academic reviewer and release owner, with Khaled supplying source artifacts | Record permission, active source/version and course identity; review claim-by-claim support and page locators; run an independently authored held-out set; record release approval. |
| Public citations in the Advisor | Confirmed the current adapter drops evidence and the HTTP/UI boundary does not expose source fields. No projection was added while source approval is pending. | Abdullah (Agent owner), coordinated with Ammar | Define an allowlisted citation contract from approved evidence, add adapter/API/UI tests for grounded citations and internal-field rejection, then rerun the full runtime smoke. |
| Selected-course handoff from Curriculum Map V2 | PR #24 compatibility passes; its selected-course Advisor action remains disabled because the Advisor Course Context contract is not agreed. | Abdullah and Ammar | Agree the minimal course-context request/response fields, wire the action, and add an integration test without changing Core eligibility authority. |

## Evidence review and future public source projection

Exact quotes, source hashes, and model judgments do not independently establish semantic support or source-use permission. The existing RG08 delivery records that independent semantic review and explicit student-facing release approval are incomplete. No reviewer or approval is claimed here.

Before enabling student-facing academic answers, an independent reviewer and the release owner must approve the source authorization, active document/version, course identity, semantic support for every claim, exact page locator, held-out evaluation, and fallback behavior. Any missing or failed check must return the existing review/unavailable response with no answer and no source list.

Proposed public source fields after approval: course ID, approved display title, source classification, document version, section, page, and the exact reviewed supporting excerpt. Do not include paths, fingerprints, internal scores, retrieval state, or unreviewed evidence. The Agent owner must provide this projection through the safe adapter before the Advisor API or S08 may render it.

## Abdullah's Interactive Curriculum Map V2

PR [#24](https://github.com/loplop05/Register-Guard/pull/24) remains open at `0518d60ed933d5947a4e5015106c4ed9a2850318`, based on `b435244`. Its course tree, detail, list, and search code reads `name_en` and falls back to Arabic when absent. It was used only as a compatibility test head; none of its commits or files belong in this delivery branch. The selected-course Advisor action is still disabled pending the separately owned Course Context contract.

## Owner actions and release gates

- **Ammar:** review the additive `Course.name_en` contract and optional catalog-loader change. They only transport display metadata and do not change Core decisions. Update the Ammar-owned roadmap/change log after review.
- **Historical next step (superseded):** configure the old DeepSeek runtime locally without sharing or committing the key, then run the full LangGraph/Advisor HTTP smoke. Coordinate the safe, approved-source projection in `src/agent/**`; the current adapter intentionally drops evidence.
- **Academic reviewer and release owner:** complete and record independent source/semantic review and explicit release authorization. Until then, keep student-facing academic answers and citations disabled.
- **Abdullah and Ammar:** handle the separate Course Context contract before enabling the selected-course Advisor action in PR #24.
- **Khaled:** maintain the course-name metadata and RG08 runtime artifacts; never commit the evaluated index, source PDFs, model files, or credentials.

## Verification record

Against the exact PR #24 combined worktree (PR head `0518d60ed933d5947a4e5015106c4ed9a2850318` plus only this delivery patch):

- Python 3.11 project environment (`C:\Users\LOQ\Desktop\RegisterGuard-Workspace\Register-Guard\.venv\Scripts\python.exe -m pytest -q`) — **PASS, 521 passed**.
- `python -m compileall -q src tests` — **PASS**.
- `git diff --check` — **PASS**.
- `cd frontend && npm run typecheck` — **PASS**.
- `cd frontend && npm run lint` — **PASS**.
- `cd frontend && npm run test:unit` — **PASS, 61 tests**.
- `cd frontend && npm run build` — **PASS**; Vite reports a 704.26 kB minified JavaScript chunk advisory.
- Focused API/interface tests after the sidecar change — **PASS, 15 passed**.

The live KnowledgeAPI smoke used the local Ollama model and the exact pinned index, but the full DeepSeek LangGraph-to-Advisor successful-answer path was **NOT RUN** because `DEEPSEEK_API_KEY` is unavailable. Independent academic review, source-use authorization, held-out review, and release approval also remain **NOT COMPLETE**. Passing software tests establish integration behavior only; they do not satisfy those human release requirements.

## AM-51 Task 03 source verification update

The follow-up implementation and fresh RG08 corpus evaluation are recorded in [AM-51 Task 03 completion](AM51_RG08_TASK03_COMPLETION.md). It adds a full index-to-metadata/PDF verification workflow, exact active-page evidence checks, conservative claim assessment, gated grounded-answer/citation preparation, and an isolated S08 source-card component. The component is not mounted in production. Source authorization, independent title and claim review, and public release remain pending.

### 2026-12-13 review update

PR #25 incorporates the current integration branch with Curriculum Map V2, Abdullah's Agent preparation and Ammar's Planner/Results. The malformed bundle and roadmap findings are fixed. Catalog provenance is complete in the sidecar and matrix, with the shared projection pending Ammar and the UI owner. The [remediation record](AM51_RG08_TASK03_COMPLETION.md#2026-12-13--pr-25-review-remediation) contains source decisions, live runtime evidence and final tests.
