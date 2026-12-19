> **Historical index note:** The evaluated owner index contains 486 chunks; 487 below is a historical reconstructed-environment count. For current provider and review status, see the [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [evaluation handoff](../../LUNA_RAG_EVALUATION.md). Policy boundaries remain in force.

# RG08 Full Corpus — Project Knowledge Base Policy

**Scope:** `feat/khaled-rag-full-corpus`; Phase 03-B/C/D. Owner-selected KB: `data/knowledge/`. All 61 catalog profiles are in scope. This policy is not university approval, an accuracy guarantee, a redistribution license, or a student-facing release.

## Decisions

- Use the 61 existing active project PDFs and their corresponding metadata. Do not require all original university documents to be collected again. Accept project-authored supplementary content and supplied course information as distinct, explicitly unofficial source types. Some profiles are limited to catalog information and may lack substantive educational content.
- `rg08_project_kb.py` is the new **explicit full-corpus preflight path**. The old strict `rg08_audit.py`, pilot approval CLI, and original API are retained unchanged for reproducibility; they do not yet implement this new policy. Do not override old approval fields to force a build.
- Preserve historical metadata. Create a normalized projection instead of rewriting 61 heterogeneous records: canonical ID, name, plan, category, credits, active PDF digest, provenance class and section page map. Historical hashes and original-source locators remain intact. Direct prerequisite reference data is read from the canonical plan only and excluded from retrieval.
- Pin the current active PDFs to the 61 SHA-256 values from the owner-supplied `RG08_Batch_Review_20261127_141158.zip` inventory. Missing legacy hashes or discrepancies against older records are warnings; an actual byte change relative to the pinned inventory blocks the profile until reviewed. A pin is not proof that the original syllabus was verified.
- Preserve semantic eight-section boundaries, not one rigid printed layout. Sections 01, 05 and 08 never enter candidate chunks; exclude recognizable administrative policy, unavailable-content placeholders, and source/layout labels. Missing or ambiguous boundaries, mismatched identity, unreadable PDF or changed bytes are reported. No automatic OCR, no generated replacement content, no invented citations. The parser uses a versioned, hash-bound manifest of exact headings on actual active PDF pages and PyMuPDF authored block order. It handles split numbers, bilingual headings, continuations, and reviewed semantic remapping. Changed bytes or unresolved/ambiguous anchors fail closed. Some RTL punctuation and font encoding artifacts remain; no claim of perfect extraction.
- Cite the exact **active project PDF and its physical page**, not an unverified original page. Original-source metadata remains separately labeled as recorded, not independently authenticated. Generated and limited profiles are not official syllabi. No current semester logistics or registration rules from RAG. Core is authoritative.

## Run

From repo root in the existing venv, after installing this patch:

```powershell
python -m src.knowledge.rg08_project_kb --out "../RG08_Backups/RG08_Project_KB_Review_NEW"
```

Use a new output directory each time. Output is outside the repository:

- `review.json`: normalized projection of all 61 metadata records, actual/pinned hashes, source classification, section page mapping, candidate count, warnings, excerpts and blocking reasons.
- `course_status.csv`: compact course-by-course review queue.
- `candidate_chunks.json`: extracted candidate material, deliberately uses `rg08_project_kb_candidate_v2`, **not** the service's deployable `rg08_index_v1` schema. Do not pass this to the current service as a production index.

- `course_profiles.json`: all canonical profiles with source/coverage state; five limited profiles carry separate exact active-page context, not educational chunks.

Statuses: `candidate_content` = structural candidate with educational chunks (not a semantic quality signoff); `profile_only` = a limited catalog or variable-content profile; `limited_no_content` = other profile with no usable educational text; `blocked` = unresolved structural/integrity issue. No original-source requirement is used to block project content.

## Actual full-corpus parser validation — 2026-11-27

- Selected inventory: 61 unchanged PDFs, 174 physical pages, 61 canonical metadata records. All pins match. The exact section-anchor manifest is `metadata/rg08_project_kb_sections.json`; it is specific to the pinned KB, not a fuzzy general-purpose PDF parser. Update anchors and pins through review when a PDF changes.
- 56 course profiles contain 487 educational candidate chunks; five profiles (`0142451`, `0142453`, `0142490`, `0142491`, `0142492`) have limited/variable content only. No blocked profiles in the tested snapshot. Limited profiles are not inserted into educational retrieval, and their context is for availability explanations only.
- `0142220`: printed section 04 is outcomes (semantic 03); printed 05 is weekly topics (semantic 04); printed 06 mixes assessment and teaching methods and is conservatively excluded as semantic 05. `0125220`: only shared overview, not the distinct related course's schedule/outcomes/tasks. Other recorded source-ID differences remain qualified adaptations. `0420101`: only description and resources are retained.
- Whole-block filtering and contiguous page-text verification avoid joining across omitted content; oversized blocks may still be split. Every candidate has `content_scope`, `official_university_document=false`, `schedule_scope=historical_or_illustrative_not_current`, and recorded source ID when available. Do not drop these qualifications when wiring the final API.
- Tests on reconstructed RG08 sources plus actual supplied KB: 216 passed + 7 subtests; focused KB/parser tests 30 passed (included in 216); 487 active page/section checks; 5 profile context checks; 56 BM25 isolation smoke checks. These checks do not establish answer correctness or original-university equivalence.

## Next gate

Review remaining extraction quality and source qualifications. Build a reproducible local full index for 56 educational-content profiles plus a separate 61-profile routing manifest (including five limited profiles). Preserve source scopes in service output, prevent eligibility and current exam logistics claims, run independent bilingual retrieval/generation evaluation, and obtain review before student-facing release. The old pilot remains unchanged. No Core/Agent/plan edits, no automatic Git actions. Do not claim redistribution permission or institutional approval.
