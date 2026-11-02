# Syllabus Knowledge Base

**Owner:** Khaled
**Project:** RegisterGuard
**Academic Program:** Artificial Intelligence — Al-Zaytoonah University of Jordan
**Status:** Knowledge directory initialized; RG-07 and RG-08 implementation pending.

## 1. Purpose

This directory is the planned data foundation for RegisterGuard's syllabus-based Retrieval-Augmented Generation (RAG) system.

The knowledge base will support students in understanding:

- Course descriptions and objectives.
- Major topics covered in each course.
- Expected learning outcomes and skills.
- Recommended background knowledge.
- Differences and connections between related courses.

The knowledge base is informational and explanatory. It must not independently determine official course registration eligibility.

## 2. Planned Knowledge Base Structure

The following directories and files are proposed for RG-08. They are not yet considered implemented.

### `raw/`

Stores original course syllabi and source documents when permitted.

Examples:
- Official syllabus PDFs.
- Course description documents.
- Approved academic reference documents.

### `processed/`

Stores normalized content extracted from approved sources.

Examples:
- Cleaned syllabus text.
- Structured course content.
- Retrieval-ready text chunks.

### `metadata/`

Stores the information required to associate knowledge with academic sources.

Examples:
- Course ID.
- Course title.
- Source document.
- Academic year or source version.
- Relevant document pages or sections.
- Review and processing status.

### Retrieval Index

A vector index or another retrieval structure may be introduced during implementation.

Generated indexes and embeddings should follow project storage and version-control policies, rather than being committed automatically.

## 3. Relationship With the Academic Plan

The knowledge base must use real course IDs from:

`data/plan/courses.csv`

Course matching and syllabus retrieval must not create unofficial course identifiers.

The system may reference the academic catalog to identify and describe courses, but verified prerequisite and eligibility decisions belong to the deterministic Core.

## 4. RG-07 — Course Matcher

RG-07 will provide a course identification and normalization layer.

Planned capabilities:

- Match official course IDs.
- Recognize official Arabic and English course names.
- Support reviewed aliases and common abbreviations.
- Detect ambiguous course references.
- Return canonical course identifiers for downstream components.

The matcher must not guess a course when the available evidence is insufficient.

## 5. RG-08 — Syllabus-Based RAG

RG-08 will provide syllabus-grounded explanations.

Planned workflow:

1. Collect reviewed syllabus documents.
2. Extract and clean document content.
3. Associate content with canonical course IDs.
4. Create retrieval-ready chunks.
5. Build a suitable retrieval index.
6. Retrieve relevant syllabus passages for student questions.
7. Generate grounded explanations with source references.

The specific implementation framework and storage technology will be selected after reviewing the latest team architecture and shared contracts.

## 6. Source and Quality Requirements

Every knowledge item must remain traceable to its original source.

The system must:

- Preserve source and version metadata.
- Avoid unsupported or invented academic claims.
- Distinguish official source information from generated explanations.
- Handle missing and ambiguous sources explicitly.
- Respect document licensing, privacy, and repository storage policies.
- Avoid treating newer syllabus information as automatic evidence of changed academic prerequisites.

## 7. Separation of Responsibilities

| Component | Responsibility |
|---|---|
| `data/plan/` | Verified academic plan and structured rules |
| `data/knowledge/` | Syllabus knowledge and supporting source data |
| `src/knowledge/` | Course matching and RAG processing code |
| Deterministic Core | Eligibility decisions |
| Agent Workflow | Orchestration and response presentation |

## 8. Current Implementation Status

The knowledge directory and its documentation have been initialized.

The following remain pending:

- RG-07 Course Matcher.
- RG-08 Syllabus collection and processing.
- Retrieval pipeline and indexing.
- RAG integration and evaluation.
- Integration with the team's current Agent Workflow.

No production-ready RAG system or complete syllabus knowledge base is claimed at this stage.