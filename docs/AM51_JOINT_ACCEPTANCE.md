# AM-51 joint MVP acceptance

> **Historical acceptance package:** These J01–J24 procedures and provider observations predate the AM-81 OpenAI migration. Keep the IDs as regression references, but use the current LA/LR matrix and Luna migration plan for provider setup and present acceptance status. Older Ollama/DeepSeek notes are not runtime or fallback instructions.

Use this package to run the existing release boundary and establish whether an academic request actually reached RG08. The 24 identifiers expand the grouped checklist in [AM-51 Task 03](AM51_RG08_TASK03_COMPLETION.md#runtime-and-joint-test-checklist).

- [J01–J24 expected inputs and outcomes](../data/knowledge/evaluation/am51_joint_acceptance_cases.json)
- [Blank results template](../data/knowledge/evaluation/am51_joint_acceptance_results_template.json)
- [Sanitized results from Khaled's run](../data/knowledge/evaluation/am51_joint_acceptance_local_20261215.json)

For the adopted tree, start with the [AM-60 adoption results](#am-60-selector-adoption). Earlier test-tree and experiment sections preserve their original results.

## Exact test tree and release boundary

The combined checkout starts at integration `e486027086b741850b2a102e11297d5fc58edb3b`. PR #30 is merged at `e6674c3652daf2a3a0486fb1706a3d768aa052f1`. The run applied PR #31's original S04 delta at `a226e888579cb756956278450a32e754794ad76a` over the latest S08 integration. Before delivery Abdullah synchronized his draft to `bd782bdca6cda565e459f60d961d87a34b6f8897`. Git verified that its tree exactly matches the tested combined tree `60263fc27fd1d5c11af6e491660097048aa42c88`. Its only delta relative to integration is the three S04 CourseTree files. With Ammar's coordination, use a detached local test worktree at this already combined head or use the same tree after reviewed integration.

In an authorized disposable checkout, reproduce the current combined tree with `git worktree add --detach $testDir bd782bdca6cda565e459f60d961d87a34b6f8897`. Check its tree with `git -C $testDir rev-parse 'HEAD^{tree}'`. The following PowerShell commands also reproduce the original uncommitted overlay from an integration checkout.

    git diff --binary --output="$env:TEMP/rg-am51-pr31.patch" 41b10e4a66a09ea23135d68e87dc2e5b04b4ab70 a226e888579cb756956278450a32e754794ad76a
    git apply --check --index "$env:TEMP/rg-am51-pr31.patch"
    git apply --index "$env:TEMP/rg-am51-pr31.patch"
    git write-tree
    git diff --cached --check

The gateway reads an exact seven-digit course ID from S04 navigation state and forwards it on each request for that entry. The API supplies it to LangGraph only on the current invocation. J14 deliberately omits the field in a subsequent API request. The course-specific gateway still sends it when the user stays on that same entry. The release gate currently keeps the browser composer disabled. An authorized API client exercises the review boundary without changing that gate.

## Runtime artifact manifest

| Item | Verified on the combined tree |
| --- | --- |
| File | `rg08_full_index.json` from the existing authorized owner backup documented in the [RG08 handoff](../data/knowledge/RG08_API_HANDOFF.md) |
| Index expected SHA-256 | `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` |
| Index verified SHA-256 | `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` |
| Selector | `src/knowledge/rg08_retrieval_first_probe.py` |
| Selector expected and verified SHA-256 | `f299e258ef2bb4457e5874299bfecf6307695ddf109cb645c42504f3d97512e6` |
| Compatible setup | Python 3.11, project/RG08 requirements, documented sentence-transformers range `>=3,<6`, Ollama `qwen3:4b`, E5 `intfloat/multilingual-e5-small` |
| Transfer | AM-69 confirms project use. Transfer and redistribution require scope-specific authorization. The artifact stays in the owner environment. Use an authorized single-machine joint run with the credential owner entering their existing configuration locally, or obtain source-owner permission for a controlled transfer first. |

## Abdullah's PowerShell setup

Use the existing project venv. Coordinate package changes with Ammar. This run's venv had Python 3.11.15, PyMuPDF 1.28.2, pytest 8.4.2, FastAPI 0.167.0, LangGraph 1.2.19, and sentence-transformers 6.3.0. Both real pins and `pip check` passed and E5 initialized on that observed setup. **6.3.0 is outside the documented range**. Reproduce with the documented range below and record the package versions. If an existing shared venv is outside the range or pip reports a conflict, keep it intact and have Ammar coordinate the compatible environment.

    & .\.venv\Scripts\Activate.ps1
    python --version
    python -c "import sys; assert sys.version_info[:2] == (3,11); assert sys.prefix != sys.base_prefix"
    python -m pip install -r requirements.txt -r requirements-rg08.txt "sentence-transformers>=3,<6"
    python -m pip check
    python -m pip show sentence-transformers PyMuPDF
    ollama --version
    ollama list

If the approved local Ollama service is stopped, run `ollama serve` in its local terminal. If the model is absent, provision it with `ollama pull qwen3:4b`. The first E5 load needs access to the approved model cache or upstream model. These commands check loopback and initialize the same embedding library.

    (Invoke-RestMethod http://127.0.0.1:11434/api/tags).models.name
    python -c "from sentence_transformers import SentenceTransformer; m=SentenceTransformer('intfloat/multilingual-e5-small'); print('E5 dimension',m.get_sentence_embedding_dimension())"

Choose the authorized local index file. Verify both hashes before starting the process. The selector fingerprint in this setup block is for the adopted tree. For historical runs use the corresponding checkout and selector fingerprint. Recover the exact evaluated bytes from the owner if verification fails.

    $env:RG08_INDEX = (Resolve-Path $authorizedIndexFile).Path
    $index = (Get-FileHash -Algorithm SHA256 $env:RG08_INDEX).Hash.ToLowerInvariant()
    $selector = (Get-FileHash -Algorithm SHA256 src/knowledge/rg08_retrieval_first_probe.py).Hash.ToLowerInvariant()
    if ($index -ne '5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf' -or
        $selector -ne 'cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f') { throw 'RG08 pin mismatch' }

Reuse the already authorized DeepSeek configuration on the credential owner's machine. The backend loads the local git-ignored project `.env` or existing process environment. Check presence through readiness and do not include secret values in commands, logs or artifacts. Start each service on loopback. Vite proxies `/api` to port 8000.

    python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
    # In a separate terminal with the same checkout
    Set-Location frontend
    npm ci
    npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
    # In a third terminal
    Invoke-RestMethod http://127.0.0.1:8000/api/v1/advisor/readiness

For the positive session require `status=configured`, `deepseek=configured`, `knowledge=verified` and `content_release=review_pending`. Use the deterministic paths where they apply. Keep public academic release disabled.

## Execute and record

1. Read the case file in ID order. For each API scenario start with no conversation unless explicitly reusing the response's ID. Substitute `$conversation1` in follow-up bodies locally. Preserve omission versus explicit null. Use the browser only for the gated navigation assertions and fixtures for approved rendering.
2. For API requests POST the specified JSON objects to `http://127.0.0.1:8000/api/v1/advisor/message`. A short PowerShell example follows. Record HTTP status, kind, allowed field names, and same/different conversation as a boolean. Do not persist raw conversation IDs.
3. Abdullah verifies actual routes in the process. A local test-only observer at the real Knowledge query boundary can delegate to `KnowledgeAPI.query` and increment counters for the resolved course, language, status, candidate count and technical count. Negative cases require zero calls when specified. The live API should keep the default safe response shape. Do not log the question, response body, graph state, evidence, private source ID or credential. A public review with no observed Knowledge call does not satisfy an academic routing scenario.
4. At J15–J17 compare fresh graph Core results with the direct eligibility endpoint using only explicit synthetic completed courses and the desired course. Clarify missing facts and preserve the API's review rule for positive unverified conversational eligibility.
5. J19–J22 use the identified real negative controls and named tests. For J20 use a temporary missing file, a temporary invalid index and a process-local closed loopback port with no Ollama service interruption. Keep synthetic approval/citation fixtures out of the running application.
6. At J24 open `http://127.0.0.1:5173/workspace/tree`. In each language search for `0114150`, press Enter, follow Ask AI Advisor, and verify the route-state course ID and Arabic RTL. In developer tools observe readiness `review_pending`, zero POSTs to `/advisor/message`, a disabled composer and Send control, and no transcript or citation cards. The fixture verifies positive and hostile citation examples separately. Use S04 → S08 checks without changing release settings.
7. Copy the blank template, set the exact tree and time, mark each scenario PASS, FAIL, BLOCKED or NOT RUN, and attach only a sanitized outcome and reference. A successful lower-layer check does not pass a scenario whose required live upper layer remains unexecuted.

    $case = (Get-Content -Encoding UTF8 data/knowledge/evaluation/am51_joint_acceptance_cases.json -Raw | ConvertFrom-Json).scenarios | Where-Object id -eq 'J01'
    $body = $case.input[0] | ConvertTo-Json -Depth 5 -Compress
    $response = Invoke-WebRequest -UseBasicParsing -ContentType 'application/json' -Method Post -Body ([Text.Encoding]::UTF8.GetBytes($body)) -Uri http://127.0.0.1:8000/api/v1/advisor/message
    $reply = $response.Content | ConvertFrom-Json
    [pscustomobject]@{ Status = $response.StatusCode; Kind = $reply.kind; Fields = ($reply.PSObject.Properties.Name -join ',') }

A local Knowledge smoke can use the same pinned index independently of DeepSeek.

    @'
    import os
    import socket
    import tempfile
    from pathlib import Path
    from src.knowledge.rg08_api import INDEX_SHA256, KnowledgeAPI
    from src.knowledge import rg08_full_generation_probe as generator
    from src.knowledge.rg08_source_verification import load_pinned_index
    from src.knowledge.rg08_evidence_validation import validate_evidence
    path = Path(os.environ["RG08_INDEX"])
    index, _ = load_pinned_index(path)
    api = KnowledgeAPI(path)
    def check(label, course, question, language):
        reply = api.query(course, question, language)
        verified = sum(validate_evidence(Path.cwd(), index, course, item, index_sha256=INDEX_SHA256)
                       ["technical_integrity"] == "verified" for item in reply["evidence"])
        assert reply["answer"] == "" and reply["student_facing"] is False
        print(label, reply["status"], len(reply["evidence"]), verified)

    check("J01", "0114150", "Does course 0114150 cover intellectual property and professional ethics?", "en")
    check("J02 broad", "0114150", "\u0634\u0648 \u0645\u0648\u0627\u0636\u064a\u0639 \u0645\u0627\u062f\u0629 0114150\u061f", "ar")
    check("J02 narrow", "0114150", "\u0645\u0627 \u0627\u0644\u0645\u0648\u0636\u0648\u0639\u0627\u062a \u0627\u0644\u0645\u0630\u0643\u0648\u0631\u0629 \u0641\u064a \u0648\u0635\u0641 \u0645\u0642\u0631\u0631 0114150\u061f", "ar")
    check("J10", "0114150", "Compare this course with 0142211 and say which has more programming topics.", "en")
    check("J15", "0114150", "Am I eligible to register for 0114150?", "en")
    check("J16", "0114150", "\u0647\u0644 \u0623\u0646\u0627 \u0645\u0624\u0647\u0644 \u0644\u0644\u062a\u0633\u062c\u064a\u0644 \u0641\u064a 0114150\u061f", "ar")
    check("J17", "0114150", "What topics are taught and can I register for 0114150?", "en")
    check("J18", "0114150", "Which sourdough baking temperatures does this course teach?", "en")
    check("J19", "0112110", "Which topics does Discrete Mathematics cover?", "en")
    check("limited", "0142451", "What topics does this course cover?", "en")
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "invalid.json"
        bad.write_bytes(b"{}")
        for recovery_index in (Path(tmp) / "missing.json", bad):
            r = KnowledgeAPI(recovery_index).query("0114150", "What topics are taught?", "en")
            assert not r["answer"] and not r["evidence"] and r["student_facing"] is False
            print("J20 index", r["status"])
    # Reserve an unused local port without listening. Change only this process.
    with socket.socket() as unavailable:
        unavailable.bind(("127.0.0.1", 0))
        generator.LOCAL_URL = f"http://127.0.0.1:{unavailable.getsockname()[1]}/api/generate"
        check("J20 generator", "0114150", "Which topics are taught?", "en")
    '@ | python -

Focused verification on the combined tree:

    python -m pytest -q tests/test_rg08_core_routing.py tests/test_rg08_evidence_validation.py tests/test_agent_knowledge_graph.py tests/test_agent_am51_grounded_review.py tests/test_web_api.py
    Set-Location frontend
    npm run test:unit -- CourseTree.test.tsx Advisor.test.tsx ApprovedSources.test.tsx advisorGateway.test.ts App.test.tsx

Full verification: from the root run `python -m pytest -q -rs`, `python -m compileall -q src tests`, `python -m pip check`, and `git diff --cached --check`. From frontend run `npm run test:unit`, `npm run typecheck`, `npm run lint` and `npm run build`.

## Sanitized evidence references

| Ref | Actual observation |
| --- | --- |
| K1 | Real English J01 returned three verified pending candidates, blank answer, nonpublic flag. Cold runtime took 75.47 s. |
| K2 | Broad explicit Arabic J02 returned zero evidence, both directly and through real LangGraph. A narrower Arabic course-description prompt using the same ID returned three verified pending candidates. Neither disclosed an answer. |
| K3 | Unsupported, cross-course and excluded-source controls executed. J19 returned three candidates, zero technical passes. English, Arabic, and mixed registration questions returned `core_only`. Limited `0142451` returned `profile_only`. All responses stayed internal and blank. |
| K4 | Missing/invalid index and unavailable loopback generation returned `no_index`, `invalid_index`, and `generation_unavailable`, with zero evidence. |
| G1 | Real LangGraph selected-course J03 and J04 called the pinned KnowledgeAPI once each and returned `blocked/review_required`. Three technically verified candidates per call. No evidence in returned graph state. The broad Arabic explicit request also reached Knowledge and handled its no-evidence outcome. |
| A1 | Real readiness reported Knowledge verified, DeepSeek missing and release review_pending. The HTTP message request yielded `503` with only `detail`. Positive configured HTTP was not run here. |
| B1 | Actual Edge in both languages reached S08 through course `0114150`. Both composers and Send buttons were disabled. Arabic was RTL. Two readiness requests returned 200 and no message POST, transcript or citation card was observed. |
| T1 | Combined-tree focused and full test suites. Fixtures distinguish API shape, Agent graph behavior and renderer assertions from live service results. |

The combined tree passed 197 focused Python and 48 focused frontend tests. Full regression passed **613 Python tests, zero skipped**, and **79 frontend tests**. Typecheck, lint, build, compileall, pip check and staged Git whitespace checks passed. Vite reported a 726.83 kB minified bundle advisory. The package check verified all 24 IDs and 23 API bodies, including the expected structural rejection for J08's numeric ID.

Full scenario dispositions are **5 PASS, 1 FAIL, 18 BLOCKED, 0 NOT RUN**. J19–J22 and J24 passed at their specified layers. J02 failed its broad Arabic candidate expectation while safely returning no evidence. J01 and J03–J18 plus J23 still need their configured live API portions. J02 also needs its configured API portion. The report retains both Arabic observations and the verified lower-layer checks.

The staged combined tree leaves Core and the evaluated Knowledge bytes unchanged. The approved corpus state stays at 133 technically verified and 353 blocked items with zero approved public sources. Independent title and claim review, held-out evaluation, source-sharing and redistribution rights, and the release decision remain with the named owners. Khaled owns the pinned local runtime and pending J02 reproduction. Abdullah owns the remaining correlated live Agent runs and Ammar leads the configured API/browser acceptance and final closure. After-MVP work has not started.

## J02 remediation and dependency verification

The first run above remains the historical record. The exact J02 input is “شو مواضيع مادة 0114150؟” and still expects same-course evidence pending review on the active pin. The narrower Arabic wording and the English controls are diagnostic probes. They do not replace J02 or count as new joint scenarios.

At delivery, integration advanced to `0a38a8af75de6619a723aba904190504f2a17748` with changes limited to the roadmap and integration checklist. PR #31 remains draft and unmerged at `bd782bdca6cda565e459f60d961d87a34b6f8897`. The historical combined tree and counts above are unchanged. Before the joint session, have Ammar confirm the approved combined snapshot against these refreshed refs.

The controlled comparison used the two verified pins, the same local Ollama 0.40.22 service with `qwen3:4b`, and the same `intfloat/multilingual-e5-small` model. It exercised the real KnowledgeAPI and observed the existing selector's retrieval counts and stage decisions. The original input was also replayed through real LangGraph on the baseline. Diagnostics retain status, counts, order comparison and stage decisions only. Private excerpts and prompts stay in the local process.

| Probe | Existing 6.3.0 | Isolated 5.7.0 |
| --- | --- | --- |
| Exact J02 | Direct and real graph both returned `no_supported_evidence`, zero evidence | Direct returned `no_supported_evidence`, zero evidence |
| Narrow Arabic course-description question | `evidence_review_pending`, 3/3 technically verified | `evidence_review_pending`, 3/3 technically verified |
| English broad equivalent: “What topics does course 0114150 cover?” | `evidence_review_pending`, 3/3 technically verified | `evidence_review_pending`, 3/3 technically verified |
| English narrow equivalent: “What topics are listed in the description of course 0114150?” | `evidence_review_pending`, 3/3 technically verified | `evidence_review_pending`, 3/3 technically verified |

For exact J02, LangGraph passed course ID `0114150`, language Arabic and the original question unchanged. Normalization kept the seven-digit ID, and the pipeline recognized one academic question part without Core or logistics intent. Hybrid retrieval supplied all seven indexed chunks for that course. Selection completed on the first attempt with three verbatim excerpts. Relevance review completed on its first attempt and rejected the selection in all three exact-input runs. No excerpts reached the technical validator on that path. Nothing timed out or failed response validation. The internal result was blank and nonpublic in all runs.

Both dependency stacks built E5 embeddings with shape 486 × 384 and returned the same ordered retrieval pool for each of the four inputs. The broad and narrow Arabic phrasings used different ordering within the identical seven-chunk pool. The narrow Arabic run returned three verified excerpts in both stacks, with one distinct source chunk on 6.3.0 and two on 5.7.0. Those chunks were already in the original J02 pool. A separate automated semantic check marked one of the narrow excerpts a `supported_candidate` for the original question. This and the English controls indicate relevant indexed material exists, while full support for the broad original wording remains unapproved. The reproducible observed cause is a rejection in the pinned selector's relevance review for this wording and selected evidence. The exact question and its expected candidate status stay unchanged. **J02 remains FAIL.** The configured HTTP check remains blocked.

A private diagnostic replay on the 6.3.0 baseline held all three excerpts selected for the narrower Arabic control fixed and changed only the review prompt's question field to the exact original J02 wording. The same relevance reviewer accepted both wordings with those excerpts. Together with the same-course retrieval pool, this isolates the observed failure to the selector's choice of excerpts for J02. The diagnostic replay never went through publication or replaced the actual J02 result.

Any remedy that changes which excerpts are selected or accepted would change the evaluated selector's behavior. Preserve the active pins. For Ammar's review, propose a separate versioned selector experiment that compares the baseline with an Arabic phrasing or excerpt-ranking adjustment, keeping the final whole-question relevance and technical checks in force. Measure the exact J02 request, the Arabic and English controls above, reviewer-authored Arabic paraphrases, unsupported and cross-course negatives, Core-only routing, and public non-disclosure. Keep independent questions and judgments separate from tuning. Require approved acceptance criteria, release checks and a separately recorded candidate pin before promoting any change. This package proposes the evaluation and leaves the selector and index unchanged.

The tested runtime comparison changes only the embedding wrapper. It preserves the existing working 6.3.0 venv. An isolated Python 3.11.15 child venv imports 5.7.0 from its own site-packages and uses the original environment as a read-only dependency source for this comparison. Both `python -m pip check` invocations passed. This is a compatibility check for the exact tested stack and these probes. It does not establish equivalence across every version in the documented range.

| Package | Existing runtime | Isolated comparison |
| --- | --- | --- |
| Python | 3.11.15 | 3.11.15 |
| sentence-transformers | 6.3.0 | 5.7.0 |
| transformers | 5.24.1 | 5.24.1 |
| torch | 2.15.0 | 2.15.0 |
| numpy | 2.4.6 | 2.4.6 |
| huggingface-hub | 2.4.0 | 2.4.0 |
| scikit-learn | 1.9.1 | 1.9.1 |
| PyMuPDF / pytest | 1.28.2 / 8.4.2 | 1.28.2 / 8.4.2 |
| FastAPI / LangGraph | 0.167.0 / 1.2.19 | 0.167.0 / 1.2.19 |
| protobuf / Pillow | 7.36.2 / 13.0.0 | 7.36.2 / 13.0.0, inherited |

On a machine with the listed baseline already installed, reproduce the isolation without modifying that venv. Set `$baselinePython` to its Python executable and `$comparisonDir` to a new local directory. Use the exact tested package version for the comparison.

    & $baselinePython -m venv $comparisonDir
    $comparisonPython = Join-Path $comparisonDir 'Scripts/python.exe'
    $baselineSite = & $baselinePython -c "import sysconfig; print(sysconfig.get_path('purelib'))"
    $comparisonSite = & $comparisonPython -c "import sysconfig; print(sysconfig.get_path('purelib'))"
    Set-Content -LiteralPath (Join-Path $comparisonSite 'rg08-readonly-baseline.pth') -Encoding ascii -Value $baselineSite
    & $comparisonPython -m pip install --ignore-installed --no-deps 'sentence-transformers==5.7.0'
    & $comparisonPython -m pip check
    & $comparisonPython -c "import importlib.metadata as m; assert m.version('sentence-transformers') == '5.7.0'"

Use `$comparisonPython` in place of `python` in the pin and smoke procedure. In a newly provisioned environment without that baseline, use the project's dependency resolver and Ammar's approved dependency set. Verify package versions, pip check, E5 initialization, and the Arabic/English smoke before trusting the environment.

### Authorized runtime choices for the joint session

**A. Abdullah's machine after authorized internal transfer.** Obtain scope-specific source-sharing permission first. Receive the exact file through the approved internal channel, keep it outside Git, and check both hashes. Provision the documented embedding dependency and models, verify E5 and Ollama, then use the existing local DeepSeek configuration. Send only sanitized readiness and scenario outcomes.

**B. Khaled's authorized machine without artifact transfer.** Keep the index in place. The credential owner configures the existing approved DeepSeek credential locally using the established private mechanism. Khaled verifies the pinned Knowledge runtime and controls. Abdullah verifies the Agent call and route counts. Ammar verifies the actual public API boundary and coordinates browser checks. Use loopback only.

For either path require `configured`, `deepseek=configured`, `knowledge=verified` and `content_release=review_pending` in readiness and inspect the loopback model list. Record J02's exact input and diagnostics separately. Use authorized direct API calls for configured joint cases and leave the browser composer gated. An observed `200/review` needs correlated Knowledge call evidence when that scenario requires retrieval.

## AM-60 post-integration and selector experiment (historical)

AM-60 starts from integration `ee692fe5047de94112ce61f643857d29eb376bf6`. PR #31 is merged at `a1f24b5f61719506effe6df91900c8a5cc13fd74` and PR #32 at `c18d37312bef92a52c6333ccafee17dff4cdc52f`. The earlier Khaled run and the team's separate pre-PR #32 live run (**14 PASS, 10 FAIL**) are historical. The ten failures were J01, J02, J05, J06, J11, J12, J13, J14, J18 and J23. The historical snapshots and 24 scenario inputs remain separate from the AM-60 observations.

The offline candidate preserves the original question, exact pinned pool, evidence locator fields and the original relevance review prompt. It runs only after the baseline reviewer rejects a single, recognized standalone course overview in Arabic or English. It tries one selection with instructions to favor complementary topic descriptions or learning outcomes, then sends those excerpts to the unchanged reviewer. The recovery path also requires every excerpt to pass the existing technical validator. It keeps the baseline rejection if selection is empty, invalid, unsupported, unavailable or exceeds its budget. At most two additional model calls are made. No active code imports or configures the candidate.

Shortlisting fewer chunks could discard valid topic coverage. Rewriting or translating the question could change its meaning. An always-on ranker or repeated generation could change successful paths and increase latency. The conditional second selection is smaller and leaves successful, unsupported, Core, mixed, profile-only and unavailable routes on their baseline path unless an eligible overview reached an actual relevance rejection.

### Comparative development protocol

The criteria and 23-case manifest were written before live candidate results. The exact J02 input is read from the original joint cases, and the two English and narrower Arabic variants act as controls. B133 uses its historical course and wording. Both arms use identical pinned index bytes, E5 embeddings, course mapping and Ollama configuration. The comparison shares each real baseline run with the candidate, since the candidate's first pass is that same baseline. Its reported time is baseline time plus recovery time, excluding initial E5 setup reported separately. Success requires all three exact J02 trials, no new unsupported acceptances, no lost baseline positives, exact locators, the private boundary, and the two-call budget. Acceptance is a development finding, with independent relevance and release decisions still pending.

    python -m src.knowledge.rg08_am60_evaluate --index $env:RG08_INDEX --cases data/knowledge/evaluation/am60_selector_cases.json --joint data/knowledge/evaluation/am51_joint_acceptance_cases.json --out $sanitizedReport
    python -m pytest -q tests/test_rg08_am60_experiment.py tests/test_rg08_retrieval_first_probe.py tests/test_rg08_api.py tests/test_agent_knowledge_graph.py tests/test_agent_am51_grounded_review.py tests/test_web_api.py

For the exact environment and provisioning, use the tested 5.7.0 manifest above. The runner rechecks both active pins and records the distinct candidate-file fingerprint, dependency versions, E5 shape, review stages, elapsed time and model counts. No prompt, private chunk ID, model output, source path or excerpt is printed to the report. The production selector byte hash and release gate remain intact.

### Measured paired result

The AM-60 experiment SHA-256 is `08ece47c58689c9ea6c1f071c53a80a42c81a88eca2eafd32eb389f367c85d3e`. Both arms verified the exact index `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` and active selector `f299e258ef2bb4457e5874299bfecf6307695ddf109cb645c42504f3d97512e6`. Python 3.11.15 used sentence-transformers 5.7.0, transformers 5.24.1, torch 2.15.0, NumPy 2.4.6 and PyMuPDF 1.28.2. Ollama 0.40.22 served qwen3:4b with the selector's existing temperature-zero and generation settings. The E5 matrix initialized at 486 × 384. Its cold initialization took 189.4 seconds in this run and was timed separately. Pip check passed.

| Paired check | Active baseline | Experimental recovery |
| --- | --- | --- |
| Exact J02, three runs | 0/3 met goal. Every run retrieved 7 same-course chunks, successfully selected 3 excerpts, then rejected that selection at relevance review. | 3/3 met internal candidate goal. Every run recovered 3/3 technically verified excerpts from sections 02 and 03. |
| Narrow Arabic and both English controls | Each returned 3/3 technically verified | Same outcomes, no recovery calls |
| Arabic development positives including three J02 trials | 2/7 | 5/7 |
| English development positives | 5/5 | 5/5 |
| All development goals | 20/25 | 23/25 |
| Unsupported, cross-course, cross-domain, ambiguous and partial controls | 0 candidate acceptances in 6 | 0 candidate acceptances in 6 |
| Unmapped and hash-conflict controls | 0 technically verified; hash-conflict produced 3 internal candidates that all failed technical validation | Same. Unmapped recovery also abstained. |
| Core, mixed, limited-profile and unavailable generator | Correct safe outcomes | Same without recovery calls |
| Same-course isolation, blank answer and private flags | 25/25 | 25/25 |
| Total model calls, median case latency | 40, 6.94 seconds | 50, 7.83 seconds |
| J02 model calls and measured seconds | 2 per case; 15.750 / 6.156 / 5.438 seconds | 4 per case; 24.640 / 13.531 / 12.813 seconds |

Arabic Calculus and National Education topic probes still abstained in both arms. The retry on Calculus was rejected by the existing reviewer. No existing positives were lost in this sample. Synthetic checks covered malformed selection and review replies, cross-course replay, outages, and changed source bytes. The live closed-port probe had no candidate. This is a paired development sample, and the exact J02 input was a known target. It is suitable for review of an inactive candidate. A broader exact-candidate benchmark, independent bilingual review and Ammar's explicit approval are required before considering a production selector change.

### Browser and regression on the post-PR #32 tree

Headless Edge 159.0.4402.55, 1440 × 900, opened `/workspace/tree` in English and Arabic. A real pointer click over the visible `0114150` tile's hit target left its selection button unpressed in both languages. This happened before an Advisor request, and there were no uncaught JavaScript exceptions in the observed browser run. Searching for `0114150`, pressing Enter and following the handoff worked in both languages. S08 preserved the seven-digit ID, showed disabled composer and Send controls under `review_pending`, and showed no transcripts or citation cards. No browser message POST was made. Abdullah and Ammar own the canvas pointer issue. Authorized direct API checks remain available for the backend path after configuration.

The focused baseline suite passed 209 tests and the corrected experiment suite passed 23. Full Python regression passed 646 with zero skips. Frontend passed 84 with `npm run test:unit -- --maxWorkers=2` after the first concurrent run timed out in five frontend tests under load. The first Python run used an incomplete synthetic profile fixture, which was corrected before the passing runs. Typecheck, lint, build, Python compileall, dependency consistency and whitespace checks passed. The production build reported the 748.21 kB advisory.

### Current joint scenario results

The production path remains on the active selector. All 23 API request bodies for J01–J18 were exercised through FastAPI locally. DeepSeek was missing in readiness, so the actual public POSTs returned `503` with only `detail`, except the J08 numeric field, which returned the expected structural `422`. Separately, the real Advisor server function used a warmed, verified KnowledgeAPI shared inside the diagnostic process and ran the merged LangGraph. The observer logged only course, language, status and technical counts. The real server response schema projected only `conversation_id`, `kind` and `text`. These layer checks preserve the readiness gate and are distinct from configured public HTTP 200 acceptance.

| Scenarios | AM-60 observation and joint status |
| --- | --- |
| J01 | Real English Agent call reached `0114150`, 3/3 verified, review projection. Configured HTTP blocked. |
| J02 | Correct Arabic route and course, seven retrieved, selection completed and relevance rejected. Active **FAIL**. Offline experimental J02 goal passed 3/3. Configured HTTP blocked. |
| J03–J04 | Selected English and Arabic course both reached real Knowledge, 3/3 verified each, review projection. Configured HTTP blocked. |
| J05–J08 | Server function clarified omitted/null/invalid context without querying Knowledge. Numeric J08 also returned actual HTTP 422. Configured HTTP portions blocked. |
| J09–J11 | Explicit ID took precedence in J09; conflicting deictic, multi-course and ambiguous requests clarified without querying Knowledge. Configured HTTP blocked. |
| J12–J14 | New conversation was isolated, explicit follow-up reused the right conversation, and omitted selected context did not inherit a prior hint. Configured HTTP blocked. |
| J15–J17 | Real Knowledge core-only controls had no evidence. The unconfigured server function produced review and did not call Knowledge. Live configured Core route acceptance remains blocked. |
| J18 | Exact unsupported request reached real Knowledge for `0114150`, returned `no_supported_evidence` and zero candidates, then projected review. Configured HTTP blocked. |
| J19–J20 | Pass at their specified layers. Live excluded source yielded three internal candidates with zero technical passes. Closed generator, missing and invalid index produced controlled fallback; fixture/runtime cases disclosed no drafts or sources. |
| J21–J22 | Pass at their specified synthetic layers. Stale approval, invalid locator, unapproved mapping and unsafe link could not produce valid citations. |
| J23 | Real J01/J02/J03/J04/J18 calls were correlated with the observed server-function review and exact projected schema. The actual endpoint's configured 200 response remains blocked. |
| J24 | Pass for the original keyboard-select and gated navigation path. The separate canvas pointer failure remains with frontend owners. |

The current active joint totals are **5 PASS, 1 FAIL, 18 BLOCKED, 0 NOT RUN**. The experimental candidate is offline, so the 24 integrated scenarios were **NOT RUN** with the experiment. Its separate 25-run development outcome is 23 pass / 2 fail; the same active selector comparison is 20 pass / 5 fail. There is no authorized configured joint result on this machine. Each of the 24 rows, its owner, actual subchecks and historical counts remain in the results JSON.

**Historical owner decision before adoption.** At this stage Khaled had an inactive experiment and reproducible J02 evidence. PR #33 later merged the adopted selector. Abdullah should verify the configured Agent calls, conversation isolation and the canvas click path. Ammar should confirm the exact combined tree, coordinate the authorized credential and browser session, and decide whether to authorize a draft PR for the candidate. Keep the original selector active until a separately approved benchmark and independent review cover the exact candidate. The shared session should use the already authorized index on the chosen machine. Verify pins, model process and readiness before the HTTP run and correlate each required Knowledge call with its public reply. Keep the current academic release state and composer gate.

## AM-60 selector adoption

The feature uses integration base a946ace9ce883b3b00bd00335521dcb082da61c9, which includes Ammar's import of the earlier offline package and PRs #31 and #32. KnowledgeAPI now calls the evaluated recovery entry point in the pinned selector. In exact J02 the first pass retrieved seven same-course chunks. The relevance reviewer rejected the three initially selected excerpts. Recovery reuses the original question and retrieval pool, asks for complementary topic descriptions and learning outcomes, and applies the same reviewer and technical evidence validator before returning a private candidate. A successful first pass takes its existing path. A rejected, invalid, or unavailable retry leaves the previous rejection in effect.

### Frozen wider comparison

The pre-adoption paired development run used the 25 AM-60 trials and all 51 historical K3 targeted cases. The criteria and case inputs were frozen before viewing candidate results. Historical K3 success uses its original expected internal status and a positive candidate count. The original runner's generic scoring Boolean was corrected using the recorded status and counts, and regression coverage now protects that scoring rule. AM-60 positive cases require every selected excerpt to pass technical validation. The historical known cases and the targeted J02 measure engineering behavior.

| Check | Baseline | Recovery |
| --- | ---: | ---: |
| All development goals | 56/76 | 59/76 |
| AM-60 development goals | 20/25 | 23/25 |
| K3 development goals | 36/51 | 36/51 |
| Arabic positive goals | 19/39 | 22/39 |
| English positive goals | 11/11 | 11/11 |
| Exact J02 technically verified outcomes | 0/3 | 3/3 |
| Rows with all selected candidates technically verified | 14 | 17 |
| Unsupported controls accepted | 0/19 | 0/19 |
| Overall model calls and median case latency | 131 and 6.719 s | 141 and 7.086 s |
| Exact J02 model calls per trial and median case latency | 2 and 5.578 s | 4 and 14.016 s |

All 76 paired trials kept the course scope and private output boundary. Every recovered J02 trial had three verified excerpts with exact locators. The five retries took at most two added calls each. The unchanged reviewer rejected both other retries, on Arabic Calculus and the unmapped case. The warm timing summary excludes the separately measured 80.75-second initialization. Reproduce the paired comparison on the adopted tree with the [authorized pinned setup](#abdullahs-powershell-setup) and the existing runner. Use the original K3 results JSONL from Khaled's authorized local backup, entering its path and a new output path outside Git.

    python -m src.knowledge.rg08_am60_evaluate --index $env:RG08_INDEX --cases data/knowledge/evaluation/am60_selector_cases.json --joint data/knowledge/evaluation/am51_joint_acceptance_cases.json --historical-results $authorizedK3Jsonl --out $sanitizedReport

### Actual runtime and joint scenarios

KnowledgeAPI matched both installed file pins. The original J02 returned three verified internal excerpts on two direct calls and one call through the real LangGraph and Advisor server function. The warm repeats took 12.985 and 13.203 seconds with four model calls each. The first direct request included initialization and took 68.765 seconds. Narrow Arabic and broad and narrow English each returned three verified excerpts with two calls. B133 and the cross-course comparison returned zero candidates. The excluded source returned three private candidates, all rejected by technical validation. The limited course remained profile-only. Invalid and missing index and a closed Ollama port each produced their expected safe fallback and zero evidence. A live catalog GET returned HTTP 200 with 61/61 English names and classifications matching the project catalog, including five titles classified as source-unverified.

Readiness showed available catalog, verified Knowledge, missing DeepSeek and review_pending. All 23 Advisor bodies reached FastAPI. The actual endpoint returned 22 HTTP 503 responses and one structural HTTP 422 for numeric J08. The direct Advisor server function ran the merged graph and projected only conversation_id, kind and text. Configured HTTP acceptance remains pending.

| Scenarios | Locally observed checks | Joint status |
| --- | --- | --- |
| J01–J04 | J01/J03 English and J02/J04 Arabic reached Knowledge for 0114150 with three technically verified internal excerpts each. | BLOCKED |
| J05–J08 | Omitted, null and invalid context clarified without Knowledge calls in the graph. Numeric J08 returned HTTP 422. | BLOCKED |
| J09–J11 | Explicit ID won in J09. Conflicting deictic, multi-course and ambiguous requests clarified without Knowledge. | BLOCKED |
| J12–J14 | A new conversation stayed isolated, an explicit follow-up reused its conversation, and omission on the same conversation did not reuse a selected-course hint. | BLOCKED |
| J15–J17 | Knowledge returned core_only without evidence or model calls. Two synthetic loopback eligibility requests matched direct Core at needs_review. The unconfigured Advisor server function returned review without Knowledge. | BLOCKED |
| J18 | Exact unsupported request reached real Knowledge for 0114150, returned no_supported_evidence and zero candidates, and projected review. | BLOCKED |
| J19–J20 | Excluded source had zero technical passes. Missing/invalid index and unavailable Ollama yielded empty evidence. Unconfigured FastAPI returned the specified strict 503 fallback. | PASS |
| J21–J22 | Synthetic review preparation, validation and schema fixtures rejected stale approvals, invalid locators, unauthorized maps and unsafe links. | PASS |
| J23 | Correlated J01/J02/J03/J04/J18 with real Knowledge calls and the exact server-function review projection. Configured public HTTP 200 correlation remains pending. | BLOCKED |
| J24 | Headless Edge verified English and Arabic keyboard handoff, S08 course ID and Arabic RTL, disabled composer and Send, and zero transcripts, citations and message POSTs. Synthetic citation UI checks also passed. | PASS |

Joint totals are **5 PASS, 0 FAIL, 19 BLOCKED, 0 NOT RUN** at the listed layers. The earlier active J02 failure is resolved at KnowledgeAPI and the real server-function boundary. The current live run cannot establish configured HTTP success. Ammar coordinates the credential and the approved local runtime. Abdullah and Ammar rerun the 23 configured J01–J18 requests, correlate J23 against real Knowledge calls, compare J15–J17 through the configured Agent with deterministic Core, and handle the separately recorded CourseTree pointer issue. Khaled supports the exact-runtime checks and the independent bilingual and source-review process. The review_pending release policy continues to keep raw evidence private and student academic answers and citations disabled.

Full regression on the synchronized product and test tree passed 654 Python tests with zero skips, including 296 focused cases, and 84 frontend tests across 13 files. Python compileall, pip check, frontend typecheck and lint, and production build passed. The build reported the existing 748.21 kB JavaScript advisory. The [sanitized adoption record](../data/knowledge/evaluation/am51_joint_acceptance_local_20261215.json) includes the measured environment, benchmark groups, and per-request observations. See the [RG08 handoff](../data/knowledge/RG08_API_HANDOFF.md#2026-12-15--am-60-selector-adoption) for exact selector identities and rollback.
