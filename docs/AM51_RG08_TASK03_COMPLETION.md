# AM-51 Task 03 — RG08 Source Verification and Display

- **Date:** 2026-12-12
- **Runtime note:** Historical pre-AM-81 record. Ollama/DeepSeek observations below are not current setup or fallback instructions; the production LLM is GPT-6 Luna through OpenAI Responses. See [the current migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md).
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

## 2026-12-13 · PR #25 review remediation

The feature branch incorporates integration commit `0760c613980e5630f09512e5d9f2cd58221e7d94` (PRs #24, #26, #27 and #28). The roadmap matches that integration commit. This handoff tracks Khaled's changes.

| GitHub finding | Root cause and disposition | Verification or owner |
| --- | --- | --- |
| [Malformed claims](https://github.com/loplop05/Register-Guard/pull/25#discussion_r4900653047) | Fixed. Reproduced `AttributeError` with `[None]`. Release preparation now validates the whole bundle before computing a fingerprint or checking approval. Invalid or mixed bundles return a blank draft and no citations. Valid fingerprints keep their previous canonical serialization. | `rg08_release_preparation.py` and parameterized rejection/projection tests in `test_rg08_evidence_validation.py`. |
| [Roadmap ownership](https://github.com/loplop05/Register-Guard/pull/25#discussion_r4900653050) | Fixed. The synchronization merge uses the complete integration-owned roadmap. | The file is byte-identical to the base version and absent from the PR diff. |
| [English title provenance](https://github.com/loplop05/Register-Guard/pull/25#discussion_r4900653042) | Knowledge dataset verified. The sidecar and review matrix agree on all 61 canonical IDs, English labels and classifications. The matrix also stores Arabic titles, source identity/year, discrepancy notes and independent decision fields. Current loader and API carry only the English label. | Ammar and the UI owner must coordinate the additive projection below. The finding is open. |

For the Catalog handoff, in `src/core/catalog.py` keep the validated sidecar classification paired with the English label and attach both in the same pass. In `src/contracts.py` add optional `name_en_classification` using the existing four-value vocabulary. In `src/api/schemas.py` add the nullable enum to `CourseRecord` and populate it in `src/api/app.py:get_catalog` only when the paired label is present. Extend `frontend/src/lib/contracts.ts` and coordinate the shared name display with the UI owner. English labels should visibly identify their provenance, or fall back to Arabic when the paired classification is absent. Even `project_reviewed_label` indicates project review. Acceptance should check all 61 ID/title/classification tuples, all four classes, an invalid/missing sidecar, Arabic fallback, leading zeros, and unchanged Core eligibility. The original eight-column catalog and the previously proposed shared-file changes remain intact.

### Discrepancy decisions

Checked the current bytes with the same pin and audited metadata at the synchronized base. The local active project PDF matches the evaluated index in every row. Field names below refer to the local metadata unless prefixed with “index”.

| Course | Exact field discrepancy | Decision |
| --- | --- | --- |
| 0112110 | `pdf_sha256` and `project_adaptation.active_pdf_sha256` conflict with the active PDF. | Await owner-verified prior/replacement version and source identity. |
| 0112120 | Same two recorded hash conflicts. | Await owner-verified prior/replacement version and source identity. |
| 0112220 | Same two recorded hash conflicts. | Await owner-verified prior/replacement version and source identity. |
| 0125130 | Same two recorded hash conflicts. | Await owner-verified prior/replacement version and source identity. |
| 0125220 | Same two recorded hash conflicts. | Await owner-verified prior/replacement version and canonical course/scope decision. |
| 0142492 | Same two recorded hash conflicts. | Await owner-verified version and limited-profile scope decision. |
| 0112212 | Both active hash fields absent. | Await original version record and resolve original-course mismatch. |
| 0112313 | Both active hash fields absent. | Await original version record and resolve original-course mismatch. |
| 0142210 | Both active hash fields absent. | Await original version record and authorized section scope. |
| 0142211 | Both active hash fields absent. | Await original version record and authorized section scope. |
| 0420134 | Evaluated index `metadata_sha256` differs from normalized current metadata. Both active PDF fields match. | Await the exact evaluated metadata bytes or an approved superseding version record, with a separate candidate index if authorized. |

The existing archive and Git investigation covers each conflicting or incomplete version. The synchronized tree supplies no new source artifacts. The technical conflicts remain recorded without replacing fingerprints or substituting a newer study plan. Before and after, the audit reports 61 matching active PDFs, 486 matching active pages and texts, 133 technically accepted chunks, and 353 blocked chunks. Metadata hash status remains 51 matches, six conflicts and four incomplete records. Academic identity, section authorization and redistribution require an authorized owner decision. There are zero verified original-source page mappings.

### Owner review records and Agent handoff

Use the 61-row matrix for title decisions and the source integrity summary plus the table above for version and scope decisions. An independent reviewer should verify course identity, source year, cited page and exact excerpt, judge each claim against the full question, and record a result from an independently authored Arabic/English evaluation. The rights owner should decide excerpt display and public redistribution separately for the exact version. The release owner should record the release scope and expiry. All decisions remain pending.

The private mapping starts with an owner-assigned source ID and a reviewed row containing `course_id`, `chunk_id`, `source_id`, `index_sha256`, `active_pdf_sha256`, `source_class`, `section_id`, `active_project_page` and `excerpt`. Use `verify_source_binding` with the actual index bytes and candidate to recheck the PDF, quote and locator. Pass the resulting chunk-to-source ID to Abdullah's `source_id_by_chunk`. Attach the returned binding under `source_records[source_id]["evidence_bindings"][chunk_id]`. The display record supplies the approved title, classification, document version, section label and optional authorized HTTPS link. Page labels refer to the active project document.

For each of `academic_review`, `source_use` and `release`, collect `reviewer_id`, `decision_id`, timezone-aware `approved_at` and `expires_at`, `approved`, `index_sha256` and `source_projection_sha256`. The academic and release records also require their respective reviewer roles, the canonical `claim_bundle_sha256`, `claim_ids` and `evidence_ids`. The rights record requires `source_ids` and an explicit `public_redistribution` decision. Fingerprint the ordered allowlisted reviewer display records with `source_projection_sha256`, then record the digest only for the exact version each owner approves. Projection rejects wrong section/page/excerpt, stale or mixed bindings, changed display versions or links, and missing scoped approval. The preexisting internal-only projection remains compatible with the merged Agent fixtures. A real release must require the bound route. No production records are populated.

The S08 component expects the proposed `approved_sources` object with `status: "approved"`, course ID, all three gate booleans and 1–10 citations. It checks all citation course IDs, text, pages and links. React renders excerpts as text in Arabic RTL or English LTR. Ammar owns the shared gateway and mounting decision. The proposed request still uses `message`, `conversation_id` and an optional `course_context: {course_id}` that maps to Abdullah's ephemeral hint. The current public schema rejects that field.

### Runtime evidence

Ammar's review initially recorded bilingual `generation_unavailable` and zero evidence with a valid pin and DeepSeek configured. His [follow-up smoke](https://github.com/loplop05/Register-Guard/pull/25#issuecomment-7659951969) identified stopped Ollama. After starting it, both calls produced three pending evidence items, HTTP remained fixed `200/review`, and public `course_context` returned 422. The direct Agent hint reached KnowledgeAPI.

This synchronized worktree used Python 3.11.15, the evaluated index and selector bytes, E5 model load, and real loopback Ollama with `qwen3:4b`. Arabic yielded three pending items in 5.22 s. English first returned unavailable after 87.55 s, then two English requests yielded three pending items each in 40.12 s and 4.81 s. The initial local failure did not recur under diagnostic capture, so its cause is undetermined. Sourdough and cross-course questions returned no evidence. Both eligibility probes returned `core_only`, and the limited profile returned `profile_only`. A process-local closed loopback port produced `generation_unavailable` and zero evidence. No answers or references left the public review boundary. This work exercised local KnowledgeAPI and merged Agent tests. The successful real DeepSeek/Advisor path belongs to Ammar's separate smoke above.

To reproduce, use the runtime checklist in the [RG08 API handoff](../data/knowledge/RG08_API_HANDOFF.md). Check the index and selector first, then confirm Ollama's local model list and embedding load. Compare a supported Arabic/English query, a Core question and a limited profile. For a persistent generation failure, record HTTP status, elapsed time, completion reason and exception class from the local generator. Keep prompt, response body and evidence out of shared logs. Use the exact evaluated selector and index.

### Verification on the synchronized tree

Python 3.11 `python -m pytest -q` passed 601 tests with no failures or skips. That includes the merged Agent's real preparation and publication test modules, Core, Catalog API, Knowledge and semantic regressions. The first full run caught two incorrect test inputs that used the fixture's actual index digest as the supposed wrong digest. After correcting those inputs, the full suite passed.

Frontend `npm run test:unit` passed 69 tests. `npm run typecheck`, `npm run lint`, `npm run build`, Python compileall and pip check passed. Vite reported a nonblocking minified chunk size advisory (721.91 kB). The 61 label tuples agree across the two review artifacts and the existing Catalog integration test exercises complete coverage. The Catalog provenance projection and academic release remain open.

## 2026-12-14 · Final Knowledge acceptance

The follow-up starts at integration 730151e98d2dad8a6aeae91b61abc9ff6295bd05. PRs #25 and #29 are merged. The real Catalog pairs all 61 English labels with provenance. The backend now accepts nullable course_context, maps it to the ephemeral Agent hint, and defines an optional approved_sources schema. The live Advisor output remains gated. This supersedes the earlier pre-merge contract notes.

### Source dispositions

For all rows the active project PDF matches the evaluated index. The recorded year and identity describe the local record. All rows lack authorized original-page scope and public release approval.

| Course | Indexed items | Recorded year / original ID | Disposition and missing evidence |
|---|---:|---|---|
| 0112110 | 8 | 2021/2022 / 0112110 | Excluded. Both active hash fields conflict. Obtain the mapped syllabus, verified adaptation version and section authorization. |
| 0112120 | 9 | 2021-2020 as printed / 0112120 | Excluded. Both active hash fields conflict. Obtain the verified original and applicable adaptation version. |
| 0112220 | 8 | 2021-2020 as printed / 0112220 | Excluded. Both active hash fields conflict. Obtain the verified original and applicable adaptation version. |
| 0125130 | 6 | 2021-2022 / 0125130 | Excluded. Both active hash fields conflict. Obtain the verified syllabus and adaptation lineage. |
| 0125220 | 1 | 2024/2025 / 0133232 | Excluded. Both active hash fields conflict, and the record points to a different course. Obtain the canonical 0125220 syllabus and scope decision. |
| 0142492 | 0 | Unrecorded / unrecorded | Excluded. Both active hash fields conflict. Keep the profile-only route while the owner establishes identity, version and scope. |
| 0112212 | 7 | Unrecorded / unrecorded in primary fields | Excluded. Both active hash fields are absent and the recorded provenance conflicts with canonical identity. Obtain the original syllabus and mapping. |
| 0112313 | 8 | Unrecorded / unrecorded in primary fields | Excluded. Both active hash fields are absent and the recorded provenance conflicts with canonical identity. Obtain the original syllabus and mapping. |
| 0142210 | 13 | Unrecorded / 0142210 | Excluded. Both active hash fields are absent. Obtain the authoritative version and permitted sections. |
| 0142211 | 8 | Unrecorded / 0142211 | Excluded. Both active hash fields are absent. Obtain the authoritative version and permitted sections. |
| 0420134 | 22 | 2023/2024 / 420134 as recorded | Fingerprint fixed. The current CRLF bytes match the evaluated pin exactly and parse to the same JSON as the LF Git blob. All 22 items stay excluded on section permissions and source identity. Verify the original printed code and scope. |

The active hash fields are root pdf_sha256 and project_adaptation.active_pdf_sha256. The university's [CS assessment mapping](https://www.zuj.edu.jo/wp-content/uploads/2022/12/ENG1.pdf#page=1) corroborates the five affected computer science IDs. Its [course descriptions](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_2_638682214426868910.pdf#page=1) corroborate titles and descriptions for 0125130 and 0125220. The [2021/22 AI plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/%D8%AE%D8%B7%D8%A9-%D8%A7%D9%84%D8%B0%D9%83%D8%A7%D8%A1-2021-2022.pdf#page=3) corroborates 0142210 in a different year. The [2024/25 plan](https://service.zuj.edu.jo/cms/Uploaded_Files/Dept_Program_1_638728930705451024.pdf#page=2) corroborates 0420134 in a different year. The new references do not establish the exact adapted version or pilot scope. The [university IP instructions](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Uni_Law638737620971584661.pdf#page=190) do not provide a version-specific permission for this corpus. No owner-supplied originals or written grants were identified and no permission requests were sent.

The refreshed inventory covers 61 courses and 486 items, including 56 educational and five limited profiles. All 61 PDFs and 486 page/text associations match the evaluated index. There are 133 technically verified items across 15 courses and 353 blocked. Correcting the LF/CRLF check removed the fingerprint flag from 22 rows but produced no newly verified items because those rows have other blockers. There are zero approved public sources and zero verified original-page mappings. The audit now counts positive page reads and text matches. Source and metadata files and the evaluated pins are unchanged. A future authorized substantive version change requires separately evaluating its candidate index.

### Academic review, rights and source bindings

Run this command from the repository root. Set RG08_INDEX to the exact evaluated index and choose an existing restricted external review directory.

    python -m src.knowledge.rg08_source_verification --index $env:RG08_INDEX --out $reviewDir --private-inventory (Join-Path $reviewDir 'reviewer-inventory.json')

The export creates a 61-course reviewer matrix and a private inventory of 486 exact source/section/page/excerpt associations, including reasons for rejection. Exact evidence and private source/version fields stay outside Git. The public ID and display record maps are empty. The existing developer evaluation summary contains the historical model decisions. The reviewer can use the authorized raw development run to associate those decisions with questions and chunks. The full-corpus inventory leaves semantic decisions unassessed where it has no live judgment.

Use the existing matrix for all 61 title and translation decisions. For each academic claim record whether the entire question is supported by the exact excerpt, its course, year, current source, section and locator. Record the authorized reviewer's actual decision, role, reference ID, date, expiry and scope. Ask the rights owner to decide possession/access, internal processing, retrieval for evaluation, excerpt display, public redistribution and approved links separately for the original and adaptation version. Document the authoritative permission reference and conditions in the private file. The release owner must issue a separate scoped decision. No completed decisions are claimed. Use the three existing approval shapes documented above.

An owner-supplied mapping row must pass verify_source_binding before it populates source_id_by_chunk and source_records[source_id].evidence_bindings. Use current exact version scopes and the existing claim and display fingerprints. Require project_citations(..., require_bound=True) at any future release boundary. The merged Agent projection remains internal preparation. Missing, stale or invalid bindings, approval, titles or URLs must yield zero approved citations. The current public API emits no released academic sources.

### Reviewer-controlled held-out evaluation

An independent reviewer supplies and freezes two external JSON lists before generation. Case rows contain id, category, course_id, language and question. Cover every category listed in CATEGORIES in rg08_heldout.py, with supported cases in Arabic and English. The separate key uses id, status (evidence_review_pending, no_supported_evidence, profile_only, or core_only), support_rubric, and locator_rubric. The rubrics describe the facts and exact source/locator criteria the reviewer expects before seeing results. Freeze the exact file bytes and enter review_record, cases_sha256 and key_sha256 in a reviewer-held manifest. The model run receives the cases and manifest only. The reviewer independently verifies authorship and custody.

    python -m src.knowledge.rg08_heldout run --freeze $freeze --cases $cases --index $env:RG08_INDEX --out $privateRun
    python -m src.knowledge.rg08_heldout score --freeze $freeze --cases $cases --key $key --results $privateRun --judgments $judgments --out $privateScore

Each judgment has id, support (supported, partial, unsupported, uncertain, or no_candidate), and locator (correct, incorrect, or no_candidate). Judge the whole answer request and all cited items against the actual source. Score reports bilingual coverage, expected statuses, candidates, technical and model outcomes, human support, locator accuracy, unexpected evidence acceptance, and boundary failures. Use fresh output paths and keep outputs private. Workflow tests are synthetic. An independently controlled dataset and human scoring are pending.

### Runtime and joint test checklist

Check Python 3.11, pip check, ollama list, and both exact SHA checks in the [RG08 handoff](../data/knowledge/RG08_API_HANDOFF.md). At that time, the loopback Ollama qwen3:4b and intfloat/multilingual-e5-small. The evaluated index and selector hashes verified. The English and Arabic academic calls for 0114150 each gave three pending items, with all six technically verified. One per language was supported_candidate by the model. Both answers remained blank. Missing academic, rights and release approvals disabled preparation. A live 0112110 call produced three candidates, all rejected technically. Unknown, malformed, out-of-scope, cross-course, cross-domain, limited-profile, both eligibility languages and mixed-registration cases returned their safe outcomes. Invalid and missing indexes returned invalid_index and no_index. A closed loopback port returned generation_unavailable and zero evidence. English cold load took 88.25 seconds and Arabic took 6.42 seconds. The prior transient English failure did not recur. Ammar previously confirmed that stopped Ollama caused his separate failure.

The tested environment uses Python 3.11, sentence-transformers 6.3.0, protobuf 7.36.2, pytest 8.4.2 and Pillow 13.0.0. Pip found no broken requirements. Shared environment conflicts are a separate Ammar check. There is no configured DeepSeek credential in this worktree or process.

Run the merged automation with:

    python -m pytest -q tests/test_agent_knowledge_graph.py tests/test_agent_am51_grounded_review.py tests/test_web_api.py
    python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000

For the authorized joint session POST to /api/v1/advisor/message with message, optional conversation_id and optional course_context: {"course_id":"0114150"}. Capture status, response kind and permitted field names. Keep raw model and evidence output private.

| Scenarios | Expected behavior |
|---|---|
| 1–2. Explicit Arabic/English academic request for 0114150 | Course resolves, supported candidates remain private, public review. |
| 3–4. Arabic/English “What topics does this course cover?” with 0114150 selected | Same result through per-turn context. |
| 5–6. Omit context or send null | No selected hint; explicit references resolve, ungrounded references clarify. |
| 7–8. Context ID 9999999 or 114150 | Clarification before retrieval. |
| 9–11. Conflicting explicit and deictic refs, multi-course, ambiguous | Clarify ambiguous/conflicting references. Standalone explicit references follow ordinary resolution. |
| 12–14. New conversation, follow-up using returned ID, omit selected hint | New ID starts clean and prior hint cannot drive a later standalone request. |
| 15–17. Arabic, English and mixed eligibility | Deterministic Core owns eligibility; Knowledge provides no policy answer. |
| 18–20. Unsupported content, unapproved source, unavailable runtime | Safe review/fallback without a draft or sources. |
| 21–22. Test-only stale scope, wrong source version, invalid locator or link | Fully rejected projection. |
| 23–24. Inspect the public reply on all academic paths | Existing review/unavailable behavior with no draft, private evidence, citation or diagnostic leakage. |

Ammar leads the joint live API/browser test and shared gateway and environment coordination. Abdullah owns DeepSeek and bilingual graph/context verification. Khaled will revalidate newly supplied authoritative versions or reviewer records. The independent reviewer, rights holder and release owner retain their respective decisions. No After-MVP work is included.

### Final verification

Python 3.11 full pytest: 613 passed, zero failures and skips. Frontend: 69 passed. Typecheck, lint, production build, compileall, pip check and Git diff checks passed. Vite reported the existing 721.91 kB bundle advisory. The real Catalog returned HTTP 200 with all 61 label/provenance pairs, and the Advisor returned HTTP 503 with only its safe detail field while DeepSeek was missing and Knowledge integrity was verified. The merged automated Agent and contract tests passed. The authorized positive live graph/API and browser test is still pending.

The follow-up is ready for Ammar's internal engineering review. MVP Knowledge can use the safe internal review path with the documented source exclusions. Academic publication and final MVP closure require the owner decisions and joint checks above.
