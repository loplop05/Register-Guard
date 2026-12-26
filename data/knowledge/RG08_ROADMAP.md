> **Historical development record — not current setup instructions.** For current provider and release status, see [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [current evaluation](../../LUNA_RAG_EVALUATION.md). Historical API and worklog details remain in [RG08 handoff](RG08_API_HANDOFF.md) and [worklog](RG08_WORKLOG.md). Experimental modules may have been archived.

# RG-08 — Current roadmap

Owner: Khaled | 2026-11-26 | AI plan 2023/2024 | `feat/khaled-syllabus-rag`

Supersedes the November 12 design proposal. Internal single-course pilot, not a student-facing release. See [handoff](../../docs/HANDOFF.md), [implementation guide](../../docs/RG08_IMPLEMENTATION_GUIDE.md) and [limitations](../../docs/RG08_KNOWN_LIMITATIONS.md).

| Phase | Status | Evidence / next gate |
|---|---|---|
| RG08-00 scope | Established | Core authority; read-only plan |
| RG08-01 source preparation | Prepared 61/61 records | 51 matching active PDF hashes; 60 courses blocked |
| RG08-02 extraction | Implemented for pilot | Broader source QA pending |
| RG08-03 chunks/index | Local pilot | 0114150, 7 chunks reported |
| RG08-04 retrieval | Implemented / experimental evaluation | BM25 baseline; optional dense/hybrid and reranking; blind evaluation pending |
| RG08-05 generation | Diagnostic only | Qwen3:4b, 3/4 positive drafts, known Arabic issues |
| RG08-06 API | Internal handoff | Abdullah adapter and authorized index provisioning pending |
| RG08-07 delivery | In progress | Documentation, regression, review, commit, push, PR |

## Final delivery order
File organization completed; Ammar memory/skills merged locally at 3f28fad; AI-assisted source review completed. Apply documentation patch, review final API contract, run post-merge regression, review exact staged files and sharing permissions, commit to Khaled branch, push only that branch, open PR to integration/Ammar. Ammar alone reviews/merges. No automatic approval or release.

## Future release gates
Resolve metadata/hash/source issues before wider ingestion; review source permissions and exact spans independently; blind bilingual evaluation including partial evidence; Arabic quote/language fixes; cross-branch index provisioning; Agent integration tests and explicit student-facing approval. Core alone owns eligibility. Never change canonical rules from a syllabus.
