# RegisterGuard — RG-08 Worklog

**Owner:** Khaled
**Branch:** `feat/khaled-syllabus-rag`
**Canonical plan:** `2023/2024`
**Last updated:** 2026-11-12
**Status:** Documentation baseline only; no RAG implementation yet.

## Development and decision log

### 2026-11-12 — Architecture and version policy proposal

- Reviewed the connected GitHub branch and existing `src/knowledge` and `data/knowledge` READMEs.
- Reconfirmed that `data/plan/**` remains read-only for RG-08 and the Core alone makes eligibility decisions.
- Proposed local multilingual hybrid retrieval (multilingual embeddings + BM25), source/page citations, and Ollama Qwen3 4B for optional grounded generation.
- Agreed **content-first syllabus reuse** across plan-year labels, with original syllabus year/ID preserved in metadata and content review required for any mismatch. Did **not** assert different versions are factually identical.
- Explicitly separated university/official source content from AI-generated draft material. Drafts cannot be cited as university syllabi.
- Prepared `RG08_ROADMAP.md` and this worklog **outside the repository**; neither was committed or pushed.

### 2026-11-12 — Mandatory syllabus prerequisite audit and derivative policy

- Confirmed each incoming source needs identity and prerequisite review against **the specific course's canonical 2023/2024 edge(s)** among 37 verified relations; also check independent Core special conditions when relevant.
- Explicitly **do not modify** original syllabus PDFs, `data/plan/**`, or Core/Agent eligibility logic.
- For differences, create a separately labeled **unofficial RegisterGuard alignment note** (or clearly marked derived PDF upon request), and document both source claim and canonical rule with page/source references.
- Missing prerequisite text in a syllabus means `not_stated`, never a verified absence of prerequisites; cross-year matching is content-only, not academic policy equivalence.
- This updates the planning documents only. No corpus ingestion, validation run, commit, push, PR, or merge has been performed.

### 2026-11-12 ? Single active syllabus PDF policy

- Approved one active PDF per course inside `raw/`.
- Extracted text goes into `processed/extracted/`.
- Retrieval chunks go into `processed/chunks/`.
- Syllabus alignment reviews go into `metadata/alignment_reviews/`.
- Original university documents remain unmodified and preserved.
- Any project adaptation must be labeled as unofficial.
- RAG remains limited to course-content questions.
- Canonical 2023/2024 academic rules remain unchanged.

## Task tracker

| Task | Status | Evidence or blocker |
|---|---|---|
| RG08-00 baseline and scope | Design proposed | Full local baseline run pending |
| RG08-01 collect/source audit | Pending | Awaiting syllabus PDFs and review |
| RG08-02 extraction/OCR | Pending | No implementation |
| RG08-03 chunks/index | Pending | No implementation |
| RG08-04 retrieval eval | Pending | No evaluation set |
| RG08-05 grounded answers | Pending | No implementation |
| RG08-06 Agent contract | Pending | Coordinate with Abdullah |
| RG08-07 final handoff/PR | Pending | Depends on completion |

## Log template for each future work session

```text
DATE:
TASK ID:
BRANCH / BASE COMMIT:
SOURCES INPUT:
FILES CREATED / CHANGED:
DESIGN DECISION / WHY:
SOURCE MAPPING / REVIEW:
TEST COMMANDS AND REAL RESULTS:
KNOWN FAILURES / LIMITATIONS:
IMPACT ON AMMAR / ABDULLAH:
GIT ACTIONS (commit/push/PR):
NEXT STEP:
```
