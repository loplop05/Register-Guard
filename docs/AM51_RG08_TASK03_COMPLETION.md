# AM-51 Task 03 — RG08 Source Verification and Display

- **Date:** 2026-12-12
- **Branch:** `feat/khaled-mvp-knowledge-integration`
- **Pull request:** [#25](https://github.com/loplop05/Register-Guard/pull/25), draft, targets `integration/Ammar`
**Release state:** student-facing RG08 answers and citations remain disabled.

This work completes the technical preparation owned by Khaled. It does not claim that university sources, English titles, semantic answers, or public source use have independent academic approval. The answer and citation preparation modules are not connected to the Agent, Advisor API, or S08 gateway.

## Completion status

| AM-51 task | Status | Result |
| --- | --- | --- |
| A — English course-name source review | **IMPLEMENTED BUT EXTERNAL VALIDATION PENDING** | 61/61 labels have a reviewer row with Arabic title, English title, provenance class, source identity/year, discrepancy status, and blank independent decision fields. |
| B — Source integrity verification | **IMPLEMENTED AND VERIFIED** | A read-only workflow checked all 61 profiles and 486 chunks against the exact pinned index and local active PDFs; each item is classified with explicit blockers. |
| C — Citation and evidence validation | **IMPLEMENTED AND VERIFIED** | A reusable Knowledge validator checks course, chunk, current file/hash, page, exact page text, section scope, source identity, and every supplied citation field. |
| D — Claim-level semantic validation | **IMPLEMENTED BUT EXTERNAL VALIDATION PENDING** | A closed-schema, fail-uncertain assessor now follows technical validation. It is automated model output, not independent review. |
| E — Grounded answer preparation | **IMPLEMENTED BUT EXTERNAL VALIDATION PENDING** | Claim assembly requires current, evidence-bound academic, source-use, and release records. It returns no draft when any record is absent and always remains non-student-facing. |
| F — Citation projection preparation | **IMPLEMENTED BUT EXTERNAL VALIDATION PENDING** | An allowlisted projection is tested, rejects missing/stale records and unsafe links, and omits internal paths, scores, hashes, prompts, and debug fields. No shared API contract was changed. |
| G — S08 source display preparation | **IMPLEMENTED BUT EXTERNAL VALIDATION PENDING** | An isolated, accessible source-card component is tested but is not mounted in the live Advisor. |
| H — Expanded real RAG evaluation | **IMPLEMENTED AND VERIFIED** | A fresh 133-case Arabic/English evaluation ran against the pinned index, local Qwen model, and multilingual embedding model. See the generated summary below. |
| I — Academic review package | **IMPLEMENTED AND VERIFIED** | The 61-course review matrix, source-integrity summary, and this reviewer guide are ready. Human decisions remain blank. |

**Task 03 disposition:** source verification, validation, and disconnected S08 display preparation are implemented. The complete student journey is not accepted: evidence and source-use review remain open, and Abdullah/Ammar have not supplied an approved shared citation contract.

## English-title review

The existing English sidecar and API implementation are preserved. The original eight-column `courses.csv` is unchanged. The 61 current labels classify as:

| Classification | Courses |
| --- | ---: |
| Project-reviewed label | 29 |
| Project translation | 21 |
| Project descriptor | 6 |
| Source English title with university authorship unverified | 5 |

The review matrix is [am51_english_title_review_matrix.csv](../data/knowledge/review/am51_english_title_review_matrix.csv). It records the independent title decision, reviewer name, date, and notes as blank. It does not promote a project translation to an official English title.

The official [Al-Zaytoonah AI study plan for 2024/2025, page 2](https://service.zuj.edu.jo/cms/Uploaded_Files/Dept_Program_1_638728930705451024.pdf#page=2) directly lists 16 general-education course IDs also present in the catalog. Fifteen Arabic titles match the project catalog exactly; `0420142` has an Arabic orthographic variant. IDs `0420001` and `0420002` are not listed as courses in that plan. The technical course IDs and plan version differ from this project’s 2023/2024 catalog, so the newer plan was not substituted. Its Arabic labels do not authenticate English wording.

## Source-integrity results

The pinned index remained unchanged at SHA-256 `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`. Structural checks found 61 profiles, 56 educational profiles, five limited profiles, and 486 unique course-isolated chunks. The local active PDF bytes and page counts match the pinned index for all 61 profiles. Every chunk has a valid physical active-PDF page locator, and all 486 full chunk texts were found on their cited active pages after Unicode/whitespace normalization. The index marks all 486 locators as active project-PDF pages; none is verified as an original-source page, and none is labelled an official university document.

Comparison with current source metadata is stricter:

- 51 active PDFs match the recorded active hash; six have a recorded hash conflict: `0112110`, `0112120`, `0112220`, `0125130`, `0125220`, `0142492`.
- Four legacy records lack a usable active hash: `0112212`, `0112313`, `0142210`, `0142211`.
- 29 courses lack independently established source-to-catalog identity.
- 272 chunks belong to metadata sections that are not currently marked retrieval-allowed; 152 chunks have a scope that is not independently mappable to a canonical course syllabus.
- One course (`0420134`) has a metadata-content fingerprint different from the fingerprint recorded in the pinned index.
- No duplicate active PDF hashes, original-source hashes, or original-source filenames were found across the reviewed records.
- Only one course has a recorded project-level human content review, scoped to a local pilot. No independent academic or public release approval is claimed. Source redistribution permission remains unverified.

The ten active-hash cases were compared against the exact pinned index, active PDF archive, current metadata, repository history, and 57 local ZIP archives. The archived active PDFs match the current files, but do not match the six stale metadata hashes; the recorded old PDF hashes were not present in reachable Git PDF history. The four legacy entries have no complete source/version record. No hash was overwritten and no pinned artifact was regenerated. The exact original source artifacts and an authorized reviewer decision are still needed to reconcile these records.

The machine-readable audit is [rg08_source_integrity_summary.json](../data/knowledge/review/rg08_source_integrity_summary.json). It reports 133/486 candidate chunks as technically consistent with the current metadata and scope gates; 353 are rejected with explicit reasons. “Technically verified” does not establish semantic relevance, source authenticity, permission, or academic approval.

Reproduce the audit with Python 3.11 and the authorized local index path:

```powershell
python -m src.knowledge.rg08_source_verification --root . --index <authorized-rg08-index.json> --out data/knowledge/review
```

## Evidence and semantic safeguards

`src/knowledge/rg08_evidence_validation.py` resolves the candidate to one pinned chunk and checks the exact seven-digit course ID, metadata fingerprint, active source path/version, physical PDF page, exact page text, allowed section, content scope, source classification, source-course identity, original-source hash consistency, and all supplied locator/source fields. It marks original-source page mapping as unverified when the index says it only has an active project-PDF page. A quote or checksum never marks semantic support or release approval as complete.

`src/knowledge/rg08_semantic_validation.py` asks the local model to assess both whether a claim follows from the quote and whether it directly answers the whole question. Evidence is marked untrusted data, embedded instructions are rejected, unknown IDs or invalid output become `uncertain`, and even `supported_candidate` remains pending human approval. The model is the same Qwen model used by the existing retrieval probe, so this is not independent verification.

The actual local single-query comparison returned three baseline extractive claims in `evidence_review_pending`; their active pages and technical evidence passed. The new assessor returned one `supported_candidate` and two `uncertain` results because it returned unrecognized evidence identifiers. All human decisions stayed pending. This is a useful fail-closed result and demonstrates why model self-review cannot be treated as approval.

## Answer and citation preparation

`src/knowledge/rg08_release_preparation.py` is intentionally disconnected from public services. It requires evidence integrity, a supported-candidate semantic assessment, an independent reviewer record bound to the exact claim bundle and index, source-use authorization bound to source IDs, and a current release-owner decision. Missing, expired, wrong-scope, or stale-index approval disables the answer and emits no citations. Even a complete internal preparation returns `student_facing: false` until shared integration is approved.

The proposed allowlist contains course ID, approved source ID/title/classification/version, section, active page, reviewed excerpt, and an optional approved HTTPS link. Tests prove that paths, hashes, model scores, reasoning, prompts, and unknown fields cannot enter projected citations. No production contract or Agent behavior was changed.

The proposed handoff envelope for discussion with Abdullah and Ammar is:

```json
{
  "status": "approved",
  "course_id": "1234567",
  "release_approved": true,
  "source_use_authorized": true,
  "independent_academic_review_approved": true,
  "citations": [
    {
      "course_id": "1234567",
      "source_id": "approved-source-id",
      "source_title": "Approved display title",
      "source_classification": "approved source classification",
      "document_version": "approved version",
      "section": "approved section title",
      "page": 2,
      "excerpt": "Exact approved supporting excerpt"
    }
  ]
}
```

This is a proposal for a future shared adapter/API contract; it is not a live API response. The current S08 gateway accepts only `{ "kind", "text" }` and rejects additional fields, so this object cannot be sent through S08 until its owners approve and implement a matching Agent/API contract.

## S08 source display

`frontend/src/features/advisor/ApprovedSources.tsx` renders only an exact validated approval envelope and citations with matching seven-digit course IDs, known page numbers, bounded text, and optional HTTPS links. It provides Arabic RTL and English LTR, keyboard-visible links, responsive cards, an unavailable state, and React text rendering without unsafe HTML. It is not imported by `Advisor.tsx`, does not add a route or mock service, and does not display a live source list. The shared Agent/API contract and release approvals are external dependencies for mounting it.

## Fresh evaluation

The developer-authored dataset is [rg08_am51_fresh_cases.json](../data/knowledge/evaluation/rg08_am51_fresh_cases.json). It covers all 56 educational courses in Arabic and English, five limited profiles in both languages, unknown IDs, unsupported sourdough and pottery cases, cross-domain/cross-course and ambiguous questions, Core-only requests, mixed requests, and logistics. The authored set has 133 cases and shares no exact question text with existing checked-in RG08 evaluation sets; the runner adds three malformed-input probes, for 136 total baseline rows. Questions are developer-authored and source-conditioned; this is not a blind or independent set.

The sanitized baseline summary is [rg08_am51_evaluation_summary.json](../data/knowledge/review/rg08_am51_evaluation_summary.json); raw model/evidence output is stored only in the authorized external RG08 backup. In the 112 bilingual educational cases, English retrieval produced candidates in 50/56 cases and selected the authored target chunk in 37/56; Arabic produced candidates in 35/56 and selected the target in 24/56. Four unsupported/cross-domain controls were all safely rejected. Across all cases, 74/252 candidate excerpts passed technical checks and 178 were rejected. The 24-item semantic sample produced 23 `supported_candidate` labels and one `unsupported` label from the same local model; none is human approval. Three cases had generation unavailable. The baseline matched 15/16 expected status controls; the miss was an Arabic eligibility phrase that fell through to safe `no_supported_evidence`. A narrow Core-intent guard now routes that phrase before index/model loading; two direct Arabic regression cases pass. Candidate retrieval, target chunk selection, and model labels measure this development pipeline, not factual accuracy, independent semantic validation, or release approval.

## Remaining owners and steps

| Owner | Remaining step |
| --- | --- |
| Independent academic reviewer | Approve or reject each of the 61 English labels; inspect source identity/version and translation accuracy; review claims, scopes, excerpts, and page locators; sign an independently authored evaluation and per-claim decisions. |
| Source rights holder / release owner | Provide authoritative copies or version records for the 10 hash-incomplete cases; decide source-use and redistribution rights; record dated, scoped approval against the exact source version. |
| Khaled | Reconcile the six recorded hash mismatches, four legacy records, 40 courses with at least one disallowed indexed chunk, 19 courses with restricted/unmapped scope, and the stale `0420134` metadata fingerprint using approved source artifacts. After review, prepare a separately pinned candidate; do not rewrite the evaluated index. |
| Abdullah | Define and implement the approved Agent citation projection; run the real local LangGraph/DeepSeek smoke when the runtime owner can configure credentials. This work did not request or expose a key. |
| Ammar | Review the existing catalog sidecar/API changes and proposed citation handoff; approve any shared response contract and Advisor mapping; update the Ammar-owned roadmap after review. |

DeepSeek/LangGraph/Advisor/S08 success-path smoke is **NOT RUN** because the private runtime credential and approved citation contract are unavailable. The existing safe unavailable/review behavior remains. No merge was made. The After-MVP redesign was not started.
