# RegisterGuard — RG-08 Syllabus RAG Roadmap

**Prepared:** 2026-11-12
**Owner:** Khaled
**Working branch:** `feat/khaled-syllabus-rag`
**Canonical academic plan:** AI Specialization 2023/2024 (`data/plan/plan_metadata.json`, `data/plan/courses.csv`)
**Scope:** Course-content questions from Arabic/English syllabus and course-description documents, with verifiable sources.
**Status:** Design proposal; implementation **NOT STARTED**. This document is not committed to the GitHub repository.

## 1. Ground rules and boundaries

- **Never modify `data/plan/**` as part of RG-08.** Treat the 2023/2024 plan, canonical seven-character IDs, and prerequisites as read-only authority. Report any discrepancy for separate review.
- The deterministic Core alone decides registration eligibility. RAG provides **content evidence**, never eligibility decisions.
- Entirely local and free of paid API calls/subscriptions. Model downloads require internet once; hardware, time, and electricity are not literally free.
- Preserve original PDFs unedited. Avoid committing raw PDFs until permission, copyright and size are reviewed; generated indexes and model caches should not be committed.
- Every evidence passage should carry canonical course ID, document ID, true syllabus year, section, PDF page, source file, origin, and review status.
- Missing evidence must produce an explicit no-supported-answer response. Do not cite generated model text as an official syllabus.
- Do not edit Ammar-owned `src/core/**`, `src/contracts.py`, or root configuration, nor Abdullah-owned `src/agent/**`, without coordinating ownership.

## 2. Different syllabus years: content-first, provenance-preserving

**Working assumption:** A syllabus or course description from 2021/2022, 2023/2024, 2026, or another year may be **reused for content** when its course identity and relevant topics match the selected canonical course. A different printed year **alone** is not a reason to reject it. This assumption is **not proof** that every historical syllabus is identical.

1. Look up the course in the canonical 2023/2024 `courses.csv` using ID, exact official name, or a reviewed alias.
2. Extract and retain the **original** course code, plan/year text, document title, PDF filename, and page numbers.
3. Compare syllabus title, course ID (when provided), subject/topic summary, and any already-reviewed content. Resolve mismatches manually. Never silently remap unknown course codes.
4. Mark content `approved_for_content` only after checking its fit; otherwise `needs_review`. Keep `source_year` separate from `canonical_plan_year`.
5. If editions disagree, retain both version records and answer with an explicit version, or prefer a verified source chosen by a documented rule. Do not splice contradictory statements without disclosure.
6. Prerequisite/credit/approval differences in syllabi are recorded as **source discrepancies only**. They do not alter Core rules or the canonical plan.

### Example mapping

```json
{
  "course_id": "0112212",
  "canonical_plan_year": "2023/2024",
  "course_name_ar": "تراكيب البيانات",
  "syllabus_course_id": "0112212",
  "syllabus_plan_year_as_printed": "2022/2021",
  "source_file": "0112212.pdf",
  "source_type": "university_syllabus",
  "content_review_status": "needs_review",
  "allowed_usage": "course_content_only"
}
```

Note: `0112220` is Object Oriented Programming, a prerequisite of `0112212` Data Structures; **do not** use `0112220.pdf` for Data Structures.

## 3. Canonical prerequisites versus syllabus prerequisites — mandatory audit

**Core authority is the project-approved 2023/2024 plan**, specifically the reviewed relationships in `data/plan/prerequisites.csv` (37 course-to-course edges) and all applicable non-edge academic conditions in `data/plan/academic_rules.json` / the deterministic Core. **These are read-only for RG-08.** A syllabus from any year is **never** allowed to add, remove, or overwrite an eligibility rule. A prerequisite mentioned in an older PDF is a *source claim*, not an authorization to update the 37 edges.

For **every** incoming syllabus or course-description file:

1. Resolve the intended canonical **seven-digit** course ID against `data/plan/courses.csv` and reviewed `course_aliases.csv`; preserve both the canonical ID and the *original printed ID*, and require manual review if title/ID mismatch.
2. Extract the `Prerequisite`, `المتطلب السابق`, or equivalent section *as printed*, including page number. If absent, record `not_stated_in_source`, **not** `no_prerequisites`.
3. Compare the PDF's prerequisite claim with **only that course's applicable** reviewed edge(s) in `data/plan/prerequisites.csv`. Check relevant separate Core conditions as well; the 37 edges do not encode every special rule.
4. Record one of `matches`, `conflicts`, `not_stated`, or `needs_review` with `source_file`, original printed text/page, canonical edge(s), reviewer and decision. Never infer a new edge from an unmatched syllabus.
5. **Do not alter the original academic PDF**, forge a university-approved revision, or silently rewrite its year, code, or prerequisite. When a mismatch exists, create a **separate, explicitly unofficial `RegisterGuard 2023/2024 alignment note`** (Markdown, or an annotated derivative PDF clearly labeled as a project adaptation if requested). The alignment note shows the source claim, the project's canonical rule, and the distinction. Keep both files and cite the actual source accurately.
6. Index only content-relevant sections (course overview, topics, outcomes, weekly material, etc.) as syllabus evidence. Exclude or separately label syllabus prerequisite/eligibility statements so the Agent cannot turn those into competing registration advice.
7. When course identity/content cannot be verified, set `needs_review` and do not expose that document as approved RAG evidence. A different year alone is **not** a blocker, but also does not prove identical content.

**Example — Data Structures:** canonical `0112212` has prerequisite `0112220` (Object Oriented Programming); `0112220` is **not** the ID of Data Structures. The existing 2022/2021-style syllabus sample prints the compatible prerequisite, so no alignment correction is needed for that claim. Retain its printed year, and map its content to the canonical course only after document review.

## 4. Missing syllabus policy

Priority: (1) university syllabus PDF, (2) official university course-description page/document with retained URL and date, (3) reviewed external academic reference where appropriate, clearly labeled as non-official. If nothing reliable is available, report **no verified syllabus content**.

AI can draft an **illustrative** description or topic outline for human review, but its origin is `ai_generated_draft`, it is never labeled a university syllabus, and it **must not** enter the official, citation-backed RAG index. If a responsible reviewer approves it, it may be used in a separately labeled supplementary content tier, with reviewer, date, and provenance; it remains non-official.

### Single-active-PDF policy

- Keep only one reviewed active PDF per canonical course in `data/knowledge/raw/`.
- Use `data/knowledge/processed/extracted/` for extracted text.
- Use `data/knowledge/processed/chunks/` for retrieval chunks.
- Record original source year, original ID, and canonical 2023/2024 ID in metadata.
- Preserve original university documents unmodified.
- If an adapted PDF is used, label it clearly as a RegisterGuard project adaptation.
- Preserve its original source separately outside the active RAG corpus.
- Do not index duplicate source/adapted PDFs as independent evidence.
- RAG handles course content only. Core owns prerequisites and eligibility.

## 5. Proposed folder layout

```text
data/
  plan/                         # READ ONLY: 2023/2024 canonical authority
  knowledge/
    README.md
    RG08_ROADMAP.md
    RG08_WORKLOG.md
    RG08_TEAM_HANDOFF.md        # written at delivery
    raw/                        # one active reviewed PDF per course
    metadata/
      syllabus_manifest.csv     # one row per source file, with review status
      source_discrepancies.csv  # prerequisite and identity/version conflicts
      alignment_reviews/         # syllabus-to-plan review notes
    processed/
      extracted/               # extracted PDF text
      chunks/                  # retrieval-ready chunks
    index/                      # generated local retrieval index; normally gitignored
    evaluation/                 # synthetic queries, expected sources, measured outputs
src/
  knowledge/
    course_matcher.py           # existing RG-07: do not break
    syllabus_loader.py
    syllabus_parser.py
    syllabus_chunks.py
    syllabus_index.py
    syllabus_retriever.py
    syllabus_service.py         # stable callable API to Abdullah's agent
    syllabus_models.py
    # Tests in tests/ as agreed with the team
```

Names are a proposed architecture, not a claim that files already exist.

## 6. Local, no-API architecture

```text
reviewed PDF / official course description
    -> manifest + file hash + course ID validation
    -> per-page text / table extraction (pdfplumber, optional pypdf)
    -> Tesseract ara+eng OCR fallback ONLY for scanned/broken pages
    -> Arabic/English Unicode normalization + section-aware extraction
    -> token-aware chunks (start baseline: ~250-400 tokens with modest overlap)
    -> multilingual embedding (baseline: intfloat/multilingual-e5-base)
    -> NumPy cosine index + language-aware BM25 lexical index
    -> course ID filter first, then retrieval, reciprocal-rank fusion (RRF)
    -> optional reranker IF evaluation proves measurable gain
    -> supported passages with [course ID, filename, source version, page]
    -> Ollama qwen3:4b: short grounded answer with citations
    -> post-generation citation verification; no-evidence refusal
```

**Why these choices:** For a pilot of 61 catalog entries, a local NumPy index can be simpler than deploying a vector database; the real size criterion is the number of extracted chunks. Hybrid search balances cross-language semantics and exact technical terms/course codes. `multilingual-e5-base` limits text inputs to 512 tokens and needs `query:`/`passage:` prefixes, so use model-tokenizer-aware chunks and benchmark it. `BAAI/bge-m3` is an optional heavier alternative (1024-D, up to 8192 tokens), only after local speed/relevance tests. `qwen3:4b` is already installed in the user's Ollama environment; benchmark response latency, memory, and evidence faithfulness rather than assuming success. All tools use free local processing, subject to applicable licenses.

## 7. Work phases and acceptance gates

### RG08-00 — Baseline and scope (NOT STARTED)
- Refresh `git status`, `git fetch`, branch diff, project ownership/contract assumptions, and exact existing test count.
- Confirm no changes to `data/plan/`; agree any root dependency edits with Ammar.
- **Gate:** clean branch and written scope/risks. No automatic Git commit/push/PR/merge.

### RG08-01 — Source collection and corpus audit (NOT STARTED)
- Collect original PDFs/course descriptions for up to 61 catalog entries; missing sources are expected and tracked.
- Classify each file: text PDF / scan / mixed Arabic-English; determine title, source year, real course ID, and page count.
- Record checksum, provenance, permissions, version, review status and coverage in `syllabus_manifest.csv`.
- Per-source prerequisite audit against all relevant canonical edges and special rules, with `source_discrepancies.csv` entries and labeled alignment notes as needed.
- **Gate:** no unreviewed mapping silently enters the retrieval corpus.

### RG08-02 — Parsing, OCR and quality control (NOT STARTED)
- Parse by page; handle multi-column/tabular syllabi and Arabic RTL issues.
- OCR only where extracted text is absent/garbled; manually sample output against the original PDF.
- Preserve page and section lineage; skip personally identifying/instructor-contact details unless relevant and authorized.
- **Gate:** accurate extraction of representative Arabic, English, mixed and scanned samples.

### RG08-03 — Chunking and indexing (NOT STARTED)
- Chunk by syllabus sections: description, objectives, learning outcomes, topics by week, assessment.
- Persist source metadata on every chunk; support incremental updates by file hash.
- Build local dense/lexical indexes, filter to reviewed sources and canonical course ID.
- **Gate:** known sample question consistently retrieves the expected correct page.

### RG08-04 — Retrieval experiments (NOT STARTED)
- Evaluate BM25 alone, dense alone and RRF hybrid on the **same** labeled questions.
- Include Arabic question → English syllabus, English question → Arabic syllabus, ambiguous names, out-of-scope queries, and missing source cases.
- Tune chunking and top-k based on Hit@3, Recall@5, MRR and latency. Add reranker only if justified.
- **Gate:** logged scores, known failure cases, selected architecture based on results.

### RG08-05 — Grounded answer layer (NOT STARTED)
- Use existing Ollama `qwen3:4b`, with concise retrieved passages only and strict source-only answer prompt.
- Verify each citation ID maps to a retrieved chunk and real page; reject unsupported invented citations.
- Offer no-supported-evidence fallback, including if no syllabus exists.
- **Gate:** human-reviewed examples accurately reflect source and page; refusal works.

### RG08-06 — Stable API and agent handoff (NOT STARTED)
- Export read-only service functions, e.g. `retrieve_syllabus(course_id, question, top_k=5)`.
- Return typed results (`status`, `course_id`, `answer`, `evidence`, `source_versions`); document errors and timeouts.
- Provide Abdullah with API/tests; Abdullah integrates inside `src/agent/**`, not Khaled.
- **Gate:** synthetic integration tests and no change in Core decisions.

### RG08-07 — Final evaluation, docs, and delivery (NOT STARTED)
- Run focused/full pytest, compileall, Git diff checks, model-quality evaluation, and a small live local demo.
- Record exact test counts, execution environment, corpus coverage and limitations; no fabricated PASS labels.
- Finalize `RG08_WORKLOG.md`, `RG08_TEAM_HANDOFF.md`, update knowledge READMEs with evidence.
- Check copyright/privacy and generated index exclusion before pushing.
- **Gate:** reviewed PR to `integration/Ammar` only when Khaled chooses to submit and Ammar approves merge.

## 8. Recommended metrics (targets are provisional)

- Collection coverage: count official/reviewed source-backed courses out of 61; missing != failure, but list gaps.
- Identity correctness: 100% of indexed documents mapped to a reviewed canonical course ID.
- Citation validity: 100% of answer citations should resolve to a real indexed page (a strict software test, not a guarantee of semantic truth).
- Retrieval: measure Hit@3, Recall@5, MRR for cross-language and same-language sets. Select benchmarks and realistic targets **after** labeling the sample.
- Generation: check supported/unsupported statements and abstention on missing sources; record failure examples.
- Runtime: record CPU/GPU mode, peak RAM/VRAM and per-question latency on the actual laptop.

## 9. Team ownership / communication

- **Khaled:** source mapping, `data/knowledge/**`, `src/knowledge/**`, RG-08 tests, worklog and delivery materials.
- **Abdullah:** Agent workflow integration after Khaled delivers a stable service contract.
- **Ammar:** shared contracts, root dependency approvals, Core safety, PR review and merging to integration.
- **Mohammad/UI team:** display evidence/source links later once UI ownership is agreed.

## 10. Notes / verified baseline

As checked in connected GitHub on **2026-11-12**, `feat/khaled-syllabus-rag` is ahead of `integration/Ammar` by one commit, containing only the `.gitkeep` directory structure files. No RG-08 implementation is in the branch. Existing root `requirements.txt` has no RAG dependencies yet. Do **not** interpret this as a new local test run.

## 11. Technical references (for evaluation, not endorsement)

- `intfloat/multilingual-e5-base` model card: https://huggingface.co/intfloat/multilingual-e5-base
- `BAAI/bge-m3` model card: https://huggingface.co/BAAI/bge-m3
- pdfplumber documentation: https://github.com/jsvine/pdfplumber
- pypdf text extraction and OCR limitations: https://github.com/py-pdf/pypdf/blob/main/docs/user/extract-text.md
- Ollama Qwen3: https://ollama.com/library/qwen3
