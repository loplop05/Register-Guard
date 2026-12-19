# RG08 post-submission checkpoint

Branch: `feat/khaled-rg08-full-coverage`. Submitted base: `db11eafd30acf285f469426eefadfc954a6a0dbb`. See the [30-task tracker](evaluation/rg08_post_submission_progress.json).

## Index recovery and evidence

| Artifact | SHA256 |
| --- | --- |
| Evaluated index | `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` |
| Selector | `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f` |
| Recovered index | `33a45ecde0c581ca687ea8d60561995cbaa78b4e7321f854d660bb5796f27c2c` |

Both indexes have the same 486 chunks across 61 profiles. Checkout metadata matches the recovered index exactly and the evaluated index either exactly (1) or after line ending normalization (60). All 14 preserved rollback records match both versions under the same rules. Each index yielded 133 technically verified chunks across 15 courses.

The local display parser accepts the existing single-source metadata format in 0142334, 0142335 and 0142340. Their available originals matched their recorded fingerprints and sections 02 and 03 contain technically verified chunks. Display still requires a genuine active course-specific decision and exact source and page bindings. The recovered index is selectable only through the private reviewer. Normal web runtime uses the evaluated pins.

Priority exclusions remain: 0112220 and 0112120 need authoritative versions and reconciled active and root hashes. 0112212 needs the active hash, canonical source identity and section binding. 0142232 and 0142442 need authoritative historical equivalence and independently mappable permitted sections. The configured 0114150 original path was missing. Its fingerprint did not match any of 793 workspace and protected-backup PDFs checked. The owner's earlier pilot result remains historical.

## Technical and quality measurements

- The live catalog returned 61 distinct bilingual courses. A private 244-case source-section sweep covered every profile in both languages. Per language: 30 complete topic/outcome source sections, 82 cases without verified technical sections, and 10 limited-profile abstentions. Source section coverage is separate from composed answer quality.
- Recovered-index replay of 24 frozen engineering cases: 10 full, 6 partial and 8 with no accepted answer by the reviewer's coverage labels. English: 10 full, 5 partial, 3 none. Arabic: 0 full, 1 partial, 5 none. All four controls returned zero claims. Across the 39 composed checks, no course mismatch appeared in evidence. Nine held-aside diagnostics: 3 full, 6 none. Six reported prompts: 2 full, 4 none.
- The historical scored baseline was 13 PASS, 7 PARTIAL and 4 FAIL, with 9/20 full educational answers and 4 PASS / 5 FAIL on held-aside cases. The new automated coverage labels have not been scored under the same rubric. A quality gain and the 90% target remain unverified.
- Cold retriever prepare took 29.163 s in one sample. Five warm hybrid calls ranged from 0.014 to 0.039 s, median 0.015 s. Frozen private response times were 0.554 s median and 10.318 s p95 by nearest rank. The 244 source-only checks took 0.915 s after index load. Broad section extraction now avoids loading the encoder or ranking unrelated sections. Focused retrieval keeps the scoped hybrid path.
- Edge verified Catalog, the five-course Core scenario, shared prerequisites, recommendations, hypothetical completion, opt-out, English-to-Arabic context and unsupported-topic abstention with no academic references. Readiness reported verified Knowledge, available messaging and `review_pending`. At that checkpoint, runtime had zero local display scopes.

Backend regression: 780 passed plus 354 subtests. Frontend regression: 97 passed across 15 files. Lint, typecheck, production and Pages builds, Python compilation and dependency consistency passed. Both builds reported the existing chunk-size warning.

## Reproduce

Use an authorized Python 3.11 environment with the project requirements and the existing E5 and Ollama models. Set the variables below to authorized absolute paths. The new output must be outside all repository worktrees.

```powershell
$python = $env:REGISTERGUARD_PYTHON
$index = $env:REGISTERGUARD_EVALUATED_INDEX
$candidate = $env:REGISTERGUARD_RECOVERED_INDEX
$selector = 'cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f'
& $python -m src.knowledge.rg08_artifact_audit --index $index --index-sha256 '5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf' --selector-sha256 $selector
& $python -m src.knowledge.rg08_academic_review --index $candidate --recovered-index --all-courses --private-output $env:REGISTERGUARD_NEW_PRIVATE_REPORT
npm ci --prefix frontend
```

Use the [Advisor startup guide](../../docs/frontend/khaled/ADVISOR_USER_GUIDE.md#start-the-combined-local-candidate) for both local services, health and readiness. Set the website's `RG08_INDEX` to the evaluated index. Keep the release manifest unset. Rollback is a separate checkout of the submitted checkpoint with the evaluated artifacts. The changed branch was exercised through an isolated loopback origin and a temporary same-origin proxy on this device.

For academic acceptance, follow the [K2 and K3 review workflow](../../docs/RG08_EVIDENCE_REVIEW.md) using the existing evaluated pins. Reviewers must provide independent source-bound support/locator decisions and previously untuned frozen bilingual cases, key and judgments. Production requires course-specific rights, release-owner approval and Ammar's security sign-off.

### Isolated loopback demonstration

In the backend terminal from the branch worktree, set the local origin to the frontend port. Leave the operator pilot settings unset unless you have the recorded original and verified local decision.

```powershell
$env:RG08_INDEX = $env:REGISTERGUARD_EVALUATED_INDEX
$env:RG08_PREWARM = '1'
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4182'
& $env:REGISTERGUARD_PYTHON -m uvicorn src.api.app:app --host 127.0.0.1 --port 8012 --env-file $env:REGISTERGUARD_BACKEND_ENV --no-proxy-headers --no-access-log
```

In the frontend terminal from the same worktree:

```powershell
(Get-Content frontend/vite.config.ts -Raw).Replace('127.0.0.1:8000','127.0.0.1:8012') |
  Set-Content frontend/vite.rg08.local.config.ts
npm --prefix frontend run dev -- --host 127.0.0.1 --port 4182 --strictPort --config vite.rg08.local.config.ts
```

Open the loopback frontend. Request `/api/v1/health` and `/api/v1/advisor/readiness` through port 4182 to verify proxy and session setup. Keep the temporary Vite config untracked. On the final checkpoint smoke, the unsupported-topic probe initially got the content-service startup notice. After encoder initialization, the same probe abstained with zero academic references. Catalog questions and the bilingual prerequisite follow-up answered during startup.

## Continuation checkpoint

Implementation: `2fffd80`. The [website acceptance matrix](evaluation/rg08_website_acceptance.csv) contains 61 course rows and explicit cells for 11 operations in three language variants. Edge submitted one academic probe for every course through the actual Advisor composer with academic display disabled: 21 English, 20 Arabic, and 20 Jordanian Arabic. All 61 replied without citation or evidence disclosure. The 56 educational profiles withheld content or abstained. All five limited profiles showed their limited-profile response. Remaining individual operation/language cells are `NOT_RUN`; a gated response counts as a website behavior check only.

### Restored Professional Ethics pilot

The protected original became available during this session. Its SHA256 matched the previously recorded original, the local decision was still active and scoped to the local audience, and the evaluated adaptation and original page bindings passed the existing checks. The evaluated pilot runs on port 4184 with its backend on 8014. Same-origin readiness reports only 0114150 for local display and keeps `content_release=review_pending`.

Six Edge probes passed. The English outcomes question returned 12 items in 0.73 s during encoder startup. The API returned one outcomes reference at active page 1 and recorded original page 2. The Arabic intellectual-property follow-up returned partial content and two local references. Arabic topics returned a partial result, and the combined English credits and syllabus question kept both the Catalog and pilot information. The Linear Algebra isolation control withheld content and the unsupported pilot control abstained with zero references. These were local pilot references. There were no approved public citations.

### Source follow-up

The per-chunk diagnostic CLI now records technical status, exact reason codes, section and active-page locator, observed original fingerprint availability, and source-use and independent release verdicts as separate fields. Save `--details-out` only outside Git worktrees. An `--original-inventory` protected manifest can supply additional original-file locations for hashing. Matching a file by hash establishes presence and identity for that recorded binding.

Both 486-chunk preserved artifacts still verify 133 chunks in 15 educational courses. The 353 rejections have overlapping reasons: retrieval exclusions 272, unresolved identity/equivalence 206, unmappable content scope 152, active hash conflicts 68, metadata root hash conflicts 32. Recorded originals matched in the protected inventories for 15 courses. For the other 41 educational profiles the audited inventory lacked a matching original binding. The code now rejects duplicate section bindings and contradictory original course identifiers. The five priority conflicts listed above still require the source owner to reconcile versions and canonical mappings. No verified metadata changes justified a new index build.

### Recovered candidate website mode

On an isolated local backend, `RG08_INDEX_VERSION=recovered-review` selects the recovered pin at `RG08_INDEX`. Use `RG_ADVISOR_MESSAGING=local`, a matching isolated loopback origin and Vite proxy, and the same evaluated selector. The research retriever uses only technically verified chunks, and each returned excerpt is checked again against the source and metadata. Unknown versions and recovered mode with nonlocal messaging fail closed. The recovered profile cannot advertise a pilot or serve academic display. Revert the operator environment to the evaluated index and unset `RG08_INDEX_VERSION` to return to the normal runtime.

The isolated candidate frontend was verified on 4183 with backend 8013. It preserved bilingual Catalog follow-up and limited-profile behavior, and passed the five-course Core/Planner and personalized recommendations, hypothetical completion and plan opt-out journey. The authorized evaluated pilot ran separately. The submitted and previous evaluation artifacts remain preserved.

### Comparable scores and regressions

The saved frozen replay was scored using the historical rubric and its case-specific scope ceilings: **13 PASS, 7 PARTIAL, 4 FAIL**, including four negative-control passes and **9/20** full educational passes. This matches the historical baseline. Replaying the six frozen Arabic cases after the language and evidence changes still produced 1 control PASS, 1 PARTIAL and 4 FAIL. Three educational cases had verified but English-only material requiring translation review. The other failed educational case lacked a directly supported explanation. The Jordanian Arabic website cases established safe routing and abstention; they do not establish general academic answer quality. The native-Arabic fallback now retains directly anchored verified excerpts as partial when composition yields no claim.

The latest backend regression passed 787 tests and 354 subtests. Python compilation, dependency consistency and Git whitespace checks passed. Frontend source did not change. The prior 97-test frontend pass, lint, typecheck and both builds remain the frontend baseline. K2, independent K3, source reconciliation, full per-operation coverage, broader genuine display decisions and production approval remain open.

## Verified retrieval projection and expanded pilot acceptance

Implementation checkpoint: `e910f91`. The archived Git search hashed 61 historical syllabus blobs and found no authoritative original matching the recorded hashes. For the five priority courses it confirmed only the already known project adaptations for 0142232 and 0142442. The [61-course source-owner handoff](evaluation/rg08_source_owner_actions.csv) gives the recorded original ID, available fingerprints, and exact next action by profile. A protected review package lists eligible section locators and missing decisions for 14 additional courses. It contains no approvals.

The separate private retrieval projection `rg08_verified_projection_v1` has SHA256 `09b378f3131dc2c24e30eb628c495f43a16087cf0582501f35a565accbfa1da9`. It selects 133/486 chunks across 15/56 educational profiles and keeps 61 profiles in the accounting. Runtime regenerates it against the pinned parent index, evaluated selector and active source bytes before retrieval. The two parent indexes, metadata snapshots and display decisions remain preserved. The research website on 4183 verified that 0114150 returned a review notice and 0112220 abstained with no display or public citations.

The local pilot on 4185 was exercised through Edge. English outcomes produced 12 source items. A Jordanian Arabic topic follow-up kept the course, a knowledge-and-skills request retained both categories and eight items, and a compound request showed 13 items from both approved sections. An Arabic query referring to the full course name returned all 12 original-language outcome excerpts rather than mistaking the word for skills in the course title as an operation filter. A course-switch control showed zero academic references outside the pilot. Missing requested categories reduce coverage; original-language excerpts retain their language labels.

The fixed comparable engineering benchmark remains 13 PASS, 7 PARTIAL and 4 FAIL, or 9/20 educational full passes. This batch added targeted dialect and source-scope tests rather than rescoring unchanged frozen prompts. Private native-Arabic probes for 0120001 and 0420261 produced partial answers with 2 and 9 accepted source extracts respectively. A request for separately documented Professional Ethics objectives returned no verified objectives; section 03 contains outcomes. These results do not establish complete Arabic answer quality.

The verified projection prepared cold in 21.953 s on one run. Five warm searches ranged 0.008–0.013 s, median 0.009 s. In the first Edge run, the authorized direct section replies took 0.22–0.27 s, while the course-switch and unsupported controls took 14.105 s and 6.194 s. A subsequent cold restart returned a safe review response on the unsupported control with zero references before the abstention could be confirmed again. Direct display still worked during that restart.

Current regression: 793 backend tests plus 354 subtests, 97 frontend tests across 15 files, lint, typecheck, Python compilation, dependency consistency, and both production and Pages builds passed. Builds retained the existing chunk-size warning.

### Reproduce the new isolated services

Use the same protected paths from the preceding commands. Set `REGISTERGUARD_PROJECTION` to the private projection and `REGISTERGUARD_PILOT_ORIGINAL` to the verified original on the authorized device.

```powershell
& $env:REGISTERGUARD_PYTHON -m src.knowledge.rg08_verified_snapshot `
  --index $env:REGISTERGUARD_RECOVERED_INDEX --out $env:REGISTERGUARD_NEW_PRIVATE_PROJECTION

# Research service, frontend proxy on port 4183.
$env:RG08_INDEX = $env:REGISTERGUARD_RECOVERED_INDEX
$env:RG08_INDEX_VERSION = 'recovered-review'
$env:RG08_VERIFIED_SNAPSHOT = $env:REGISTERGUARD_PROJECTION
$env:RG08_PREWARM = '1'
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4183'
& $env:REGISTERGUARD_PYTHON -m uvicorn src.api.app:app --host 127.0.0.1 --port 8013 --env-file $env:REGISTERGUARD_BACKEND_ENV --no-proxy-headers --no-access-log
```

For the local pilot use a fresh backend terminal and the evaluated settings below.

```powershell
$env:RG08_INDEX = $env:REGISTERGUARD_EVALUATED_INDEX
$env:RG08_INDEX_VERSION = 'evaluated'
$env:RG08_LOCAL_PILOT = '0114150'
$env:RG08_LOCAL_PILOT_ORIGINAL = $env:REGISTERGUARD_PILOT_ORIGINAL
$env:RG08_PREWARM = '1'
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4185'
& $env:REGISTERGUARD_PYTHON -m uvicorn src.api.app:app --host 127.0.0.1 --port 8015 --env-file $env:REGISTERGUARD_BACKEND_ENV --no-proxy-headers --no-access-log
```

In a separate frontend terminal:

```powershell
(Get-Content frontend/vite.config.ts -Raw).Replace('127.0.0.1:8000','127.0.0.1:8015') |
  Set-Content frontend/vite.rg08.final.local.config.ts
npm --prefix frontend run dev -- --host 127.0.0.1 --port 4185 --strictPort --config vite.rg08.final.local.config.ts
```

For research frontend startup use the same proxy command with backend port 8013, frontend port 4183, and a separate untracked config filename.

The five-course Core and Planner scenario was replayed in Edge through the projected research runtime. All expected statuses, prerequisite gaps, recommendations and hypothetical completion were returned. The opt-out request omitted the plan snapshot. The browser helper needed to wait for the Results cards to render after the URL changed. The retry completed after that wait was added.

The final warm retry passed in Edge. The unsupported-topic question abstained in 13.929 s with zero local references and zero public citations.

## Unified Advisor checkpoint

Initial HEAD: `0afafc4`. Final code: `a178d8a` on `feat/khaled-rg08-full-coverage`. The 30-task tracker remains at 5 complete, 23 partial and 2 blocked. It records additional verified Unified Advisor subtasks.

| Capability | Verified behavior |
| --- | --- |
| Course information | Catalog credits, prerequisites and dependents, including an English-to-Arabic follow-up. |
| Course content | Direct section availability checks without model calls. Only 0114150 had local display. The English outcomes case rendered 12 items. The Jordanian topic follow-up rendered authorized evidence and references. |
| Comparison and relationships | Two- and three-course bounds, one-course pronoun resolution, a suggested adjacent course, distinct course sections, reviewed links and separate educational context. In the live uneven-scope comparison only the authorized course contributed excerpts. |
| Academic and career guidance | General study guidance authored for RegisterGuard. Title matching is available for 46/61 profiles. English NLP and Jordanian Arabic programming/data guidance passed. Title matches are orientation and do not establish syllabus content. |
| Personalized Advisor | Plan-aware career suggestions use deterministic eligibility checks for individual courses, with the existing Planner confirmation boundary. Compared-course follow-up asks for consent when the plan has not been shared. |
| Compound questions | Single-turn content, credits, prerequisites and Core. Separate explicitly named courses stay in their own clauses. With no plan, the reply gives the available components and asks for consent. |
| Citation and privacy controls | Local excerpts carry their course and project/original page locators. Comparison text can include a bounded local excerpt and cannot promote private state or public citations. Public release remains `review_pending`. |

The [capabilities matrix](evaluation/rg08_unified_capabilities.csv) covers all 61 Catalog profiles. The previous 61-course website sweep verified gates. The new [case definitions](evaluation/rg08_unified_advisor_cases.json) and [sanitized observations](evaluation/rg08_unified_advisor_results.json) record 21 distinct confirmed Edge checks across initial and confirmation batches. A cold-start orientation gate and an Arabic fixture encoding error surfaced on the intermediate run. Both were corrected and passed on the confirmation run.

Artifact scope remains 133 verified chunks out of 486 across 15 of 56 educational courses. No new source versions, independently mappable sections, or authority records justified a new index. General study notes are independently authored and use the reviewed title to identify a subject. They do not derive claims from excluded PDFs. The [source-owner actions](evaluation/rg08_source_owner_actions.csv) identify each missing original, course mapping, locator or display decision. The protected decision handoff for the 14 additional technically verified courses remains available. Public academic display stays at 0/61.

The comparable historical score remains 13 PASS, 7 PARTIAL and 4 FAIL (9/20 full educational answers). The operation check found no scope changes in the 24 frozen prompts. The held-aside engineering replay remains historical. The new website set measures routing, actual approved display and safety. It does not change the historical academic answer score. Reviewed Arabic sources/translations, source-owner dispositions, independent K2/K3 review and release authorization remain required.

One measured verified-projection preparation took 20.144 seconds from a new process. Five warm hybrid calls across separate courses ranged from 0.011 to 0.024 seconds, median 0.012. In Edge, bypassing the model for broad availability reduced the measured no-plan compound request from 15.865 seconds in the initial run to 0.263 seconds in the confirmation run. These are individual samples. The final backend passed 803 tests and 354 subtests. The frontend passed 97 tests in 15 files, lint, typecheck, production and Pages builds. Compilation, dependency consistency and Git whitespace checks passed.

### Run the Unified Advisor

Use the isolated worktree and protected settings below. Supply the already verified pilot original via `REGISTERGUARD_PILOT_ORIGINAL` in the authorized environment.

```powershell
$env:RG08_INDEX = $env:REGISTERGUARD_EVALUATED_INDEX
$env:RG08_INDEX_VERSION = 'evaluated'
$env:RG08_LOCAL_PILOT = '0114150'
$env:RG08_LOCAL_PILOT_ORIGINAL = $env:REGISTERGUARD_PILOT_ORIGINAL
$env:RG08_PREWARM = '1'
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4186'
& $env:REGISTERGUARD_PYTHON -m uvicorn src.api.app:app --host 127.0.0.1 --port 8016 --env-file $env:REGISTERGUARD_BACKEND_ENV --no-proxy-headers --no-access-log
```

In a separate terminal in the same worktree:

```powershell
if (!(Test-Path frontend/vite.rg08.unified.local.config.ts)) {
    (Get-Content frontend/vite.config.ts -Raw).Replace('127.0.0.1:8000','127.0.0.1:8016') |
      Set-Content frontend/vite.rg08.unified.local.config.ts
}
npm --prefix frontend run dev -- --host 127.0.0.1 --port 4186 --strictPort --config vite.rg08.unified.local.config.ts
```

Request `/api/v1/health` and `/api/v1/advisor/readiness` via the frontend port. For ingestion, fingerprint verification and rollback, use the preceding evaluated and verified projection instructions. For evaluation, replay the tracked case definitions on the local site. A `follows` case is run in the same conversation as its named predecessor. The local request limit remains six Advisor turns per minute.

The final paced Edge plan journey passed five exact Core statuses, two prerequisite gaps, current recommendations, hypothetical OOP completion, individually screened career suggestions, a combined academic/Catalog/Core reply, and plan opt-out with no plan snapshot in the next browser POST. An earlier browser attempt did not wait long enough at the compound turn. The final run waited for the rendered reply and met the existing per-actor rate limit.

## Authorized local project information

The owner's informational-display decision is recorded in [the scope record](metadata/rg08_project_information_scope.json). The Advisor serves eligible excerpts through authenticated same-origin loopback messaging using the evaluated runtime. The new projection binds the current project PDF, course ID, section anchors, review and metadata files, text digest and project page. The website labels excerpts as project material and uses their project-page locators. The existing original-bound 0114150 pilot retains its own authorization and locator rules. Academic publication stays at `review_pending`.

The separately built projection contains 241 of 486 candidate chunks across 33 courses, plus 0114150 through the existing pilot. The [61-course inventory](evaluation/rg08_project_information_coverage.csv) records 22 educational holds and five limited profiles. The [Edge results](evaluation/rg08_project_information_browser_results.json) preserve 44 attempts, including 14 initial failures and a final pass for each of 26 distinct engineering checks. These include actual project excerpts, routing, Catalog facts, source holds, and abstention. The final backend regression passed 809 tests and 354 subtests. The historical 9/20 educational result remains the latest comparable frozen-set score. The independent K2 and K3 gates remain pending.

The tested private projection is `rg08-project-information-v2.json` with SHA-256 `a8068d0b3147495da5bb56003e668d84502282c32feb0fedd719f9538de6eba5`. To reproduce it, use the isolated branch and set `REGISTERGUARD_PROJECT_INFORMATION_INDEX` to a new absolute filename in the existing protected directory, outside the repository.

```powershell
& $env:REGISTERGUARD_PYTHON -m src.knowledge.rg08_project_information --out $env:REGISTERGUARD_PROJECT_INFORMATION_INDEX
```

Start the backend from the worktree root. The commands use the existing sibling runtime and backend environment, the evaluated index backup, and the protected 0114150 decision.

```powershell
$rgPrivate = Join-Path $env:LOCALAPPDATA 'RegisterGuard-Private-RAG-1797458080721'
$env:RG08_INDEX = (Resolve-Path '..\RG08_Backups\RG08_Full_Index_20261127_145013_381330\rg08_full_index.json').Path
$env:RG08_INDEX_VERSION = 'evaluated'
$env:RG08_PROJECT_INFORMATION_INDEX = Join-Path $rgPrivate 'rg08-project-information-v2.json'
$env:RG08_LOCAL_DISPLAY_MANIFEST = Join-Path $rgPrivate 'local-display-manifest.json'
$env:RG08_LOCAL_PILOT = '0114150'
$rgDecision = (Get-Content $env:RG08_LOCAL_DISPLAY_MANIFEST -Raw | ConvertFrom-Json).entries |
    Where-Object course_id -eq '0114150'
$env:RG08_LOCAL_PILOT_ORIGINAL = $rgDecision.original_path
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4187'
& '..\RegisterGuard-Runtime\Scripts\python.exe' -m uvicorn src.api.app:app --host 127.0.0.1 --port 8017 --env-file '..\RegisterGuard-Final-Local\.env' --no-proxy-headers --no-access-log
```

Run the frontend in another terminal.

```powershell
if (!(Test-Path frontend/vite.rg08.project.local.config.ts)) {
    (Get-Content frontend/vite.config.ts -Raw).Replace('127.0.0.1:8000','127.0.0.1:8017') |
      Set-Content frontend/vite.rg08.project.local.config.ts
}
npm --prefix frontend run dev -- --host 127.0.0.1 --port 4187 --strictPort --config vite.rg08.project.local.config.ts
```

To roll back local project display, stop that backend and remove `RG08_PROJECT_INFORMATION_INDEX` from its environment before restarting. The evaluated index, selector, previously recovered artifacts and 0114150 pilot configuration are independent of this setting.

## Comprehensive local verification

The project route now uses weekly-topic and practical-activity sections directly, keeps requested outcomes alongside topics, and uses exact excerpt phrases for focused questions. A small bilingual query vocabulary matches technical terms across languages. Responses quote the bound source language. Career recommendations rank courses using relevant, citable extracts and use Core separately when a student shares a plan. Comparisons identify common documented study areas and disclose one-sided content. Short Jordanian Arabic skills and credit follow-ups retain the established course.

The [source reconciliation inventory](evaluation/rg08_project_source_reconciliation.csv) records the current source SHA-256, historical identity, exact review record, and required action for all 61 courses. Eight profiles have unresolved source identity or provenance. Fourteen have a recorded review or use condition, including the two documented leading-zero cases. Both categories require a genuine disposition or an independently valid replacement. No new decision or replacement was found for the 22 holds. The projection remains at 241 chunks across 33 courses and the original-bound Professional Ethics pilot stays separate.

### Reproduce the local runtime

Run these commands from the PostSubmission worktree in separate terminals. The launcher resolves the existing protected sibling runtime and files. Other authorized devices can supply `-PythonPath`, `-BackendEnvironment`, `-EvaluatedIndex`, `-ProjectIndex` and `-DisplayManifest`.

```powershell
.\scripts\start-registerguard-local.ps1 backend -BackendPort 8019 -FrontendPort 4189
.\scripts\start-registerguard-local.ps1 frontend -BackendPort 8019 -FrontendPort 4189
.\scripts\start-registerguard-local.ps1 verify -BackendPort 8019 -FrontendPort 4189
```

Open `http://127.0.0.1:4189/workspace/advisor`. For rollback, stop this backend in its terminal and start it again with `-WithoutProjectInformation`. The original-bound pilot remains available when the display decision and its source validate.

From the same worktree, use the existing Python environment to audit sources, preflight a supplied replacement, or build a separate protected projection. The supplied anchors JSON contains one course entry from the section manifest structure. Preflight records integrity and admission findings for review. An authorized reviewer still has to resolve identity and usage scope before changes to an active source or its pins.

```powershell
$python = '..\RegisterGuard-Runtime\Scripts\python.exe'
& $python -m scripts.audit_rg08_project_sources
& $python -m scripts.audit_rg08_project_sources --operations
& $python -m scripts.audit_rg08_project_sources --course $courseId --pdf $candidatePdf --metadata $candidateMetadata --anchors $candidateAnchors
& $python -m src.knowledge.rg08_project_information --out $newPrivateProjection
Get-FileHash -Algorithm SHA256 -LiteralPath $newPrivateProjection
```

For the frozen engineering replay, filter the committed fixture to `frozen-rag-baseline` and keep the generated material in protected storage.

```powershell
$cases = (Get-Content data/knowledge/evaluation/advisor_remediation_cases.json -Raw -Encoding utf8 | ConvertFrom-Json) |
    Where-Object set -eq 'frozen-rag-baseline'
$cases | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $privateCaseFile -Encoding utf8
& $python -m src.knowledge.rg08_academic_review --index $evaluatedIndex --cases $privateCaseFile --private-output $newPrivateResult
```

The [frozen comparison](evaluation/rg08_frozen_engineering_results.json) reports 13 PASS, 7 PARTIAL and 4 FAIL, including 9/20 full educational passes and four negative-control passes. It uses the evaluated index and selector, original questions, and the previous scoring ceilings. The target remains 18/20. The private replay still encounters three translation-dependent failures and one focused Arabic explanation without a sufficient anchor. K2 judgments and K3 questions, keys and judgments still require independent reviewers. Academic release remains `review_pending`.

### Acceptance results

- [All-course Edge sweep](evaluation/rg08_project_information_browser_results.json) covered 61/61 courses at 1440 × 900. It verified 33 grounded project replies, the original-bound Ethics reply, five limited profiles and 22 expected holds. The baseline sweep had one failed ground-answer check, Robotics, which passed with its weekly topics and project-page references after the section-selection fix.
- [Priority and Planner results](evaluation/rg08_unified_advisor_results.json) record final passes for 22 distinct Edge checks. The Planner journey passed five exact Core results, two prerequisite gaps, recommendations, hypothetical OOP completion, individually screened career suggestions, compound replies and plan opt-out. The browser captured a post-opt-out request without a plan snapshot.
- The [website matrix](evaluation/rg08_website_acceptance.csv) records the one completed English probe per course. The [operation inventory](evaluation/rg08_project_information_coverage.csv) measures direct verified extracts for six broad operations across English, Arabic and Jordanian Arabic prompts. Extract counts can include original-language text. They are distinct from browser operation results and translation assessments.
- The separate nine-case engineering run returned three full and six with no accepted answer. Its longest case took 122.702 seconds. The 24-case reference replay had a 10.956-second median and a 31.220-second maximum. Cold evaluated encoder preparation took 111.652 seconds during concurrent local checks. The current project projection verified in 2.545 seconds in a fresh process. Warm source lookup had a 4.6 ms median and 5.7 ms p95. The 60 warm browser replies had a 0.410-second median and 0.956-second p95. Sample comparison, Jordanian skills and compound replies took 0.373, 0.686 and 0.567 seconds respectively.
- Final regression passed 813 backend tests and 354 subtests, Python compilation and dependency checks. The bounded-worker frontend rerun passed all 97 tests in 15 files. Four frontend tests hit the 5-second timeout during the first concurrent run. Lint, typecheck, production and Pages builds passed. Vite reported a bundle over 500 kB. Pages uses exported Catalog/Core demo data, with live messaging gated.
- Real same-origin local messaging and the pilot remained available with `review_pending`. Cross-origin, missing-session and wrong-host message requests returned 403. The rollback instance served the same-origin Advisor without project excerpts and retained pilot readiness. The evaluated, recovered, selector, verified-projection and current project-projection fingerprints matched their earlier pins.

The [30-task tracker](evaluation/rg08_post_submission_progress.json) is now at eight complete, 20 partial and two blocked. The local Advisor is ready for hands-on acceptance within its verified content scope. Full language and operation coverage, independent review, testing on a second authorized device, and public production approval remain open.

## Exact-code publisher reconciliation

Nine previously held profiles now have separately authored bilingual project notes tied to exact-code university editions. Each note is checked against the source PDF SHA-256, printed code and title, physical page, and section anchors. The runtime returns a project note with its dated publisher reference. No mismatched historical adaptation was activated, and the original strict selector and index are unchanged.

| Course | Scope of newly available notes | Independent publisher reference |
| --- | --- | --- |
| 0101221 Linear Algebra | Course topics, outcomes and skills | [2021/2022 mathematics course plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Linear-algebra-1.pdf) |
| 0112120 Programming Principles | Java foundations, outcomes and skills | [2020/2021 course plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_1_638681334233399384.pdf) |
| 0112220 Object-Oriented Programming | Java classes, relationships, outcomes and skills | [2020/2021 course plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_1_638681333877773035.pdf) |
| 0125220 Internet Application Programming | HTML5, CSS, JavaScript and front-end skills | [2021/2022 exact-code plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_1_638682222047500044.pdf) |
| 0142232 Machine Learning | Learning paradigms, outcomes and model evaluation skills | [2021/2022 exact-code plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Machine-Learning.pdf) |
| 0142411 Internet of Things Applications | Course description and topics | [Department course descriptions, p. 4](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_2_638681179356157372.pdf#page=4) |
| 0142433 Big Data | Topics and documented outcomes | [2021/2022 exact-code plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_2_638681331866046884.pdf) |
| 0142441 Natural Language Processing | Language analysis, learning outcomes and skills | [2021/2022 exact-code plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Natural-Langauge-Processing.pdf) |
| 0142442 Neural Networks and Deep Learning | Classification, neural networks, outcomes and skills | [2020/2021 exact-code plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Artificial-Neural-Networks-and-Deep-Learning.pdf) |

The [reconciliation inventory](evaluation/rg08_project_source_reconciliation.csv) distinguishes each new reference decision from its historical adaptation gate. For Computer Vision the department's [current published course plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/CoursePlan_639051115138717331.pdf) still prints 0135326 and includes the suspect robotics activities. The historical [AI study plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Study-Plan-for-Bachelor-program-AI-2021-2022.pdf#page=4) identifies the canonical Computer Vision, Digital Image Processing, Data Security and Machine Learning Applications codes without providing educational descriptions or a crosswalk to the later documents. Those courses retain their content holds.

The v3 protected projection adds 48 bilingual note records to 241 existing verified project chunks. Its SHA-256 is `e14dd090b5ab01cc0866bebcc4d3842bea3573fd69d32846c9d347a517ec6ea0`. It retains the 486-candidate accounting for the historical PDF scan and separates the new authored records. The exact-code publisher PDFs are kept in the protected `rg08-publisher-references-v1` directory by course code. The reference manifest records URLs and fingerprints so an authorized teammate can obtain and verify the same editions.

From the PostSubmission worktree, run these in separate terminals.

```powershell
$rgPrivate = Join-Path $env:LOCALAPPDATA 'RegisterGuard-Private-RAG-1797458080721'
$rgReferences = Join-Path $rgPrivate 'rg08-publisher-references-v1'
$rgProjection = Join-Path $rgPrivate 'rg08-project-information-v3.json'
.\scripts\start-registerguard-local.ps1 backend -BackendPort 8022 -FrontendPort 4192 -ProjectIndex $rgProjection -ReferenceDirectory $rgReferences
.\scripts\start-registerguard-local.ps1 frontend -BackendPort 8022 -FrontendPort 4192
.\scripts\start-registerguard-local.ps1 verify -BackendPort 8022 -FrontendPort 4192
```

Use `--publisher-references $rgReferences` with `python -m src.knowledge.rg08_project_information --out $newPrivateProjection` to rebuild into a new file. Roll back to the v2 projection by omitting both new path arguments, or add `-WithoutProjectInformation` to run only the evaluated route and existing authorized pilot.

Arabic renderings are bound to exact, technically verified quote fingerprints. The Professional Ethics local pilot still requires its original decision and approved pages. The reviewed public PDF matched the original SHA-256 used in that decision. The study-note comparisons label general mathematical connections explicitly and keep Catalog and Core registration facts separate.

### Reconciliation acceptance

- The [61-course Edge sweep](evaluation/rg08_project_information_browser_results.json) verified 43 grounded educational replies, five limited profiles and 13 holds. This is one operation per course. The [operation/language inventory](evaluation/rg08_project_information_coverage.csv) records six extractive operations in three prompt-language variants and preserves the separate website scope.
- The [priority and Planner checks](evaluation/rg08_unified_advisor_results.json) show final passes on 18 distinct priority prompts. Initial failures for attached Deep Learning spelling and the Arabic Internet Application Programming course switch passed after correction. The actual Planner journey covered five eligibility statuses, two prerequisite gaps, recommendations, hypothetical OOP completion, a Machine Learning compound reply and plan opt-out.
- The [frozen engineering record](evaluation/rg08_frozen_engineering_results.json) records an unchanged 24-case rubric replay with 15 PASS, seven PARTIAL and two FAIL, or 11/20 full educational passes. After replaying the three affected cases on the revised deterministic source paths, the reconciled disposition is 17 PASS and seven PARTIAL across the same 24 cases, or 13/20 full educational passes. The four negative controls passed. Arabic Ethics outcomes and intellectual-property lookup, Linear Algebra topics, and the Information Retrieval overview passed. The Arabic inverted-index explanation retained a directly relevant translated excerpt with partial coverage.
- The held-aside negative H05 took 0.001 seconds on its new bounded lexical path. Its earlier candidate-only run took 122.702 seconds. The new cold projection check took 3.228 seconds. Warm course retrieval measured 3.53 ms median and 5.70 ms p95. The 60 warm browser probes measured 0.740 seconds median and 1.329 seconds p95 during concurrent local checks. The focused Arabic and translated source paths remain separately timed in the private engineering artifacts.
- Rollback suppressed project notes while keeping the approved Ethics pilot ready. Cross-origin, missing-session and wrong-host requests returned 403. The evaluated and recovered indexes, evaluated selector, verified projection, v2 and v3 SHA-256 checks passed. The 133 strict chunks remain unchanged. Independent K2/K3 and publication approval remain pending.
- Final regression passed 816 backend tests and 355 subtests, compilation and dependency checks. The serialized frontend rerun passed all 97 tests across 15 files after the two earlier runs hit Planner DOM waits and test timeouts. Lint, typecheck, production build, and Pages build with 61 exported static results passed. Vite reported a bundle over 500 kB.

## 2026-12-18 V5 engineering checkpoint

Implementation checkpoints `b20deea` and `35d4ab2` expand verified local informational coverage from 43 to 50 of 56 educational courses, including the separate Professional Ethics pilot. The reviewed Catalog remains 61/61 and all five limited profiles have correct limited-content behavior. Six educational profiles still have source holds. Project informational scope and formal academic publication remain distinct, with `content_release=review_pending`.

### Source reconciliation

| Course | New disposition |
| --- | --- |
| 0120001 Remedial Computer Skills | Exact owner-supplied original, SHA bound to the existing 2023/2024 record. Bilingual project study notes cover educational facts; the category conflict remains recorded. |
| 0420261 Entrepreneurship and Innovation | Exact owner-supplied 2025/2026 original, SHA and educational anchors verified. The historical original-ingestion review remains open. |
| 0420115 Communication Skills in Arabic | Exact-code 2026/2027 university publisher plan. Description, topics and outcomes/skills summarized. |
| 0420123 Communication Skills in English | Exact printed ID and B2 title verified on the 2026/2027 plan despite the misleading publisher listing title. |
| 0420134 Sports and Health | Printed 420134 equals canonical 0420134 after adding its leading zero. Exact publisher edition and educational anchors checked. |
| 0420171 Life Skills | Printed 420171 equals canonical 0420171 after adding its leading zero. Exact publisher edition and educational anchors checked. |
| 0420112 Islamic Culture | Historical 2013/2014 publisher description, approved 2013-07-28. The first-page rendered row visibly prints 0420112 and the Arabic title. Its embedded glyph map corrupts the ID. A bounded rendered-row fingerprint and text anchors validate the isolated description without importing adjacent entries. Only the historical description/topics are available. |
| 0142337 Data Security | Requires authoritative 0135304-to-0142337 mapping or an exact-code educational source. |
| 0142338 Digital Image Processing | Requires authoritative 0112356-to-0142338 mapping or an exact-code educational source. |
| 0142436 Machine Learning Applications | Requires authoritative 0135445-to-0142436 mapping and confirmation of the source title and educational sections. |
| 0142443 Computer Vision | Requires authoritative 0135326-to-0142443 mapping and corrected educational activities. The current publisher PDF retains the conflicting ID and suspect activities. |
| 0420101 Military Sciences | Requires an intact, complete course document with a verifiable printed code and source-bound use disposition. |
| 0420155 Law in Our Lives | The 2026/2027 publisher PDF visibly prints 040155. A confirmed mapping or an exact-code educational source is required. The category issue remains separate. |

The [updated source reconciliation](evaluation/rg08_project_source_reconciliation.csv), [owner handoff](evaluation/rg08_source_owner_actions.csv) and [V3 reference manifest](metadata/rg08_reference_notes_v3.json) retain exact URLs, fingerprints, sections, edition dates and remaining actions. The Islamic Culture source is the [university's 2013/2014 collection](https://www.zuj.edu.jo/wp-content/uploads/2018/02/WS.pdf). Its visual correction is a technical source-binding decision, with independent academic review still pending. The other confirmed publisher editions came from the [university department course plans](https://www.zuj.edu.jo/FAC/Dept/CoursePlans.aspx?DID=21&ID=204&SID=307). The two owner-supplied originals must remain private.

### Versioned reproducibility

| Projection | Verified SHA-256 |
| --- | --- |
| V4 (reference manifest version 2) | `f2c1281d5f3968c4e505cb7b19851018c40d219aeff5a7afc38e1aa0fb0beddd` |
| V5 (reference manifest version 3) | `79cde5f136319fef65ae84211cf63c6ad122617c8b0def89db4492bc88e39356` |

V5 contains 241 existing project PDF chunks and 86 bilingual study-note records from 16 reference PDFs. The 327 records span 49 profiles. Professional Ethics continues through its separately approved local pilot. All V4 chunks are identical to the V5 chunks outside 0420112. The evaluated and recovered indexes, evaluated selector, 133-chunk strict projection and all previous project projection fingerprints were rechecked. V2 through V5 reconstructed byte-identically on this checkout; the nonlocal proxy mode rejected the local projection.

Use Python 3.11 and the tracked dependency requirements, with the verified local sentence-transformers 5.7.0, PyMuPDF 1.28.2, E5 model `intfloat/multilingual-e5-small` and Ollama `qwen3:4b`. This device uses Python 3.11.15 and Node 22.18.0. Keep the DeepSeek key in the ignored backend environment. Install frontend dependencies with `npm ci --prefix frontend`. The source acquisition helper checks existing exact-byte PDFs, downloads bound publisher versions when missing, requires the two genuine originals under their seven-digit names, and refuses conflicting bytes. It also verifies the visual row rendering using the installed PyMuPDF version. A publisher change or differing rendering fails closed.

From the active worktree, with an authorized private artifact directory, use the following commands. On another device supply its absolute Python, backend environment, evaluated index and display manifest paths to the startup script. Preserve the pinned originals and metadata; reconstruction uses the checkout's exact metadata and manifest bytes, so different Git line endings may require recreating a matching local projection. The original artifacts and V2–V4 remain available for rollback.

```powershell
$rgPrivate = Join-Path $env:LOCALAPPDATA 'RegisterGuard-Private-RAG-1797458080721'
$rgPython = '..\RegisterGuard-Runtime\Scripts\python.exe'
$rgReferences = Join-Path $rgPrivate 'rg08-publisher-references-v3'
$rgProjection = Join-Path $rgPrivate 'rg08-project-information-v5.json'
# Existing verified references are reused. If originals are missing,
# supply --originals with an authorized directory containing 0120001.pdf and 0420261.pdf.
& $rgPython -m scripts.prepare_rg08_references --destination $rgReferences --reference-version 3
# Use a new output filename when recreating the projection.
& $rgPython -m src.knowledge.rg08_project_information --out (Join-Path $rgPrivate 'rg08-project-information-v5-reproduced.json') --publisher-references $rgReferences --reference-version 3
# Run the next two commands in separate terminals.
.\scripts\start-registerguard-local.ps1 backend -BackendPort 8024 -FrontendPort 4194 -ProjectIndex $rgProjection -ReferenceDirectory $rgReferences
.\scripts\start-registerguard-local.ps1 frontend -BackendPort 8024 -FrontendPort 4194
.\scripts\start-registerguard-local.ps1 verify -BackendPort 8024 -FrontendPort 4194
```

The startup script also supports `-PythonPath`, `-BackendEnvironment`, `-EvaluatedIndex` and `-DisplayManifest` for teammates with different layouts. For V3 rollback, select `rg08-project-information-v3.json` and `rg08-publisher-references-v1` on a free pair of loopback ports. For V2 rollback select `rg08-project-information-v2.json` without reference arguments. Use `-WithoutProjectInformation` for the evaluated-only runtime with the separately authorized pilot.

Run the integrated operation matrix without consuming the real HTTP rate allocation. It uses the actual Advisor application service and response schema, and labels absent sections, held profiles, limited profiles and the separately scoped pilot.

```powershell
& $rgPython -m scripts.evaluate_rg08_operations --projection $rgProjection --references $rgReferences --output (Join-Path $rgPrivate 'rg08-new-operation-results.csv')
```

### Final source and quality measurements

The [fresh frozen replay](evaluation/rg08_frozen_engineering_results.json) used the exact 24 frozen questions, existing evaluated index and unchanged selector. It obtained 17 PASS, seven PARTIAL and zero FAIL. Educational full passes were 13/20 (65%), including nine of 15 English and four of five Arabic educational cases. Negative controls were 4/4. The earlier full replay was 11/20 and the affected-case reconciliation was 13/20. The current 13/20 is a complete fresh run. The seven partial cases preserve their prior source-scope ceilings or actual incomplete coverage. Inverted/forward index, gradient descent and logistic regression now have separately attributed general-reference explanations; these do not change the syllabus-evidence rubric. Median frozen case latency was 9.495 s, p95 14.322 s, max 23.752 s; the cold encoder setup took 75.226 s.

The [integrated operation matrix](evaluation/rg08_website_acceptance.csv) has 1,098 cells across 61 profiles, six operations and three prompt-language variants. It completed 669 grounded service requests with exact expected course extracts and locators, no incorrect course attribution or released source bundle. The remaining cells are 213 missing sections, 18 separate-pilot cells, 108 source holds and 90 limited-profile cells. Each language had 48 descriptions, 49 topics, five objectives, 47 outcome, 43 skills and 31 practical-activity successes among the 49 project-information profiles. Arabic activities now recognize attached definite articles. Exact verified Arabic renderings are reused when available, with the underlying source locator preserved. Some original-language excerpts remain necessary; full translation and focused/explanation coverage across all operations have yet to be independently validated.

The complete V4 Edge topics sweep covered all 61 courses. V5 adds the individually tested Islamic Culture source while retaining the other 60 course bindings. Warm V4 browser median was 0.287 s and p95 0.335 s among 60 warm cases. V5's projection reconstruction took 1.874 s; median warm course retrieval was 1.408 ms and p95 2.210 ms. These are local observations, not cross-device guarantees.

The [final browser acceptance](evaluation/rg08_project_information_browser_results.json) and [unified Advisor record](evaluation/rg08_unified_advisor_results.json) retain all attempts. Microsoft Edge 159.0.4402.70 at 1440×900 completed 40 distinct priority checks successfully after four initial probe failures. The original prerequisite assertion for NLP used an incorrect course ID and was corrected from the reviewed Catalog. Documented preparation, attached Arabic course names and Jordanian conditional completion needed routing corrections. A topics probe expected a translation bound to the description; the revised description probe verified that rendering. The final live journey passed CourseTree search, selection and Advisor context, all five Core statuses, two prerequisite gaps, recommendations, hypothetical OOP completion, shared-plan career screening, a compound Knowledge/Catalog/Core reply, Arabic recommendation and hypothetical, and plan opt-out. English and Arabic Ethics outcomes each returned the authorized pilot presentation with 12 items and one reference. No released source bundle was displayed.

Final regression passed **825 backend tests and 355 subtests** and **97 frontend tests across 15 files**. Lint, typecheck, compileall, pip check, production build and Pages build with 61 static Core demo results passed. The existing frontend chunk-size warning remains. The final running local website is `http://127.0.0.1:4194/` with backend port 8024. The [30-task tracker](evaluation/rg08_post_submission_progress.json) remains eight complete, 20 partially complete and two blocked. Academic quality, outstanding source rights, independent review and production readiness have further acceptance requirements.

Missing-cookie, cross-origin and wrong-host message requests returned 403. The system continues to withhold ordinary academic publication and restricted evidence. The six remaining source-owner actions, independent K2 and K3, publication permission, release approval and other-device/security acceptance remain open.

## 2026-12-18 V6 owner-associated coverage checkpoint

The project owner explicitly confirmed all six outstanding original-to-Catalog relationships for local informational study notes during the Final Knowledge Base Completion task on 2026-12-18. Each original was found in the existing owner-supplied archive, opened and matched its recorded SHA-256. Each corresponding active project PDF matched its existing metadata fingerprint. The new [version 4 reference manifest](metadata/rg08_reference_notes_v4.json) records the exact confirmation, source identity, separate historical identity, source/document format, fingerprints, approved content and page or section anchors. No Core, Catalog registration rule, strict index, evaluated selector, original file or historical review record has been changed.

| Canonical course | Verified local association | Remaining source limitations |
| --- | --- | --- |
| 0142337 Data Security | Owner PDF, historical 0135304, 2024/2025. Bilingual description, topics, numbered weeks, objectives, outcomes, skills and activities. | Official renumbering and prerequisite equivalence are unverified; the unnumbered midterm row remains unnumbered. |
| 0142338 Digital Image Processing | Exact owner DOCX, historical 0112356, 2023/2024. Bilingual description, topics, weeks, objectives, outcomes, skills and documented practical work. | Native DOCX objective locator is its educational-objectives section; rendered page numbers depend on the original rendering. Historical Visual Programming prerequisite stays separate. |
| 0142436 Machine Learning Applications | Exact owner PDF 0135445, Applications of Machine and Deep Learning, 2026/2027. Bilingual topics, applications, weeks, outcomes, skills and eight labs/project phases. | Expanded historical scope and category, official equivalence and separate objective details remain open. |
| 0142443 Computer Vision | Exact owner PDF 0135326, 2025/2026. Bilingual description, face-to-face progression, outcomes, skills and four corroborated CV labs. | Entire suspect asynchronous robotics table remains excluded. Instructor-confirmed replacement and official mapping remain open. |
| 0420101 Military Sciences | Exact visually inspected uncoded infographic. Bilingual purpose, general objective and third-edition textbook reference. | Full syllabus, defined outcomes, skills, weekly topics and formal source identity are unavailable. |
| 0420155 Law in Our Lives | Exact visually inspected uncoded screenshot. Bilingual description, thematic outline, outcomes and skills. | Detailed weekly schedule, tasks and resource list unavailable; another publisher document prints 040155, and formal mapping and category remain unverified. |

The new associate route checks original bytes, historical code/title where actually printed, exact active project PDF, metadata, review fingerprint and the requested educational section/page anchors. For native Data Security objectives it cites the original historical PDF page. Digital Image Processing objectives use the actual DOCX educational-objectives section without inventing PDF pagination. The screenshots' notes cite the corresponding project PDF pages. The local response describes the owner association and historical printed identity or uncoded status explicitly. The absence of formal university equivalence is retained. Project-only informational permission, independent academic review and public publication permission remain distinct.

### Coverage and engineering quality

V6 is a separate projection containing 399 records, 241 existing project PDF chunks plus 158 bilingual authored records bound to 22 references. It covers 55 educational project-information profiles and retains the separate Professional Ethics pilot. All **56/56 educational profiles** have at least one documented academic information path, and **5/5 limited profiles** are correctly handled. All 61 profiles were exercised in a fresh 61-case Microsoft Edge sweep. V5 and V6 have identical record contents outside the six added profiles. This does not establish that every operation has educational material.

The [source reconciliation](evaluation/rg08_project_source_reconciliation.csv) and [source-owner handoff](evaluation/rg08_source_owner_actions.csv) retain the formal review requirements. The [operation inventory](evaluation/rg08_project_information_coverage.csv) and [website matrix](evaluation/rg08_website_acceptance.csv) distinguish route availability from answer-quality scoring. The previous comparable six-operation application-service check increased from 669 to 756 grounded requests. The extended eight-operation routing check obtained 846 successes, 474 unavailable-section cells, 24 separate-pilot cells and 120 limited-profile cells.

The [frozen integrated engineering question specification](evaluation/rg08_integrated_engineering_cases.json) was written before scoring. Its SHA-256 on this checkout is `b7af80acf3c04331011df254cf80e848cbabb3d1dd7c99dee27206ca2b6c8017`. The [full integrated results](evaluation/rg08_integrated_engineering_results.json) exercise the actual application service and public response schema. The rubric independently checks exact course binding, location and content against the selected projection, requested operation, substantive response and requested language. It includes previously unseen paraphrases, focused explanations, all 56 courses in three language variants and separate negative and limited-profile controls. The first grading implementation misclassified short, valid topic phrases as invalid locators; the correction separates locator integrity from substantive coverage, retains the same questions and denominator, and preserves the initial failures. Routing corrections addressed attached Arabic conjunctions, short technical acronyms, topic names mistaken for multiple courses, multiple academic clauses, weekly topics, source-specific objectives, supported concept mentions and explicit unavailable sections. The last full score includes the verified Arabic concept-mention selection.

| Integrated engineering operation | Full | Partial | Unavailable |
| --- | ---: | ---: | ---: |
| Descriptions | 109 | 56 | 3 |
| Topics | 110 | 58 | 0 |
| Outcomes | 101 | 58 | 9 |
| Skills | 94 | 53 | 21 |
| Objectives | 14 | 10 | 144 |
| Weekly topics | 22 | 65 | 81 |
| Activities | 51 | 54 | 63 |
| Resources | 3 | 0 | 165 |
| Focused checks | 9 | 1 | 0 |
| **Educational total** | **513** | **355** | **486** |

There are 1,354 educational cases and 21 separate controls, with zero final failed or invalid-citation cases. All 15 limited-profile probes and all six unsupported-topic controls passed. The full educational rate is **37.89%**, with 59.10% full among the 868 cases providing some grounded evidence. The four primary description/topics/outcome/skills operations achieved 414 full, 225 partial and 33 unavailable of 672. English quality is 233 full of 454, Arabic 140 of 450, and Jordanian Arabic 140 of 450. Original-language excerpts and limited section detail contribute to the partial cases. These automated engineering outcomes are not independent academic judgments. Additional faithful translation and more complete source sections are required for the requested 90% comprehensive quality. The project has no authorization to invent missing objectives, activities, textbooks or weekly schedules.

The [historical benchmark](evaluation/rg08_frozen_engineering_results.json) was also freshly replayed on the unchanged evaluated index and selector before the final source-only latency optimization. It remains 17 PASS, 7 PARTIAL, zero FAIL, or 13/20 full educational passes, with 4/4 negative controls. Six existing scope ceilings (E5, B2, L5, S1, S2 and S3) are fixed by the frozen rubric. Thus the mathematical full-pass ceiling is 14/20 (70%) under the unchanged rules. R5 asks how inverted indexing works in query processing; the fixed Information Retrieval syllabus mentions the topic but does not provide the mechanism. The current Advisor now separately supplies verified course mentions and an attributed general explanation using a postings-list intersection example. This improves the student experience and leaves the historical R5 grading unchanged.

### Runtime and team-device handoff

V6 projection SHA-256 `2453c4d305d5e6117443b87aebac6bb97c8edbf3ccec474999ad201d8ea3591d`. The evaluated and recovered index, selector, strict 133-chunk projection and V2–V5 fingerprints were reverified. V2 through V6 reconstructed byte-identically on this checkout. The V6 private projection verification took 1.104 s, and warm course retrieval median/p95 measured 0.757/1.336 ms. The fresh 61-course Edge sweep measured warm median/p95 0.258/0.294 s. The complete integrated service matrix median/p95 was 0.0146/0.0325 s; one cold focused Ethics lookup took 113.220 s. A bounded exact source-only lookup subsequently achieved the same two permitted extracts and partial coverage in 4.735 s on a fresh process. Historical cold encoder setup took 63.367 s, and historical replay median/p95/max was 5.888/10.192/16.544 s.

The following startup commands select V6 on this device. Authorized teammates can use their own private directory and supply their absolute `-PythonPath`, `-BackendEnvironment`, `-EvaluatedIndex`, and `-DisplayManifest`. Obtain the exact eight owner-supplied originals privately (canonical names with recorded PDF, DOCX or JPEG extensions) and the separately permitted Ethics PDF/decision from the artifact custodian. The [acquisition helper](../../scripts/prepare_rg08_references.py) verifies the 22 documents, checks project bindings, refuses conflicting bytes and can acquire the 14 publisher references. Model and dependency settings follow the V5 instructions above. No keys or protected originals need to be committed.

```powershell
$rgPrivate = Join-Path $env:LOCALAPPDATA 'RegisterGuard-Private-RAG-1797458080721'
$rgPython = '..\RegisterGuard-Runtime\Scripts\python.exe'
$rgRefs = Join-Path $rgPrivate 'rg08-publisher-references-v4'
$rgIndex = Join-Path $rgPrivate 'rg08-project-information-v6.json'
& $rgPython -m scripts.prepare_rg08_references --destination $rgRefs --reference-version 4
# If missing owner originals, pass --originals with a private directory containing the exact canonical filenames.
& $rgPython -m src.knowledge.rg08_project_information --out (Join-Path $rgPrivate 'rg08-project-information-v6-reproduced.json') --publisher-references $rgRefs --reference-version 4
# In separate terminals:
.\scripts\start-registerguard-local.ps1 backend -BackendPort 8024 -FrontendPort 4194 -ProjectIndex $rgIndex -ReferenceDirectory $rgRefs
.\scripts\start-registerguard-local.ps1 frontend -BackendPort 8024 -FrontendPort 4194
.\scripts\start-registerguard-local.ps1 verify -BackendPort 8024 -FrontendPort 4194
```

Rollback uses separate free loopback ports with `-ProjectIndex (Join-Path $rgPrivate 'rg08-project-information-v5.json') -ReferenceDirectory (Join-Path $rgPrivate 'rg08-publisher-references-v3')`. Older V2–V4 and evaluated-only configurations remain supported. Reproduce the frozen engineering matrix with `python -m scripts.evaluate_rg08_integrated --projection <private V6> --references <private reference directory> --evaluated-index <evaluated index> --display-manifest <authorized pilot decision> --output <new private JSONL>`. The team-device checklist is to verify original hashes and artifact pins, reconstruct the index, confirm same-origin health/readiness and pending release, exercise source-bound Arabic/English content and unsupported controls, run the normal backend and frontend gates, and review the independent academic and production release requirements. Cross-device execution remains pending.

Live requests with a missing cookie, cross-origin or wrong host were rejected with 403. An invalid schema returned 422 and an oversized request 413. Local project projection is rejected in proxy mode. The full regression after the source-only optimization passed 833 backend tests and 355 subtests. The frontend passed 97 tests across 15 files; lint, typecheck, compilation, dependencies, production and Pages static builds passed. The existing bundle-size warning remains. Formal content publication remains `review_pending`, with local informational messaging available.

The [V6 browser record](evaluation/rg08_project_information_browser_results.json) preserves all 61 fresh Edge results. The [unified Advisor record](evaluation/rg08_unified_advisor_results.json) records 47 distinct final priority passes (49 attempts, with two initial description assertions corrected to match the actual requested section), including the final limited-profile, Arabic concept, English Ethics outcome and focused pilot rechecks. The warm focused Ethics browser reply took 0.330 s. The final CourseTree, Planner/Core five-course scenario, prerequisite gaps, career screening, compound content and registration reply, Jordanian recommendation and hypothetical completion, and plan opt-out journey passed. Microsoft Edge 159.0.4402.70 used a 1440×900 viewport. The final local runtime remains available at `http://127.0.0.1:4194/` with backend port 8024.

The [30-task tracker](evaluation/rg08_post_submission_progress.json) now has 10 complete, 18 partial and two blocked tasks. Local course coverage and engineering citation isolation are complete. Operation-specific source gaps, verified multilingual completeness, formal historical identity, K2/K3, production approval and another team member's independent device acceptance remain open. The final implementation commits are `8f7ebae`, `71c0627` and `91aebc8`. The branch is prepared for controlled team review; the 90% comprehensive educational-quality target and release requirements are still outstanding.
