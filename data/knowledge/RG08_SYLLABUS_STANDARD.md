# RG-08 — Unified syllabus standard (current pilot policy)

Owner: Khaled | AI 2023/2024 | Project adaptation, not university-issued.

Keep one active PDF per seven-digit canonical ID at `data/knowledge/raw/<ID>.pdf`. Preserve original unchanged separately with filename, SHA-256, printed year/program/ID, page or line references and permissions. Never blend contradictory versions or infer identity from filename. Missing sections: **Not provided in source**. Missing official content stays blocked; illustrative generated profiles are not university evidence.

| Section | Required content | Pilot retrieval eligibility |
|---|---|---|
| 01 | Identity and source provenance | No |
| 02 | Course description | Conditional |
| 03 | Learning outcomes | Conditional |
| 04 | Weekly topics/topic progression | Conditional |
| 05 | Historical assessment snapshot | No |
| 06 | Practical tasks and activities | Conditional |
| 07 | References and learning resources | Conditional |
| 08 | Core alignment and usage notes | No |

Conditional means verified source-backed content with explicit section and course approval; not approval by default. Historical grading and current administrative facts are excluded. This tightens the older standard's optional assessment retrieval to match the implemented pilot gate.

Use metadata JSON and individual Markdown alignment review under `data/knowledge/metadata/` and `alignment_reviews/`. Record canonical ID/name/category/credits, active PDF and original hashes, source program/year, source ID, source locators, Core-only prerequisite/special conditions, discrepancies, section permissions, review and ingestion status. Existing legacy schemas require migration/review; use current audited pilot record 0114150 as a reference, not a blanket approval template.

Core authority: `data/plan/courses.csv`, `prerequisites.csv`, `academic_rules.json` and `src/core/`. Never change these based on a syllabus. Preserve exact conflicting claims and missing text in alignment reviews. Source-year difference alone neither establishes nor disproves equivalent content.

QA: validate identity, source version and permissions, exact hashes, readable Arabic/English rendering, section order, sourced claims, Core alignment, source page/line mapping and exclusions. Do not repair mismatches by copying current hashes without checking provenance. Keep original source text distinct from adapted text; source page ranges are not precise claim citations. Generated indexes outside Git. Review every course before ingestion; only 0114150 currently locally approved.
