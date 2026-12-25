> **Historical development record — not current setup instructions.** For current provider and release status, see [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [current evaluation](../../LUNA_RAG_EVALUATION.md). Historical API and worklog details remain in [RG08 handoff](RG08_API_HANDOFF.md) and [worklog](RG08_WORKLOG.md). Experimental modules may have been archived.

# RG08 Full Corpus Roadmap

Branch: `feat/khaled-rag-full-corpus`; baseline: `7a0a4bc`. Target: all 61 canonical courses, grounded Arabic/English answers and a portable Agent API. Previous PR #9 is pilot delivery, not full release.

| Phase | Work | Exit gate |
|---|---|---|
| 01 | Environment and baseline | Clean branch, working dependencies, documented baseline |
| 02 | Batch corpus audit | All 61 records classified with issue codes |
| 03 | Batch corrections and source review | Validate pinned project KB, normalized projection, semantic sections and source qualifications; separate limited profiles and review before release |
| 04 | Full indexing | Reproducible educational index plus complete profile routing, coverage report, no cross-course contamination |
| 05 | Retrieval | Bilingual benchmark; reuse BM25/dense/hybrid and select based on results |
| 06 | Answer generation | Same-language answers, grounded citations, abstention and Ollama fallback |
| 07 | Batch evaluation | All-course smoke tests, independent sample review, fix failures and retest affected cases |
| 08 | API | Stable response contract, portable index provisioning, safe error handling |
| 09 | Delivery | Full regression, docs, publication review, commit/push and PR |
| 10 | Integration | Ammar merges; Abdullah connects API; team E2E and release review |

## Boundaries
- Preserve Core authority and canonical plan; do not change Core, Agent or shared contracts without coordination.
- No mass approval, blind hash refresh, invented source provenance, or automatic student-facing enablement.
- The owner-selected `data/knowledge/` project KB is the working source; original university PDFs are not mandatory. Distinguish project-authored or related-source material and limited profiles from confirmed institutional facts. Do not equate 61 parsed profiles with 61 substantive course syllabi.
- Keep generated indexes and raw audit outputs outside Git; coordinate source redistribution permissions.
- Use one batch workflow, existing tests and focused fixes. Do not repeat extensive pilot experiments per course.
