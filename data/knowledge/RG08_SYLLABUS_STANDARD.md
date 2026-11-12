# RG-08 — Unified Syllabus / Course Description Standard (v1)

**Owner:** Khaled
**Status:** Project standard for review; not a university-issued syllabus format
**Plan of record:** 2023/2024 AI specialization
**Applies to:** All 61 RegisterGuard catalog entries; syllabus and course-description sources

## 1. One active PDF per course

- Keep **one active, project-reviewed PDF** per canonical ID in `data/knowledge/raw/<COURSE_ID>.pdf` (seven digits, leading zeros preserved).
- Preserve the **original input document unchanged outside the active indexed corpus** (secure local archive when redistribution is not permitted), and save its original filename and SHA-256 in the metadata record. The active PDF may be a derived RegisterGuard profile and must say **Project adaptation — not university issued**.
- Never change `data/plan/`, overwrite the original university document, claim the adapted profile is official, or silently conflate source years.
- For conflicting or multiple source versions: review identity and content, select one active source version, log the selection reason, and disclose source year. Do not blend contradictory topics or assessment policies.
- Never index two different PDFs for the same canonical course as independent evidence by default.

## 2. Required **fixed order** for every adapted PDF

| # | Section | Required behavior | Allowed in RAG? |
|---|---|---|---|
| 01 | Identity & source provenance | Canonical course ID, Arabic and English title (if sourced), credit hours, category, 2023/2024 project plan, original printed plan/year, source file, page count | **NO** — metadata only |
| 02 | Course description | Faithful description, no additions; label original source page(s) | YES |
| 03 | Learning outcomes | Knowledge, skills, competences where supplied; retain source references | YES |
| 04 | Topic progression | Weekly topics if available; preserve week numbers and source-page references; otherwise topical outline | YES |
| 05 | Assessment snapshot | Only if source contains it; identify as historical, not current grading policy | Optional with qualifier |
| 06 | Practical tasks / activities | Only if supplied; week and source page | YES |
| 07 | References / learning resources | Only if supplied; label historical sources where applicable | Optional with qualifier |
| 08 | Alignment & usage notes | Identity verification; course prereq compared with Core; exact conflicts; what was excluded, version caveats | **NO** — metadata only |

If the source lacks a section, keep its heading and write **Not provided in source**. Never fabricate material to fill the uniform template.

## 3. Authority rules

- `data/plan/courses.csv`: source of **canonical seven-digit course IDs**, name and category.
- `data/plan/prerequisites.csv`: source of **37 project-approved course-to-course prerequisites**.
- `data/plan/academic_rules.json` and `src/core/`: source of special conditions, placement, eligibility and any `eligible` / `ineligible` status.
- **RAG only answers course-content questions.** Questions about prerequisites, eligibility, registration conditions, 90-hour rules, or departmental approval must be routed to the Core/Agent path, not answered from syllabus text.
- In case a source PDF has an older prerequisite, log a conflict. The project-facing **metadata-only** prerequisite may reflect the Core; preserve the original source claim in an alignment review. Exclude prereq sections from RAG indexing.
- If source has a different plan year, label `canonical_plan: 2023/2024` and retain `original_source.plan_year` separately. Never imply the original was issued under 2023/2024.
- The source year alone does not prove identical scientific content; apply the project assumption provisionally and flag actual content discrepancies for review.

## 4. Required metadata JSON (`data/knowledge/metadata/<COURSE_ID>.json`)

Use the accompanying `0112212.metadata.json` as the filled example; it defines:

- `canonical_course_id`, course titles, category, credits, `canonical_plan`.
- `active_pdf`, `adaptation_status` and original source name/hash/year/page count.
- `core_rules_only` prerequisite IDs and comparison status (`rag_retrieval_allowed: false`).
- `rag_sections[]` with original source pages and `retrieval_allowed`.
- `excluded_from_rag[]`, `source_alignment` and review notes.

**Citations:** Every indexed section must carry `source_file`, `source_page`, `canonical_course_id`, `section_id` and `original_source.sha256`. RAG citations always point back to the original source pages, not guessed page numbers in a generated PDF.

## 5. Directory roles

```text
data/knowledge/
  raw/                         # One active PDF per canonical course
    0112212.pdf
  processed/
    extracted/                 # Later: normalized extracted texts, not a second PDF
    chunks/                    # Later: retrieval-ready chunk records
  metadata/
    0112212.json               # Source/version/citation manifest
    alignment_reviews/         # Discrepancy notes
  RG08_ROADMAP.md
  RG08_WORKLOG.md
  RG08_SYLLABUS_STANDARD.md     # This reference document
```

Keep generated embedding indexes outside tracked source material by default; do not push university PDFs without permission.

## 6. Per-document QA checklist

- [ ] Course ID (seven digits) matches the canonical catalog; never infer identity from file name alone.
- [ ] Source title and category checked; record any mismatch.
- [ ] Original year printed in the source retained separately from project plan.
- [ ] Core prerequisite IDs and all applicable special rules compared; conflict recorded (not silently overwritten).
- [ ] Every description/topic/outcome comes from a specific original source page.
- [ ] Arabic/English mixed text preserved without encoding corruption (`?????`).
- [ ] Unavailable sections explicitly say **Not provided in source**.
- [ ] Transient lecturer and timetable details omitted from content retrieval unless specifically required and properly versioned.
- [ ] Active adapted PDF clearly labeled non-official, original source preserved, original hash recorded.
- [ ] Sections 01/08 and Core-only policy excluded from later RAG ingestion.
- [ ] Chosen source version and any uncertainties added to `RG08_WORKLOG.md`.

## 7. First example: Data Structures

Canonical ID: `0112212`; course: تراكيب البيانات / Data Structures; credits: 3; major-family required. **Project plan:** 2023/2024. **Original source:** older University syllabus labelled 2021/2022; 3 pages. Original p. 1 lists Object Oriented Programming as its prerequisite, matching Core relation `0112212 -> 0112220`. The description and resources are on p. 1, outcomes and assessment on p. 2, and weekly topics on pp. 2–3. **No prerequisite conflict.** Source content is being used provisionally for course-description Q&A; identical content across years has not been independently confirmed.

The sample project-adapted PDF is `0112212.pdf`. Save it to `data/knowledge/raw/0112212.pdf` only after local review; save the provided JSON to `data/knowledge/metadata/0112212.json`. Preserve the originally supplied document outside `raw/` if the active PDF is the adaptation.
