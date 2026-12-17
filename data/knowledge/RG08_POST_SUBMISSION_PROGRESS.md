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
- Edge verified Catalog, the five-course Core scenario, shared prerequisites, recommendations, hypothetical completion, opt-out, English-to-Arabic context and unsupported-topic abstention with no academic references. Readiness reported verified Knowledge, available messaging and `review_pending`. The current runtime has zero local display scopes.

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
