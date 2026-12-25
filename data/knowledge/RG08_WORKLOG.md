# RG08 — Full-corpus worklog and handoff status

> **Historical worklog:** Provider, branch and release observations below describe the 2026-11 RG-08 baseline. Ollama/DeepSeek notes are not current setup or fallback instructions. See the [current roadmap](../../AMMAR_CODEX_ROADMAP.md) and [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) for present status.

2026-11-27: completed corpus review and normalization, pinned section mapping, full index (486 owner chunks), hybrid retrieval, generation stabilization, extractive ID selection and evaluation. Full batch 146 cases completed; known limitations remain. Final internal API installed and live checked. Full regression 478 passed; archived 10 experimental modules and 10 associated test files with verified external backup; post-cleanup regression 332 passed. Archive owner directory: `../RG08_Backups/RG08_Archived_Experiments_20261127_162712` (manifest and originals). No runtime modules intentionally removed. Historical tests remain reproducible only with restored archive and matching environment.

Historical handoff links: [legacy API notes](RG08_API_HANDOFF.md), [evidence review](../../docs/RG08_EVIDENCE_REVIEW.md), and [limitations snapshot](../../docs/RG08_KNOWN_LIMITATIONS.md). Current provider, branch, evaluation and release status are in the [roadmap](../../AMMAR_CODEX_ROADMAP.md) and [Luna migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

## Final owner update

2026-12-03: final selector installed; 55 focused and 507 full tests passed; post-tuning 139/160, fresh 33/44; live adapter 7/8 expected and 8/8 safe; byte-identical index rebuild. See [final delivery](../../docs/RG08_FINAL_DELIVERY.md). Internal review only; independent human review deferred.

2026-12-16: AM-76 owner-reported observations were reconciled against the 24 scenario identifiers. The per-attempt records and adoption decision remain pending. The [historical API handoff](RG08_API_HANDOFF.md#2026-12-16--am-76-configured-acceptance-reconciliation) records the Ollama version comparison and trace requirements.

## 2026-12-17 Advisor reliability development check

Authenticated HTTP on Integration `62a703a` reproduced two OOP follow-up failures and five syllabus clarifications. All five syllabus prompts made zero Knowledge calls. The update resolves explicit names and IDs, UI selections, and conversational references before calling the validated adapter. It preserves only course IDs and pending operation types for catalog clarification. The response never includes the plan snapshot, graph state, private evidence, or citations.

| Prompt | Corrected HTTP result | Knowledge outcome | HTTP seconds |
| --- | --- | --- | ---: |
| OOP prerequisites | Programming Principles `0112120` | Not called | 0.099 |
| Arabic dependent-course and credits follow-up | Data Structures `0112212` and 3 recorded credits | Not called | 0.039 |
| OOP name after a single clarification | Both pending catalog operations completed | Not called | 0.044 |
| RAG01 mixed Arabic and English Machine Learning | Review message | Three private candidates | 58.034 |
| RAG02 English Machine Learning | Review message | Three private candidates | 9.078 |
| RAG03 Arabic Machine Learning | Review message | Three private candidates | 12.995 |
| RAG04 Arabic selected Machine Learning | Review message | Three private candidates | 6.275 |
| RAG05 English OOP | Review message | Three private candidates | 10.184 |
| Mixed catalog credits and syllabus, `0114150` | 3 recorded credits and review message | Three private candidates | 9.079 |

The exact index and selector pins in the API handoff matched. Focused topic checks used the authorized active PDFs and verified their hashes and physical page locators. At least one selected span matched the asked topic for each of Machine Learning, OOP, and `0114150`. Two of nine spans did not directly mention the requested topic and coverage remains unverified. Machine Learning still uses a related-source adaptation. The unrelated baking question returned zero supported evidence and `0142490` returned a limited profile with no retrieval or generation. The sampled HTTP responses exposed only conversation ID, kind, and text.

Hybrid retrieval took 16–87 ms in the sampled live calls. Warm observed model stages for the three topic checks took about 2–6 s per stage, with greater cold startup overhead. A separate DeepSeek planning classification took 0.763 s. Edge J02 completed in 35.95 s with public content gated. These are local engineering checks. The model remains latency-sensitive on cold start. K2/K3, redistribution, academic publication, and production activation retain their existing approval requirements.

## 2026-12-17 Advisor follow-up and private candidate review

PR #51 follow-up scope. The English Machine Learning prerequisite turn already resolved `0142232`. The Arabic dependent-course turn missed both the reverse-requisite operation and the attached pronoun. The fix normalizes Arabic marks, recognizes direction and course references, and keeps a single course heading across compound answers. The exact authenticated exchange now returns `0142410`, `0142436`, `0142442`, and `0142443`. A fresh exchange asks once and accepts the reviewed Arabic alias on the next turn. A topic named in a follow-up gets its own scoped retrieval. When a follow-up only says “that topic,” the Advisor requests the topic rather than carrying private evidence or guessing. Cross-course content questions receive a request to ask separately. Public responses preserve their existing schema. Temporary failures give their specific message without the generic review badge.

### Real evaluation

The [frozen engineering cases](evaluation/advisor_master_engineering.json) contain two development cases, four held-aside educational cases, and two held-aside controls. The held-aside cases were used for measurement, independently of K2 or K3. All eight invoked the pinned local KnowledgeAPI. Six returned internal candidates. Review checked exact text, the active PDF and physical page, source mapping and course identity before model assessment. Anchor checks measure explicit term coverage on the verified topic question. They do not establish academic accuracy or completeness for broader questions.

| Case | Course and scope | Pinned / usable evidence | Result | Knowledge seconds |
| --- | --- | --- | --- | ---: |
| D1 | `0142232` classification, related-source adaptation | 3 / 0, selected spans also missed the named topic | BLOCKED, source identity and section mapping | 13.363 |
| D2 | `0112220` polymorphism, project adaptation | 3 / 0 | BLOCKED, metadata hashes | 8.975 |
| H1 | `0112212` binary search trees, project adaptation | 3 / 0 | BLOCKED, hash, source identity and section mapping | 7.035 |
| H2 | `0142442` gradient descent, related-source adaptation | 3 / 0 | BLOCKED, source identity and scope | 9.320 |
| H3 | `0112120` loops, project adaptation | 2 / 0 | BLOCKED, metadata hashes | 6.958 |
| H4 | `0114150` intellectual property in learning outcomes, project adaptation | 3 / 3 technically verified, 2 name the topic | PARTIAL, automated relevance review retained an extra excerpt | 6.055 |
| H5 | `0112212` violin tuning control | 0 / 0 | PASS, no supporting evidence | 1.713 |
| H6 | `0142490` limited profile | 0 / 0 | PASS, limited profile | <0.001 |

The matrix totals are 2 PASS, 1 PARTIAL and 5 BLOCKED. Hybrid and dense retrieval each returned an anchor in the top three for 6/6 educational questions. BM25 did so for 3/6. The D1 selector miss occurred after retrieval. These results do not justify changing the pinned retrieval pipeline.

In the restricted H4 follow-up experiment, a stricter proposition check rejected all three excerpts because the model supplied an inconsistent support verdict. Scoping the review to the verified learning-outcomes section retained one of three excerpts. That excerpt directly names the topic and has a verified active-PDF page and section locator. The local extractive candidate is available for Khaled's inspection, without a student-facing answer or citation. This targeted result leaves the original matrix disposition unchanged.

Cold E5 preparation took 126.927 s in the isolated review process while other checks were active. Prewarmed browser content returned in 7.62 s. Deterministic HTTP turns took 0.048–0.116 s, and the exact synthetic Core check took 0.018 s. The configured public service retains prewarming. No claim of cold-start improvement was made. Neither evaluated fingerprint was changed.

### Restricted review and release handoff

Use Python 3.11 with the existing runtime from the repository root. Set `RG08_INDEX` to the authorized pinned artifact. Use a new folder outside the checkout accessible only to authorized reviewers and keep all generated evidence there.

```powershell
python -m src.knowledge.rg08_review_candidate --index $env:RG08_INDEX --cases data/knowledge/evaluation/advisor_master_engineering.json --private-output "$env:TEMP\rg08-master-review.json"
```

For an internal follow-up of the H4 experiment, use a local case manifest with `"sections":["03"]` in H4. The private output contains the verified excerpts, active project PDF locators, model decisions and rejected items. A `scope_claim` field optionally requires the model to verify a reviewer-specified proposition in addition to the excerpt. The command refuses output inside the checkout and existing files. Store the output in an access-controlled local folder.

The source owners must reconcile the exact hashes for `0112220` and `0112120`, confirm identity and section binding for `0112212`, and verify or exclude the related-course mappings for `0142232` and `0142442`. Keep exclusions in effect. The academic reviewer must complete K2 and supply frozen independent K3 cases and judgments. Obtain version-bound display and redistribution permissions, then the release owner's scoped approval and Ammar's production security sign-off. Use the existing version-bound [release preparation workflow](RG08_API_HANDOFF.md) after approvals. No new public endpoint or release switch was added.

## Advisor architecture remediation candidate

The production Advisor triages academic questions by scope, resolves course IDs through the reviewed catalog and aliases, and sends a typed syllabus operation to the existing validated adapter. Overview queries use the evaluated selector's stable bilingual overview form. Outcomes and skills share an operation, while focused wording and topic qualifiers are preserved. The authenticated session keeps a resolved course across supported, gated, and unsupported evidence responses. Unknown and ambiguous references never set course context. The Planner and Core still own eligibility. The original PR #51 remediation kept the existing public response schema. Phase 4 adds an optional structured presentation.

The separate terminal reviewer uses the exact pinned index and selector, the real multilingual retriever and local Ollama. It validates a course's physical active PDF, identity, hash, section, and quotation. For broad questions it inspects the verified description or outcomes section and segments explicit outcome rows. Exact source-language passages are used directly where suitable. For cross-language or focused answering, the tool proposes concise claims and performs a separate local check against each claim's cited excerpts. It preserves supported partial results, labels related extracts as uncited, and stops short of a procedure when the source only names the concept. Each candidate remains restricted engineering evidence. At that checkpoint, the reviewer was available only through the terminal. Phase 4 reuses its service in the Advisor.

### Usage

From the project checkout in the existing Python 3.11 environment, set the configured index and launch the private terminal reviewer.

```powershell
python -m src.knowledge.rg08_academic_review --index $env:RG08_INDEX
```

Type a question in Arabic or English. Use /course Professional Ethics to set a reviewed course scope, /clear to clear it, and /quit to exit. The tool displays the course, operation, answer candidate, evidence, active project page, source section, coverage and timings. It can write a case batch to `--private-output` only outside the checkout. Use an access-controlled location. Exact quotations and model checks do not replace independent academic review.

### Source reconciliation

| Course | Current finding in the evaluated description and outcome sections | Required owner action |
| --- | --- | --- |
| 0142232 | Related-source adaptation. Identity unverified and the reviewed section scope disallows the educational spans. | Obtain the original course source or a version-specific mapping confirming identity and permitted sections. |
| 0112220 | Active document bytes match the evaluated index. The active and root PDF hashes in metadata refer to another version. | Confirm the authorized version pair and its metadata provenance before rebinding. |
| 0112212 | Active hash differs from the metadata. Recorded original course differs, identity is unresolved, and the section scope disallows the spans. | Confirm the original course association, exact source version, and permitted section bindings. |
| 0142442 | Related-source adaptation with unverified original course identity. | Supply or approve the exact course-source mapping and independently review the educational sections. |
| 0112120 | Active and root metadata hashes disagree with the evaluated version. | Confirm the authorized version pair and reconcile the recorded source versions. |

All five remain excluded from the private answer candidate where these checks fail. The pins were not changed. Project-use rights do not authorize publication. Independent K2 and K3, course/source version bindings, display and redistribution permissions, release-owner approval, and adoption of any experimental component remain separate gates.

### Resumed acceptance checkpoint

The six exact Edge prompts all reached the intended course on the warm configured runtime and returned a gated Knowledge result in 6.25–9.71 seconds. Ten additional Chrome prompts exercised general planning, Catalog prerequisites and dependents, compound Catalog and syllabus requests, a negative control, and natural Arabic, English and mixed-language phrasing. The final focused replay corrected the attached-article match and recovered the pinned candidates for Information Retrieval outcomes and Numerical Analysis topics. A loosely phrased information-monitoring question continued to abstain. The 12-hour opt-in fixture with final semester No retained its verified Planner outcome.

The final private scoring replay reused the original course-scoped E5 ranking observations, checked the exact authorized project PDFs, and composed the candidate separately. The frozen set moved from 12 PASS, 7 PARTIAL and 5 FAIL to **13 PASS, 7 PARTIAL and 4 FAIL**, with no additional source blocks. English had 12 PASS and 6 PARTIAL. Arabic had 1 PASS for an abstention control, 1 PARTIAL and 4 FAIL. Excluding the same four controls, the full-answer count moved from 8/20 to 9/20. The nine held-aside engineering questions yielded 4 PASS and 5 FAIL. These are engineering judgments. The 90% full-pass target for source-answerable cases was not met.

The terminal reviewer was exercised through the real pinned Knowledge path. It returned a full English Professional Ethics outcomes candidate and a partial Arabic Information Retrieval topics candidate backed by a verified native editorial summary. Other Arabic translations remain separately labeled proposals because the local model accepted observed terminology distortions. Two exact reported prompts have full accepted private answers. The four Arabic prompts still lack complete accepted answers even though public routing passed. The answer workflow withholds procedural explanations from syllabus mentions, and all four frozen unsupported-topic or course-switch controls and the held-aside negative control abstained.


### Phase 4 Advisor website integration — 2026-12-17

The Advisor reuses the initialized pinned KnowledgeAPI and the same academic reviewer as the terminal. Same-course retrieval uses multilingual E5. Source-only sections can be rendered without a generative call. Focused questions use a direct topic check and keep the response partial when the source only mentions the concept. Reviewer translations remain private. Core stays authoritative for eligibility, and the new projection shares no plan snapshot or internal evidence record.

AM-69 confirms project-use permission for the 61-course catalog. The [Professional Ethics local decision](metadata/alignment_reviews/0114150_pilot_approval.md), recorded on 2026-11-26, separately permits the internal pilot. The web pilot takes sections 02 and 03 only. They map to recorded original pages 1 and 2 respectively. It verifies the original SHA256 `2befce79dbd0073c8f29448634c75467d1ccf1dd1fa66ca727ce89b0572e3aba` and adaptation SHA256 `fdc8b0d3b97e74fc8a7df18b8ca57d6b1ed57311539a8a0871bb09f449f3ccb9`. The answer shows local reference labels and page numbers. The pilot has no student release approval or public redistribution permission.

The technical check for both educational sections found 15 profiles passing both section checks, five limited profiles, and 41 educational profiles without strict bindings for both sections. The five priority originals all matched the recorded original byte fingerprints. None resolved the active-version conflict. Machine Learning and Neural Networks and Deep Learning still point to related originals `0135240` and `0135341`. OOP and Programming Principles require owner confirmation of the active and root adaptation versions. Data Structures additionally needs authoritative identity and section reconciliation. The index and selector fingerprints remain the evaluated versions recorded in the [API handoff](RG08_API_HANDOFF.md).

Ordinary content remains `review_pending`. The optional backend `RG08_RELEASE_MANIFEST` accepts an access-controlled JSON file outside the checkout with `version: 1` and `entries`. Each entry has `course_id`, `question`, `operation`, `language`, `coverage`, `claims`, `approvals`, `sources`, and `bindings`. The existing release preparation validates approval expiry, roles, version and claim scope, source display and redistribution rights, and the citation projection fingerprint. The independent academic and release decisions must include the exact `question_scope_sha256`. The release decision also needs `student_facing: true`, `k3_status: accepted`, and an accepted `k3_decision_id`. Every projection is checked against the actual index and active PDF, and every claim must match the current validated candidate and its reviewed excerpts. Keep the manifest unset until the team supplies these genuine records and signs off on production security.

Edge 159.0.4402.55 and Chrome 158.0.8127.108 each completed six real Advisor browser questions. Each rendered four pilot presentations, withheld Linear Algebra academic content, and abstained on the unsupported pilot topic with no references. English outcomes returned all 12 items with their verified section locator. The Arabic topic and intellectual property requests showed partial original-language extracts. The mixed Arabic/English request kept the Catalog credit result alongside the pilot content. The six-case result is scoped browser evidence. The earlier frozen engineering result remains 13 PASS, 7 PARTIAL and 4 FAIL, with 9/20 full educational answers. The held-aside result remains 4 PASS and 5 FAIL. These results do not meet the 90% target.

The first successful browser render exposed unrelated private retrieval candidates when the reviewer reported no direct topic support. The pilot now suppresses presentations when coverage is `none`. Both final browser runs verified abstention. The configured local test boot spent 44.39 seconds prewarming the encoder. The four supported pilot requests took 0.24 to 1.40 seconds in warm Edge and 0.27 to 1.39 seconds in warm Chrome. Protected fallback requests retained the existing bounded Knowledge path.

Chrome also verified the full 12-hour synthetic plan, including five deterministic statuses, the Data Structures and Machine Learning prerequisite gaps, recommendations, a hypothetical OOP completion, and removal of the plan snapshot after opt-out. Cross-site and cookie-less message requests returned HTTP 403. A forwarded readiness request omitted the pilot. Final checks passed with 773 backend tests, 354 subtests, 96 frontend tests, lint, type checking, Python compilation, dependency consistency, both frontend builds, and Git whitespace. The builds retained the existing large bundle warning.


### Catalog-wide local Advisor scope — 2026-12-17

PR #51 keeps `2e87620` as the working rollback checkpoint. The local Advisor accepts a course-specific allowlist and renders the same validated academic payload for any authorized course. The existing internal decision for `0114150` still applies to its original scope only. AM-69 covers project use. The other courses require genuine course/version-specific local display decisions. Keep ordinary content at `review_pending` pending K2, K3, display and redistribution rights, and release-owner approval.

The [61-course inventory](evaluation/rg08_academic_coverage_20261217.csv) distinguishes section-by-section technical results from website permissions. The live Knowledge reviewer ran topics and outcomes for all 61 profiles. Of the 122 probes, 30 produced complete verified source sections in 15 courses, 80 were blocked by integrity checks, two had no evidence, and 10 correctly returned limited profiles. The five limited profiles have Catalog information available without detailed syllabus display. Forty-seven original documents matched the recorded bytes. Four recorded originals were unavailable in the supplied library and searched backups, and ten profiles had no recorded original. The index and evaluated selector stayed pinned.

The loader reconciles the existing original-locator metadata shapes without writing back to the pinned records. This includes the recorded exact page maps for Information Retrieval, Data Mining and Cognition. Linear Algebra and Information Retrieval have verified sections and matching originals. Big Data, Machine Learning and Deep Learning still require authoritative mappings from originals labeled `0135321`, `0135240`, and `0135341` respectively. The verified OOP and Programming Principles originals still need a reviewed adaptation-version reconciliation. The Data Structures original contains the canonical ID on its first page. Its metadata and pinned course association still conflict, and the active adaptation version and permitted section bindings need reconciliation. AI Principles has a matching original and the current metadata disallows its educational sections. The exclusions remain in effect.

The Advisor routes specific coverage questions such as “Does Professional Ethics teach violin tuning?” through the course-content route. It preserves the topic wording and can report no supporting evidence. Limited profiles can show the reviewed course title and credits alongside the missing-syllabus message.

The 15 courses with technically verified sections also had the recorded originals and page maps available. Bilingual replay of those 30 section operations gave 18 full and 12 partial English candidates and 11 full and 19 partial Arabic candidates under the exact-source extract policy. Partial candidates retain verified source-language information. These counts are private engineering results, separate from local website authorization and K2/K3.

Edge and Chrome exercised 13 live Advisor turns with the real 61-course Catalog. Professional Ethics rendered full English outcomes, a partial Arabic follow-up, and a mixed-language Catalog and syllabus answer. The six priority course switches and the exact AI course title resolved to their own KnowledgeAPI scopes and displayed no restricted evidence. The shortened AI reference requested a specific course. The live violin question returned unsupported and zero public references. Field Training showed approved credits and its limited-profile notice. Chrome also rechecked the synthetic Planner and plan summary. Forwarded readiness omitted local scopes and a cross-site POST returned 403.
