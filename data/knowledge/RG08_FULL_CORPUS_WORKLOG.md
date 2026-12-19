> **Historical development record — not current setup instructions.** For current provider and release status, see [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [current evaluation](../../LUNA_RAG_EVALUATION.md). Historical API and worklog details remain in [RG08 handoff](RG08_API_HANDOFF.md) and [worklog](RG08_WORKLOG.md). Experimental modules may have been archived.

# RG08 Full Corpus Worklog

## 2026-11-27 — Foundation
- User-reported local baseline: branch synchronized and clean at `7a0a4bc`; Python 3.11.15; pip check clean; Qwen3:4b installed; 61 PDFs, 61 metadata records, 18 RG08 modules, 16 RG08 test files; service import and signature confirmed.
- Historical post-sync results: 186 focused tests and 345 full tests passed before final whitespace cleanup. No new test execution claimed.
- Pilot commit ancestor check reported 1; PR #9 merge state not independently confirmed (squash may change ancestry). No merge performed.
- Remote source inspection confirmed audit entry point `python -m src.knowledge.rg08_cli audit`; `rg08_audit` is a library module.
- Prior audit: 1 approved, 60 blocked; 51 matching active hashes, 6 mismatches, 4 missing/legacy. Fresh audit required.
- Next: apply foundation documents, run read-only batch audit, classify blockers before corrections.

## 2026-11-27 — Full corpus normalization and parser
- Foundation installed (4/4); initial strict audit: 61 records, 51 legacy hash matches, 1 approved, 60 blocked. Safe normalization changed 16 metadata files; protected-section flags reduced from 5 to 0. Historical pilot approval unchanged.
- Owner explicitly selected existing `data/knowledge/` as the project KB, without requiring original documents for all courses. Separate original provenance from active-page citation; no fabricated approvals.
- Project KB policy added; local user run: 16 tests passed, 34 parsed, 27 parser-blocked, 274 chunks. All 61 current PDF pins matched.
- Real supplied 61-PDF archive (174 pages) and 61 metadata records reconstructed locally, including 16 safe normalization changes; all metadata hashes matched the user review. Exact section anchors and block-aware extraction implemented. 56 educational candidates / 487 chunks; 5 limited profiles; 0 structural blockers. No raw PDF or Core/Agent/plan edits. Source qualifications remain explicit.
- Local reconstructed RG08 regression: 216 tests + 7 subtests passed, including 30 focused tests. Independent structural acceptance: 61 PDF and metadata digests, 487 chunk page/section checks, 5 profile citations, 56 BM25 isolation smoke checks. No live Ollama or full team regression performed. Local Windows installation pending until the owner runs the patch.
- Next: verify local parser installation, review content scope/quality, then implement full index and profile routing; final bilingual evaluation and release gate remain pending.

## Session record template
Date / phase / input evidence / changes / tests actually run / blockers / approvals / next action.
