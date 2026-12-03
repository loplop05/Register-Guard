# RegisterGuard — Khaled Academic Data Handoff (Phase 1)

> **Interim handoff — Data-only update, 2026-11-02.** This document is deliberately being shared **before** RG-07 Course Matcher and RG-08 Syllabus-Based RAG are implemented. Khaled will update the same handoff again when these two tasks have code, evaluation evidence, and integration APIs ready.

| Item | Value |
|---|---|
| Contributor / owner | **Khaled** — `data/plan/**`, `data/knowledge/**`, `src/knowledge/**` |
| Recipients | **Ammar** (integration lead, Core, Contracts) and **Abdullah** (Agent Workflow) |
| Source branch | `feat/khaled-data-rag` |
| Intended pull-request target | **`integration/Ammar`**, **not** `main` |
| Academic cohort | Al-Zaytoonah University of Jordan — Artificial Intelligence BSc, **2023/2024 plan** |
| Current delivery | **Five updated data files + this updated handoff**; `prerequisites.csv` unchanged |
| Status | Local data checks and selected Core integration checks **PASS**; special-rule execution and Agent end-to-end integration **PENDING** |
| Authority convention | `verified` = **accepted as a RegisterGuard project rule/data item**, not an assertion of independent university certification |

## 1. Purpose and urgent team decision

Khaled is publishing his **academic data changes now** so Ammar and Abdullah can progress without waiting for RAG implementation. The team should work in two tracks:

- **Start now:** Ammar updates shared Contracts and the deterministic Core to consume academic conditions. Abdullah coordinates the new request schema, collects student-reported inputs as needed, and prepares Agent behavior and tests.
- **Wait for Khaled's ready API:** Abdullah should **not** build a second course-name matcher, duplicate the syllabus retrieval engine, or hardcode a replacement RAG pipeline into `src/agent/**`. Khaled will deliver RG-07 and RG-08 as separate importable modules with tests and examples, then Abdullah wires them into the Agent.
- **Integration ownership:** Only Ammar merges to `integration/Ammar`; the final integration PR to `main` is Ammar's responsibility. Pushing a branch / opening a PR is **not** a merge.

The current change set describes rules and source data. JSON documentation **does not by itself enforce eligibility**.

## 2. Exactly what changed in this phase

| Repo path | Change / state | Meaning for teammates |
|---|---|---|
| `data/plan/courses.csv` | **Modified.** Preserved **61** real catalog rows, corrected the CSV header to `category`, and added `prerequisite_review_status`. | Catalog must load the seventh column; Core must interpret review status conservatively. |
| `data/plan/academic_rules.json` | **Modified.** Added project-confirmed `course_specific_registration_conditions["0420101"]` for Military Science; kept previously agreed 90-hour, approval, placement, elective, and planner policies. | Core must explicitly evaluate these rules; Agent must collect the inputs the Core needs. |
| `data/plan/plan_metadata.json` | **Modified.** Added matching Military Science rule summary / link to detailed academic rules; preserved **133-credit** plan structure. | Metadata is a summary, not executable Core logic. |
| `data/plan/README.md` | **Modified.** Documented coverage semantics, new project-confirmed rule, team responsibilities, known limitations, and scoped validation results. | Current documentation for the academic dataset. |
| `data/knowledge/README.md` | **Modified.** Defined planned syllabus collection, processing, metadata, retrieval, and RG-07 / RG-08 responsibilities. | **Documentation only**: no Course Matcher, index, or RAG service is claimed ready. |
| `data/plan/KHALED_REGISTERGUARD_HANDOFF.md` | **Updated now (this document)** for immediate interim delivery. | Source of truth for what Ammar / Abdullah should implement **now** versus **later**. |
| `data/plan/prerequisites.csv` | **Unchanged.** Contains **37** recorded prerequisite relationships. | Do not remove or replace them. They must be considered alongside special registration conditions and the 2023 prerequisite tree. |

**Only the six modified Markdown/CSV/JSON files above should be staged for this immediate data PR.** Do not include local PDF/JPG study-plan source materials or unrelated files.

### 2.1 Data size and degree structure

- **61 unique 7-digit course IDs** across eight catalog categories (seven degree requirement categories plus `remedial`). Treat IDs as **strings** to preserve leading zeros.
- **37** recorded course-to-course prerequisite relationships, no duplicate pairs or cycles in the local checks.
- **133 graduation credits**, excluding the three remedial courses. Category credit targets: university required 21, university elective 6, college required 24, major required 34, major-family required 33, supporting required 6, major elective 9.
- **9 major elective choices; maximum 3** chosen toward the 9-credit requirement. Count completed **and** newly requested elective courses together. **9 university elective choices; choose 2** toward 6 credits.
- The number 61 is the number of listed candidate course rows; it is **not** the number every student must register.

### 2.2 Provenance and review semantics

1. **Academic basis:** 2023/2024 AI plan, the supplied **2023 prerequisite tree**, and course-level fields from the supplied Student Study Plan. The student document happened to be printed for **2026/2027 semester 1**; this does **not** change the selected 2023/2024 cohort.
2. **Project-confirmed policy source:** `project_confirmed_rules` includes academic conditions personally supplied and accepted by Khaled. **Do not require official-university proof to classify these specific rules as project `verified`.** The app remains advisory, not a university system.
3. **`review_status` (course row):** Review of catalog identity/attributes; it is not a student's enrollment decision.
4. **`prerequisite_review_status` (course row):** Review of **course-to-course prerequisite coverage**, distinct from special enrollment conditions. Current counts are **37 `verified`** and **24 `needs_review`**. The 37 were assigned to courses with an explicitly recorded source-backed prerequisite relation; this **does not prove that all possible conditions for those courses are represented**.
5. **Unknown coverage:** The absence of a row in `prerequisites.csv` **must not automatically imply zero prerequisites**. Preserve `needs_review` when coverage is unresolved. In particular, Military Science and the five special-rule courses currently retain `prerequisite_review_status: needs_review` despite the separate project-confirmed rules.
6. **Prerequisite tree:** Use the 2023 tree in addition to displayed Study Plan prerequisites. Explicit AND/OR branches, any graduation-project dependencies, and claims not fully represented by the 37 CSV relations require review and modeling; **never silently invent extra edges or assume a single prerequisite row is exhaustive**.
7. Source strings such as `student_study_plan_p2|tree_2023` identify cited academic artifacts. More structured source lookup or page-resolution remains future improvement.

## 3. Project-confirmed special conditions (implement as deterministic rules)

### 3.1 Five courses: 90 completed passed hours **AND** department approval

| Course ID | Course |
|---|---|
| `0142490` | التدريب الميداني — Field Training |
| `0142491` | منهجية بناء مشروع — Project Methodology |
| `0142492` | مشروع التخرج — Graduation Project |
| `0142451` | مواضيع مختارة في الذكاء الاصطناعي (1) |
| `0142453` | مواضيع مختارة في الذكاء الاصطناعي (2) |

**Both** of the following are required: (1) **at least 90 successfully completed and passed credit hours**, and (2) **department approval**, reported by the student. **Currently enrolled courses do not contribute** to the 90-hour gate. No transcript upload, official approval letter upload, or university login is required. If approval is `no`, report that condition missing; if approval/credits are unknown, ask the student or fail closed to `needs_review` as applicable. Existing course-to-course prerequisites, if any, still apply in addition.

These are **special registration rules in JSON**, not fabricated ordinary prerequisite rows. The implementation must not mark the course `eligible` merely because it has zero recorded edges in `prerequisites.csv`.

### 3.2 Military Science: `0420101` — العلوم العسكرية

- **Project-verified condition:** the student **must register the course during their final university semester**; applies to all students under the project policy.
- Stored in `academic_rules.json` under `course_specific_registration_conditions["0420101"]`; mirrored in `plan_metadata.json`.
- Request input: `is_final_semester` or equivalent, student-reported **yes / no / unknown**.
- **No**: `ineligible` for this requested course; **unknown**: ask or return `needs_review`; **yes**: that **one condition** passes, but other applicable rules and coverage must still be checked.
- Rule `review_status: verified`, `source_ref: project_confirmed_rules`; independent university certification is **not** required under this project's agreed source policy.
- **Current limitation:** Ammar's reviewed checker does not yet enforce this condition; the current observed `needs_review` comes from incomplete prerequisite coverage, **not** execution of the final-semester gate.

### 3.3 Placement exams / exemptions

| Exam | Remedial | Following course |
|---|---|---|
| Computer | `0120001` | `0125130` |
| Arabic | `0420001` | `0420115` |
| English | `0420002` | `0420123` |

- **0–49:** take/pass relevant remedial; **50–79:** remedial waived and following course may be taken; **80–100:** remedial and following course waived and exemption can satisfy later prerequisites.
- Three remedial courses are **excluded** from the 133 graduation hours.
- Computer exam **80+**: waived following course `0125130` awards **3 degree credits toward 133** as recorded in project rules. **Do not assume** these automatically qualify as *completed-and-passed* credits for the 90-hour gate; Ammar must define credit-accounting semantics explicitly.
- The equivalent degree-credit award for Arabic/English 80+ remains **unspecified**; do not extrapolate the computer rule.
- Current registration and exemptions require explicit representation; don't treat a course being taken this semester as passed.

### 3.4 Planner and advisory boundaries

A planned **Smart Semester Planner** should suggest academically permissible courses using completed courses, eligible exemptions, student's level/target credit load, electives, and all special conditions. Run deterministic eligibility checks before suggesting. No seat availability, class times, conflict-free sections, university login, or actual registration claims. The planner is **not implemented** by this data PR.

## 4. Evidence from tests actually run on Khaled's local files

**Environment:** Windows PowerShell / Cursor, `.venv`, Python **3.11.15**, branch `feat/khaled-data-rag`; results reported in the November 2, 2026 chat. After correcting the accidental `categoryy` header to `category`, the following checks succeeded:

| Check | Observed result | Interpretation |
|---|---|---|
| `courses.csv` structural validation | **PASS** — 61 courses, 61 unique IDs, 37 `verified` coverage, 24 `needs_review` | CSV structure / status distribution, not full catalog semantics |
| `academic_rules.json` + `plan_metadata.json` parsing / key assertions | **PASS** — matching plan ID, 133 credits, 90-credit rule, 5 special course IDs, Military Science project-verified in both | Selected fields consistent; not rule execution |
| `prerequisites.csv` structural validation | **PASS** — 37 edges, zero duplicates, IDs in catalog, valid status/source fields | Referenced relations structurally consistent |
| `graphlib.TopologicalSorter` cycle test | **PASS** — no directed cycles | Does not prove missing edges/AND-OR coverage |
| `load_catalog()` from locally fetched `origin/integration/Ammar` Core, against current CSV | **PASS** — 61 loaded courses, 37 loaded prerequisite relations, 37 verified coverage | Loader accepts the new column in the tested revision |
| `check_eligibility()` from locally fetched `origin/integration/Ammar` Core, four cases | **PASS** — ML with `0142210` completed: `eligible`; without: `ineligible`; Military Science: `needs_review`; Field Training: `needs_review` | Four smoke scenarios **only**; does not execute special rules |

**Important limitations:**

- The Core checks loaded source code from the local remote-tracking `origin/integration/Ammar` via `git show` after a fetch, with Khaled's working-directory data. These are **limited isolated integration probes**, not a full installed/live Agent or UI end-to-end test.
- The `git diff --check` output observed line-ending (`LF`/`CRLF`) warnings on Windows; the supplied output was truncated, so its final exit status was **not conclusively established**. Re-run before committing.
- Previous `pytest` collection returned **zero tests**; do not claim a passing automated test suite.
- 37 coverage flags and four checker cases do **not** mean the 90-credit / Military Science rules work yet.
- No course matcher, Syllabus RAG, Arabic/English mixed-language retrieval benchmark, or Agent end-to-end test has passed in this delivery.

## 5. Confirmed integration gaps: Ammar (Core and shared Contracts)

Reviewed from `origin/integration/Ammar` (**commit `f204e66`** as fetched on 2026-11-02): `src/contracts.py`, `src/core/catalog.py` (loader tested), `src/core/checker.py` (smoke-tested), and `src/agent/workflow.py` (for calling convention).

**Current `AuditRequest`:**

```python
class AuditRequest(TypedDict):
    completed_course_ids: list[str]
    desired_course_ids: list[str]
    message: str
```

**Actions for Ammar — can start NOW:**

1. **Agree extended request contract with Abdullah**, backward-compatibly if feasible. Candidate fields (names not final): `completed_passed_credit_hours`, `department_approval`, `is_final_semester`, `placement_exam_results`, `course_exemptions`, `target_credit_hours`, and possibly student study level. Define `unknown` representation explicitly; decide whether approval needs a per-course mapping.
2. **Read and enforce `academic_rules.json`** in deterministic Core or implement an equivalent reviewed rule layer. The JSON currently documents rules; `src/core/checker.py` cannot enforce them with the present three-field request.
3. **Implement 90 passed hours + approval AND gate** for the five IDs; handle self-reported no/unknown; exclude in-progress credits. Avoid conflating awarded degree credits and completed/passed credits.
4. **Implement Military Science final-semester gate** for `0420101`, including yes/no/unknown. Confirm that the course is not returned `eligible` while prerequisite coverage or other requirements are unresolved.
5. **Preserve `fail-closed` logic**: if coverage or a required condition is unknown, never default to eligible. Distinguish no edges *verified as complete* from missing coverage. Carefully support actual multi-prerequisite AND/OR relations if introduced later.
6. Implement placement/exemption behavior, major/university elective accounting, and planner rules in scope; keep `ineligible`, `eligible`, `needs_review`, and `already_completed` contract semantics consistent.
7. Design reporting so a `CourseCheck` explains **which** condition is missing (e.g., 90 passed hours, approval, final semester, ordinary prerequisite), retaining meaningful source IDs. Resolve how project-confirmed policy source IDs are reported.
8. **Test** at least approval yes/no/unknown; 89 vs 90 passed hours; final-semester yes/no/unknown; 3 major electives + fourth request; multiple new elective requests; placement 49/50/79/80; exempted prerequisite; unknown coverage, and 2023 tree graduation-project relations. Use only synthetic student scenarios.

**Do not:** modify Khaled's knowledge module to embed eligibility logic, or treat RAG output as authoritative prerequisite decisions.

## 6. Confirmed integration gaps: Abdullah (Agent Workflow)

Reviewed from `origin/integration/Ammar`:

- `src/agent/workflow.py`: `run_advisor()` calls `load_catalog()`, `check_eligibility(completed_course_ids, desired_course_ids, courses, prerequisites)`, and `find_alternatives()`; `retrieved_evidence` currently returns `[]` with a RAG-not-connected warning. Error handling returns a fail-closed report when Core throws an exception.
- `src/agent/intake.py`: course ID normalization handles seven ASCII digits and Arabic numerals, deduplicates IDs, separates completed vs desired IDs, asks clarification, and **currently asks for an ID when only a course name was stated**. It does **not yet collect** the added special-condition fields.
- `src/agent/state.py`: `AdvisorState` includes `resolved_request`, checks, alternatives, `retrieved_evidence`, `evidence_summary`, and `warnings`. Its `messages` uses `add_messages`; **`warnings` has no reducer**, so each node updating it must preserve existing warnings.
- `src/contracts.py`: current shared request has three fields; `SearchHit` has `course_id`, `text`, `source_ref`, `score`.

**Additional WIP branch inspection:** `origin/feat/abdullah-agent` differs from Integration in `src/agent/evidence.py`, `student_advisor.py`, `state.py`, and `workflow.py`. `evidence.py` was verified to be an **empty 0-byte placeholder** on that branch. `student_advisor.py` and the changed branch workflow/state **have not yet been code-reviewed**; don't claim they are defective or fully implemented. PR #4 (`feat/abdullah-agent-pr`) has already been merged into Integration; the separate WIP branch is not automatically merged.

**Actions for Abdullah — can start NOW:**

1. Coordinate schema first with Ammar: extend Intake and `AdvisorState` as necessary to collect **only relevant** fields for the current request (90 passed hours and approval for the five courses; final-semester yes/no/unknown for Military Science; placement results if relevant; planner inputs when requested).
2. Pass new structured fields to Core **without doing eligibility logic in the Agent or overriding Core statuses**. Request student clarifications on unknown material information rather than making assumptions; no official document upload.
3. Prepare test cases and clear Arabic explanations for missing approvals, insufficient passed credits, final-semester condition, exemptions, electives, and needs-review cases.
4. Preserve and aggregate `warnings` correctly; maintain safe error and tool-call-limit handling. Keep existing ID-only intake working until RG-07 has a validated interface.
5. Review WIP `student_advisor.py` / `workflow.py` on his own branch and coordinate whether they should be kept, completed, or integrated — **not** a Khaled change.

**Actions for Abdullah — WAIT for Khaled's APIs (do not duplicate implementation):**

1. **Course-name integration:** don't implement a parallel fuzzy matcher in `intake.py` right now. When RG-07 is ready, use its documented Python API for Arabic names, reviewed English names/aliases, exact IDs, `ambiguous`, and `not_found`; ask a clarification question for ambiguous results rather than guessing.
2. **Syllabus evidence:** don't build an independent indexing/retrieval engine under `src/agent/**`. When RG-08 is ready, call Khaled's retrieval interface from an Evidence Agent node and map returned evidence to shared `SearchHit`/`AuditReport` fields as agreed.
3. Use RAG for **syllabus-grounded course-content explanations**, never to decide eligibility or override Core results. Wait for real API signatures, not guessed imports.

**Practical instruction:** Abdullah **does not need to stop all work**; he should progress on Core-input compatibility, clarifications, and tests now, while postponing only the RG-07/RG-08 wiring.

## 7. Khaled's next deliverables — not in this PR

### RG-07 — Course Matcher (`src/knowledge/**`, likely `data/plan/course_aliases.csv`)

- Match exact **7-digit Course IDs**, the official Arabic names in `courses.csv`, and **reviewed** English names / common aliases (English names must not be invented and silently treated as official).
- Arabic and English Unicode normalization; handle Arabic letter variants/diacritics, whitespace, mixed-script input, and Arabic/Western digits without destroying distinct IDs.
- Safe matching with distinguishable outcomes such as **`matched` / `ambiguous` / `not_found` / `invalid`**, plus canonical IDs and available source references. Never hallucinate a course ID.
- Support deterministic unit tests independently from LangGraph, LLM, and UI. Document how Abdullah imports and calls it; publish a stable API before final Agent wiring.
- Existing `src/knowledge/` currently contains only `__init__.py` and `README.md`; RG-07 implementation remains **pending** at this handoff.

### RG-08 — Syllabus-Based RAG (`data/knowledge/**`, `src/knowledge/**`)

- Khaled plans to collect syllabi for **the courses listed in the study plan**, as available. **Some university required / university elective syllabi may be entirely in Arabic**. Use Unicode-safe extraction, **Arabic-first / bilingual retrieval and evaluation**, and preserve right-to-left content and official course titles. Do not assume English-only data or embeddings.
- Organize approved source documents, extracted/cleaned text, page-aware chunks, a syllabus manifest, retrieval index, and traceable `course_id` / source/version/page metadata. Verify source-to-catalog identity before indexing; flag missing/ambiguous documents.
- Prefer a free/local baseline (e.g., lexical retrieval + Arabic-friendly normalization), and evaluate with real Arabic/English syllabus questions before adding optional local embeddings. Do not claim an embedding pipeline is implemented already.
- RAG answers explain course descriptions, topics, goals, outcomes, or differences between courses using **retrieved syllabus evidence**. Empty/no evidence should remain explicit, not filled by unsupported claims.
- Syllabus academic year may be newer (e.g., 2026/2027) **for course-content explanation only** when course identity matches. It **must never override 2023/2024 eligibility, prerequisite, 90-hour, or final-semester rules**.
- Do not commit private student records. Check PDF permissions/licensing, avoid committing very large/generated indexes without agreement, and track ingestion/retrieval tests and actual limitations.
- Current `data/knowledge/README.md` is a **plan, not a finished knowledge base**.

### Planned updated final handoff

When RG-07 and RG-08 are **actually implemented and tested**, Khaled will revise this same file to include:

- exact new/modified file inventory and CLI usage;
- public matcher/retrieval function signatures and example calls;
- real ingestion corpus coverage, Arabic/English limitations, evaluation cases and scores where available;
- dependency/setup instructions and safe error handling;
- reviewed integration changes required from Ammar and Abdullah;
- actual tests and unimplemented items; and
- second PR / integration instructions, as appropriate.

## 8. Safe Git / PR handoff for this DATA-ONLY phase

1. **Before commit**, confirm `git status -sb`, and inspect the exact six files to be staged. Re-run `git diff --check` and basic validation as needed. Existing modifications were not yet committed/pushed at preparation time.
2. Stage **only** these six: `data/knowledge/README.md`, `data/plan/README.md`, `data/plan/academic_rules.json`, `data/plan/courses.csv`, `data/plan/plan_metadata.json`, and `data/plan/KHALED_REGISTERGUARD_HANDOFF.md`. Leave `data/plan/prerequisites.csv` unchanged.
3. Commit on Khaled's existing branch `feat/khaled-data-rag` and push **only that feature branch**. Do not force-push, reset or merge into `main`.
4. Open a new GitHub PR with **base** `integration/Ammar` and **compare** `feat/khaled-data-rag` (PR #3 is already merged; this is a **new follow-up**, not a change to the merged PR). Check the PR Files Changed view carefully for unexpected old changes or conflicts, because the feature branch predates Integration.
5. **Ammar** reviews/merges into Integration. **Abdullah** can review the pushed branch/PR immediately, and should pull/fetch `integration/Ammar` after Ammar merges. No need for Abdullah to cherry-pick or directly edit Khaled-owned files.
6. Exclude the personal Student Study Plan PDF, student IDs/grades, exported screenshots, generated indexes, virtual environments, and unrelated teammates' files.

### Suggested PR title

`data(plan): add prerequisite coverage and project-confirmed academic rules`

### Suggested PR description

> Interim data-only handoff from Khaled. Updates 61-course catalog with prerequisite coverage (37 verified, 24 needs_review), documents Military Science final-semester project rule, preserves five 90-passed-hour + self-reported approval conditions, and updates plan/knowledge documentation and Ammar/Abdullah integration handoff. `prerequisites.csv` unchanged (37 relations). Local CSV/JSON/graph validations plus selected Core loader/checker probes passed; full Agent and special-rule enforcement pending. RG-07 matcher and RG-08 syllabus RAG will be delivered separately, including Arabic-language syllabus support. Target: `integration/Ammar`; Ammar owns merge.

## 9. Ownership, communication, and acceptance criteria

- **Khaled:** own academic course catalog, reviewed source links, data/knowledge organization, Course Matcher, and Syllabus RAG. No direct edits to `src/core/**`, `src/contracts.py`, or `src/agent/**`.
- **Ammar:** agree Contracts with Abdullah, implement deterministic rule checking and planner support, review PR and merge it into `integration/Ammar`, then run integration tests and later final PR to `main`.
- **Abdullah:** integrate request/clarification and eventually match/retrieval APIs; preserve Core-only eligibility and explain reasons. Use test fixtures not personal records.
- **This interim delivery is accepted as shared data only when the six-file PR has been reviewed and merged by Ammar.** It does not imply completion of eligibility features, Course Matcher, RAG, or the team project.

