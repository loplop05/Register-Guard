# RegisterGuard — Khaled Academic Data & Integration Handoff

**Prepared for:** Ammar (integration/core/contracts) and Abdullah (agent workflow)  
**Contributor:** Khaled — academic catalog, course-name matching, syllabus-based RAG  
**Working branch:** `feat/khaled-data-rag`  
**Planned PR target:** `integration/Ammar` (not `main`)  
**Scope date:** 2026-10-31  
**Commit delivered to feature branch:** `758d54e` (`Add academic plan data and rules`)  
**Status:** RG-01/RG-02 and RG-03 academic data committed and pushed to `feat/khaled-data-rag` and structurally validated locally; backend/agent implementation of special rules is still pending. This document is a requirements and handoff record, **not proof of implemented backend features**.

## 1. Agreed academic scope

- Institution: **Al-Zaytoonah University of Jordan**, Faculty of Science and Information Technology, **Artificial Intelligence** bachelor's specialization.
- Applicable academic reference for this project: **2023/2024 study plan** and supplied **2023 prerequisite-tree image**.
- The **Student Study Plan PDF** lists academic course codes, Arabic names, credit hours, sections, and displayed prerequisites; its print/reporting term is **2026/2027 semester 1**. This does not change the chosen 2023/2024 cohort plan.
- Student names, IDs, grades, transcript history, and personal details from the PDF must **never be included in the repository**. Extract course-level academic data only.
- The team accepts Khaled's clarified plan/academic rules as **`verified` for this project's working data**; that value is **not a claim of independent university certification**. Unknown, conflicting, or incomplete rules still require a cautious outcome.

## 2. Degree requirements and data coverage

**Graduation target: 133 credit hours**, excluding remedial-course hours.

| Code / course category | Available course rows | Required graduation credits |
|---|---:|---:|
| `university_required` — متطلبات جامعية إجبارية | 7 | 21 |
| `university_elective` — متطلبات جامعية اختيارية | 9 | 6 (choose 2) |
| `college_required` — متطلبات كلية إجبارية | 8 | 24 |
| `major_required` — متطلبات تخصص إجبارية | 12 | 34 (methodology course = 1 hour) |
| `major_family_required` — متطلبات عائلة تخصص إجبارية | 11 | 33 |
| `supporting_required` — متطلبات مساندة إجبارية | 2 | 6 |
| `major_elective` — متطلبات تخصص اختيارية | 9 | 9 (choose 3) |
| `remedial` — مواد استدراكية | 3 | 0 (outside 133) |
| **Total** | **61** | **133** |

**Important:** 61 is the number of listed course options, not the number that every student must take. The project rule is **a maximum of three completed major electives** among the nine listed options; the planner must not add an elective fourth course, including when multiple electives are requested at once.

## 3. Prepared Khaled files and current checks

- `data/plan/plan_metadata.json`: study-plan identity, category credit targets, special rules, exemptions, services, scope, and integration owner policy. **User ran `python -m json.tool ...` successfully.** It is documentation/configuration; current backend does **not** automatically enforce these rules.
- `data/plan/courses.csv`: **61 course rows**, unique IDs **61**, duplicates **0**, 8 categories. **User's local validation: PASSED**. Columns: `course_id,name_ar,credits,category,review_status,source_ref`.
- `data/plan/prerequisites.csv`: generated **37 displayed prerequisite relationships** from the student's study-plan pages and 2023 tree, with columns `course_id,required_course_id,review_status,source_ref`. **Prepared-copy checks:** 37 distinct pairs; 0 missing course IDs; 0 duplicate pairs; no dependency cycle detected. **Khaled local validation completed:** 37 relationships, no duplicate pairs, no outside-catalog IDs, `Validation: PASSED`. **Khaled also ran a local topological-sort cycle check:** 61 course nodes, 37 relations, 0 circular dependencies, `Graph Validation: PASSED`.
- Example relationship: `0112313` Algorithms requires `0112212` Data Structures. Other examples: `0142232` Machine Learning requires `0142210`; `0142321` Python 2 requires `0142220`; `0142433` Big Data requires `0142334`.
- `review_status=verified` identifies rules explicitly accepted as working project data. It is **not** a result about a student's eligibility.
- Source references currently include strings such as `student_study_plan_p2|tree_2023`. **Action pending:** agree a canonical source-reference format and/or add a `source_refs.csv` lookup; do not assume `|` is parsed by the existing core.
- **Confirmed contract/loader mismatch (Khaled local runtime test):** `Course.__annotations__` contains `prerequisite_review_status` (`True`), but `load_catalog()` does **not** provide that field for all 61 loaded courses (`False`). Since this field is not a column of the six-column `courses.csv`, **Ammar must define and implement a mapping/coverage rule in the loader or shared contract** before relying on it in the Core. Do not assume a course lacking prerequisite rows has verified zero prerequisites or lacks special rules.
- `data/plan/academic_rules.json`: proposed structured special-rule dataset (five 90-hour/approval gates, electives, placement/exemptions, planner and RAG boundaries). User ran JSON syntax check and six local cross-file consistency checks successfully: plan ID, 133-credit sum, five restricted courses/90 passed hours, three major electives, three placement exams, valid course IDs. Schema requires Ammar review before backend consumption. This file **does not execute rules**.
- **Git delivery confirmed:** the five data/handoff files were committed as `758d54e` and pushed to `feat/khaled-data-rag`. The pull request should target `integration/Ammar` for review; this is **not** a merge into `main`.

## 4. Special registration rules supplied for the project

### A. Five courses requiring passed credits + department permission

| Course ID | Course |
|---|---|
| `0142490` | التدريب الميداني — Field Training |
| `0142491` | منهجية بناء مشروع — Project Methodology |
| `0142492` | مشروع التخرج — Graduation Project |
| `0142451` | مواضيع مختارة في الذكاء الاصطناعي (1) |
| `0142453` | مواضيع مختارة في الذكاء الاصطناعي (2) |

**AND condition:** at least **90 credit hours already completed and passed**, plus **department approval**. Credits from courses only enrolled/currently taken do not count. Approval is **self-reported** by the student; the app **does not require an official approval upload, transcript, portal access, or university verification**. Ask for missing self-reported information and show missing conditions. This is an **advisory** result; the app does not grant the approval or register the course.

These are **special rules**, not fake course-to-course edges in `prerequisites.csv`.

### B. Placement exams and exemption rules

| Placement exam | Remedial code | Following course code |
|---|---|---|
| Computer | `0120001` | `0125130` مقدمة في تكنولوجيا المعلومات |
| Arabic | `0420001` | `0420115` الاتصال والتواصل باللغة العربية |
| English | `0420002` | `0420123` الاتصال والتواصل باللغة الإنجليزية |

- Scores range **0–100**. **0–49**: must take and pass the corresponding remedial course to proceed. **50–79**: remedial waived; student can take the following course. **80–100**: both remedial and following course waived; later course prerequisites are treated as satisfied by that exemption.
- Remedial courses, if actually taken, are each 3 hours but **none of their credits count toward the 133 graduation hours**.
- The **Computer following course `0125130`** waived at 80+ is awarded **3 credit hours toward the 133 hours**, according to the project requirement, and satisfies dependent prerequisites. Keep a distinct `exempted_with_credit` data representation rather than inventing an academic grade.
- **Arabic/English 80+ following-course credit treatment was not specified**; don't silently assume the same credit-award rule as computer.
- General placement-exam window described as first **3 semesters**; **computer placement in first semester**. Applicability details belong to special-rule logic, not prerequisite edges.
- Distinguish `completed`, `exempted`, and `currently_enrolled` when checking requirements and counting credits. Do not double count a credited exemption.

### C. Electives

- Major electives: **9 available**, choose/complete at most **3** for the major's 9 hours. If three already completed, do not recommend/approve a fourth as a program elective. Count completed + newly requested courses together when reviewing a request.
- University electives: **9 available**, student completes **2** (6 credit hours).

## 5. Two main student-facing services + Khaled capabilities

1. **Eligibility Checker:** validate requested courses against completed or credited-exempt prerequisites, special credit gates, elective caps, and student-stated department approval; explain missing conditions. Ammar owns deterministic decisions.
2. **Smart Semester Planner:** recommend **a set of courses**, based on completed coursework, exemptions, study level, target credit hours and all eligibility rules. The planner must call the deterministic eligibility logic before recommending. **No claims about class times, conflict-free sections, seat availability, or actual registration.** This is an agreed **new requirement**, not an already finished feature.

**Khaled ownership also includes**:
- Course ID/name matcher (`match_course`) with Arabic/English aliases (e.g., Python 1/2, ML, Big Data).
- **Syllabus-Based RAG** (`retrieve_evidence`): extract/clean/reformat supplied syllabi, index description/outcomes/topics as traced course-level excerpts, and retrieve explanations. The 2026/2027 syllabus can support **content explanations** after verifying that it describes the corresponding 2023/2024 course, but it must **not override eligibility or prerequisite policy**. LLM/RAG must **not** decide `eligible`/`ineligible`.

## 6. Integration change requests — Ammar (owner: contracts/core)

1. **Review scope increase versus earlier scaffold/roadmap.** Initial project excluded credit gates, special permissions and timetable planning; the team must agree this change before merging implementation.
2. **Extend `AuditRequest` (or agree a compatible input model)** beyond current `completed_course_ids`, `desired_course_ids`, `message` to receive self-reported passed credits or sufficient data to derive them, placement scores, exemptions with awarded credits, department approval status, completed electives, student study level, and target semester load. Keep names and defaults backward-compatible if possible; coordinate with Abdullah.
3. **Deterministic checking:** apply prerequisites, 90 already-passed-credit rule, student-stated department approval, selection limits (completed + requested), placement/exemption rules, `already_completed`, and missing-data handling. Results must explain missing requirements; absence of proof upload is not a reason to fail a self-reported approval.
4. **Catalog schema compatibility:** latest shared `Course` contains nullable `credits` and `prerequisite_review_status`; current 6-column `courses.csv` needs a documented mapping/coverage convention and potential loader changes. Distinguish a *verified zero-prerequisite course* from *unknown prerequisite coverage*.
5. **Source traceability:** choose/implement stable source IDs in a `source_refs.csv` lookup; handle the current `student_study_plan_pN|tree_2023` convention intentionally or ask Khaled to migrate.
6. **Planner contract and policy:** coordinate a deterministic suggestion/ranking interface that does not recommend ineligible courses or claim time/seat availability.
7. **Resolve credit semantics:** the 3 credits awarded for computer placement 80+ are included in 133; explicitly define whether these are counted in the **90 passed-credit gate** instead of assuming it from the degree total. Arabic/English high-score credit award also remains unspecified.
8. **Test existing synthetic scenarios and new real-plan scenarios**, without using personal student records. Report actual tests and failures; do not equate successful CSV parsing with complete eligibility support.

## 7. Integration change requests — Abdullah (owner: agent)

1. Keep his **synthetic scenarios** and IDs `99...` marked `SYNTHETIC_DO_NOT_USE_FOR_REAL_ADVISING`; do not replace the tests with personal student transcripts. Maintain **both datasets**: synthetic fixtures for isolated agent/workflow tests and Khaled's real academic course catalog for plan-based integration tests. Synthetic IDs must never be mixed with real ZUJ course IDs.
2. Receive the extended agreed `AuditRequest` and collect/clarify student statements about passed credits, approval, placement scores and exemptions. **No upload requirement.**
3. Call Ammar's deterministic checker/planner and return only its statuses and eligible suggestions; **the LLM must never independently approve a course or override `needs_review`**.
4. Explain missing course prerequisites, missing 90 passed hours, elective cap and required department permission in Arabic clearly. Indicate that approval is student-stated and the result is advisory.
5. Add synthetic tests for (a) 87 vs 90 passed hours; (b) approval yes/no/unknown; (c) 3 electives already completed; (d) two electives requested when only one slot remains; (e) placement 49/50/79/80; (f) high-score computer exemption unlocks the dependent course; (g) semester suggestions contain only checker-approved courses.
6. **Explicit SYN-DEMO-07 caution:** Abdullah's synthetic scenario treats a foundational course with *no prerequisite rows* as `eligible`. That expectation is appropriate only when the dataset independently confirms **complete prerequisite coverage and no other special conditions** for that course. It must **not** become a global rule. In the real plan, a course such as graduation project `0142492` can lack prerequisite rows yet still require 90 passed credits and student-stated department permission. The checker must apply special rules, and unknown prerequisite coverage must not be interpreted as a verified absence of requirements.
7. Integrate Khaled's course matcher and syllabus RAG as **evidence/explanation only**, not rule generation.

## 8. Ownership / delivery and next steps

- **Khaled owns:** `data/plan/**`, `data/knowledge/**`, `src/knowledge/**`. Do not directly edit Ammar's `src/contracts.py`, `src/core/**`, or Abdullah's `src/agent/**`.
- Next Khaled checks: review remaining source-ref and prerequisite-coverage conventions with Ammar, then continue course matcher and syllabus-RAG preparation in later tasks. Local JSON, structural, credit-target and DAG cycle checks have been completed.
- Next review steps: have Ammar review the prerequisite-coverage contract mismatch and special-rule contract additions; have Abdullah expand agent fixtures; after their changes, rerun integration tests. The feature branch has been pushed; request PR review **into `integration/Ammar`**, not directly into `main`.
- Ammar owns final integration and PR to `main`. **A pushed feature branch or opened PR does not mean the changes have been reviewed, approved, or merged.**

## 9. Local validation evidence and commands

Reported by Khaled:
- `python -m json.tool data/plan/plan_metadata.json > $null` — no error.
- `courses.csv` validation — `Total Courses: 61`, `Unique IDs: 61`, `Duplicates: []`, `Validation: PASSED`.

Prepared copy of `prerequisites.csv` checked on 2026-10-31:
- `37` relation rows, `37` unique targets, no duplicate pairs, no outside-catalog IDs, no directed cycles.

**Khaled local check confirmed:** `Relations: 37`, `Duplicates: []`, `Unknown IDs: []`, `Validation: PASSED` (2026-10-31).
- `python -m json.tool data/plan/academic_rules.json > $null` — no error.
- Cross-file `academic_rules.json` and `plan_metadata.json` checks — six checks all `True`, `Validation: PASSED`.
- Local `graphlib.TopologicalSorter` — `Course Nodes: 61`, `Prerequisite Relations: 37`, `Circular Dependencies: 0`, `Graph Validation: PASSED`.
- Python virtual environment activated; `python --version` — `3.11.15`.
- `python -m pytest -q` — `no tests ran in 0.02s` (**zero tests collected; not a test-suite pass**).
- `python -c "import app; print('App import successful')"` — `App import successful` (**import smoke check only**).
- Actual `load_catalog()` invocation — `Loaded Courses: 61`, `Loaded Prerequisites: 37`; Algorithms `0112313` loaded correctly, but without the `prerequisite_review_status` field.
- Explicit contract/loader probe — `Contract Requires Field: True`, `Loader Provides Field: False`, `Total Courses: 61` (**open integration issue for Ammar**).

File-structure checks do not prove that all policies are implemented or that prerequisite coverage is complete.

## 10. Proposed checked-in file locations and PR handoff

- Keep `plan_metadata.json`, `courses.csv`, `prerequisites.csv`, and `academic_rules.json` under `data/plan/`.
- Put this report at `data/plan/KHALED_REGISTERGUARD_HANDOFF.md` (Khaled-owned path), or include its content in the PR description. Do not change shared `docs/` without Ammar coordinating ownership.
- Do not commit the personal Student Study Plan PDF, screenshots containing names/grades/student ID, or temporary extraction artifacts.
- The five Khaled-owned data and handoff files were committed and pushed to `feat/khaled-data-rag` in commit `758d54e`. Open/review the PR **to `integration/Ammar`** and inform Ammar and Abdullah; the PR target does not mean the PR is already merged.
- The backend/agent extension and planner implementation remain **Ammar/Abdullah follow-up work**, not completed by these data commits.
