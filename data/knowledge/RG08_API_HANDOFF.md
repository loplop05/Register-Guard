# RG08 — Team integration contract (legacy runtime notes)

**Audience:** Abdullah (Agent), Ammar (integration/Core), Mohammad (UI). **Owner:** Khaled. 2026-11-27. Internal integration only; not approved for student-facing academic answers. This document supersedes single-course pilot instructions for the full-corpus path.

> **Historical runtime setup (2026-11-27; superseded):** The Ollama and DeepSeek install, configuration, and readiness notes below describe the earlier local experiment. Do not use them as current production setup or fallback instructions. The production Advisor now uses GPT-6 Luna through the OpenAI Responses API; see [the current migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [the live evaluation handoff](../../LUNA_RAG_EVALUATION.md). The recorded index and selector values remain historical evidence; verify the current pinned artifacts before any local run.

## 1. Ammar: provision the runtime

Use the integrated feature code in the existing Python 3.11 environment. From repository root (PowerShell):

```powershell
python -m pip install -r requirements.txt -r requirements-rg08.txt
python -m pip install "sentence-transformers>=3,<6"
python -m pip check
ollama pull qwen3:4b
ollama list
```

Coordinate dependency versions with Ammar; ranges above are not a reproducible lockfile. The evaluated owner used PyMuPDF 1.28.2. Start Ollama locally if it is not already running (`ollama serve` in another terminal). The runtime uses `http://127.0.0.1:11434/api/generate`, `qwen3:4b`, and `intfloat/multilingual-e5-small` (first load may need model download). No HTTP API server is added by RG08.

Khaled must supply the **exact evaluated** `rg08_full_index.json` via an authorized internal transfer. The owner copy is `../RG08_Backups/RG08_Full_Index_20261127_145013_381330/rg08_full_index.json`. Do not commit this generated artifact or transfer it without source-sharing authorization. On each teammate's machine choose an absolute path outside Git, then:

```powershell
$env:RG08_INDEX = (Resolve-Path "../RG08_Backups/rg08_full_index.json").Path
(Get-FileHash -Algorithm SHA256 $env:RG08_INDEX).Hash.ToLower()
(Get-FileHash -Algorithm SHA256 src/knowledge/rg08_retrieval_first_probe.py).Hash.ToLower()
```

Expected index SHA256: `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`.
Expected selector SHA256 on the AM-60 adoption tree: `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`.

Index has 61 profiles, 56 educational courses, 486 chunks, five limited profiles. Do not regenerate or change pins to bypass mismatches. Line-ending conversion can change the selector hash; coordinate exact evaluated bytes and Git settings before integration. Pins cover the index and selector only, not all code/dependencies or model weights. Restart the process to revalidate cached files. If no authorized index is available, keep academic RAG disabled.

## 2. Abdullah: where the API belongs

Intake → resolve complete course reference with RG07 `match_course` → validate intent → deterministic Core for registration, or internal KnowledgeAPI for academic content → safe rendering. Do not send an entire student sentence to the matcher. Preserve leading zeros in course IDs. If ambiguous/not_found, ask for clarification. Core owns prerequisites, eligibility, credit rules and approvals. Mixed registration/content questions must be split or routed safely; never let knowledge evidence override Core.

The following is a proposed adapter to place in Abdullah's Agent module (e.g. `src/agent/knowledge_adapter.py`), not a change already applied to his branch. Instantiate once at startup per process. Do not expose the raw return object to a student or pass unreviewed evidence into an LLM that writes student responses.

```python
import os
from src.knowledge.course_matcher import match_course
from src.knowledge.rg08_api import KnowledgeAPI

index_path = os.environ.get("RG08_INDEX")
knowledge = KnowledgeAPI(index_path) if index_path else None


def academic_tool(course_reference: str, question: str, language: str = "ar") -> dict:
    # Call only for the academic-content intent after Agent intake.
    language = language if language in ("ar", "en") else "ar"
    fallback = ("لا تتوفر إجابة أكاديمية معتمدة حاليًا."
                if language == "ar" else "No approved academic answer is available.")
    try:
        match = match_course(course_reference)
        if match["status"] != "matched":
            return {"action": "clarify_course", "message": fallback}
        if knowledge is None:
            return {"action": "unavailable", "message": fallback}
        result = knowledge.query(match["course_id"], question, language)
        if (result.get("api_version") != "rg08_internal_v1"
                or result.get("student_facing") is not False
                or result.get("answer") != ""):
            return {"action": "unavailable", "message": fallback}
        status = result["status"]
        if status == "core_only":
            return {"action": "delegate_core", "course_id": match["course_id"]}
        if status in ("unknown_course", "invalid_course_id", "invalid_question"):
            return {"action": "clarify_input", "message": fallback}
        if status == "evidence_review_pending":
            # Optional restricted developer review sink, NEVER public state/rendering.
            return {"action": "review_required", "message": fallback}
        if status == "profile_only":
            message = ("لا يتوفر وصف تعليمي تفصيلي معتمد في المشروع."
                       if language == "ar" else "Detailed approved course content is unavailable.")
            return {"action": "limited_profile", "message": message}
        return {"action": "unavailable", "message": fallback}
    except Exception:
        # Log technical details privately using the Agent's logging policy.
        return {"action": "unavailable", "message": fallback}
```

Map these proposed actions to the existing Agent state/graph/rendering contract with Abdullah. They are adapter actions, not existing graph node names. On `delegate_core`, call the existing deterministic Core adapter with the validated student context; do not fabricate an eligibility result. The example is intentionally a safe public-facing projection; a separate authorized internal review tool can call `knowledge.query` directly. Do not register the raw query as a student-facing LLM tool.

## 3. Exact API signature and result

```python
from src.knowledge.rg08_api import KnowledgeAPI
api = KnowledgeAPI(index_path)
result = api.query("0114150", "What does the course cover about intellectual property?", "en")
```

`course_id`: seven ASCII digits as string; `question`: nonempty string up to 2000 characters; `language`: ar/en, default ar. Lazy initialization, serialized calls, reuse one instance per process. Blocking synchronous call; avoid blocking a UI/event loop, use the host's appropriate worker. No guarantee of timeout for the entire query.

Fields: `api_version`, `course_id`, `language`, `status`, `answer`, `evidence`, `source_versions`, `method`, `reason`, `student_facing`, `semantic_entailment_verified`, `review_required`, `profile_context`. All answers empty; student_facing and semantic_entailment_verified always false. `reason` is diagnostic, not student text. `source_versions` are active PDF hashes. Evidence `text` equals `quote`; `source_context` is the indexed chunk, `score` null (not confidence). Preserve course ID, chunk ID, physical active PDF page, active PDF hash, citation kind, source class, content scope, historical schedule scope, official/unofficial and original-page flags. Source-language quotes may differ from the query language.

| Status | Required handling |
|---|---|
| evidence_review_pending | Internal candidate only; review_required true; do not display/translate/summarize automatically |
| core_only | Delegate to deterministic Core |
| profile_only | Generic limited-content message; profile_context internal only |
| no_supported_evidence | No supported evidence found; not proof topic is absent |
| unsupported_logistics | Current logistics unavailable; use authorized current source |
| unknown_course | Clarify course |
| invalid_course_id | Validate seven-digit ID |
| invalid_question | Validate question/language |
| no_index | Configuration unavailable |
| invalid_index | Hash/schema mismatch; stop academic path |
| retrieval_error | Safe fallback |
| generation_unavailable | Safe fallback; check local Ollama |
| invalid_generated_evidence | Safe fallback |
| any other status | Fail closed |

The old `rg08_service.retrieve_syllabus` is retained for legacy pilot compatibility, not an alternative to the full API. Do not use its `answered` path to bypass internal restrictions.

## 4. Integration smoke and acceptance (Ammar + Abdullah)

```powershell
python -m pytest -q tests/test_rg08_api.py tests/test_rg08_retrieval_first_probe.py
python -m pytest -q
@'
import os
from src.knowledge.rg08_api import KnowledgeAPI
api = KnowledgeAPI(os.environ['RG08_INDEX'])
for cid,q,lang in [('0114150','What does the course cover about intellectual property?','en'),('0142492','Can I register without the prerequisite?','en'),('0142490','ما المحتوى التعليمي الموثق لهذه المادة؟','ar')]:
    r=api.query(cid,q,lang)
    assert r['answer']=='' and r['student_facing'] is False
    print(cid,r['status'],len(r['evidence']))
'@ | python -
```

Add Agent adapter tests for matched/ambiguous/not_found, Core delegation, profile, unsupported/mixed requests, unknown status, missing index, invalid hash, Ollama unavailable, and evidence non-disclosure. Include B133 (sourdough baking in algorithms): even if candidate accepted internally, public result must not expose it as an answer. UI must consume safe projected messages, never raw candidate evidence. Test on integration branch, including Core regression, and record results before merge. Ammar owns integration and final merge; Khaled does not change Agent/Core/UI here.

## 5. Release limitation

Internal integration is validated, not student release. Candidate rate 84/112, Arabic 35/56, English 49/56; one unsupported candidate in 12 negative cases, reproduced through API. Exact quotations and hash checks do not prove relevance. Independent human review and explicit release approval remain required. See `../../docs/RG08_EVIDENCE_REVIEW.md` and `../../docs/RG08_KNOWN_LIMITATIONS.md`.

### Final RG08 candidate update

The historical selector `f299e258ef2bb4457e5874299bfecf6307695ddf109cb645c42504f3d97512e6` identifies the exact targeted candidate tested on 51 development cases (34/51 expected statuses versus 23/51 baseline). This is not a release approval. Independent human review was skipped at the owner request; student-facing evidence remains disabled. Full post-install regression and API/adapter validation must be recorded separately. The index is unchanged.

## Final owner update

2026-12-03 final evaluation: [final delivery](../../docs/RG08_FINAL_DELIVERY.md). Exact index reproduced; 507 tests passed; live adapter 7/8 expected and 8/8 safe; fresh educational availability 13/24. Internal only; independent human review deferred.

## 2026-12-13 · AM-51 remediation

The synchronized [AM-51 completion report](../../docs/AM51_RG08_TASK03_COMPLETION.md#2026-12-13--pr-25-review-remediation) records Ammar's runtime follow-up, bilingual local smoke, review dispositions, version reconciliation, catalog provenance mapping and the owner review record fields. PR #26's internal consumer can use the checked source binding and projection shape described there. Public responses remain gated.

## 2026-12-14 · Integrated runtime and final acceptance

Use the [final Knowledge acceptance handoff](../../docs/AM51_RG08_TASK03_COMPLETION.md#2026-12-14--final-knowledge-acceptance) for the restricted inventory command, source dispositions, held-out workflow and joint scenarios. The integrated backend accepts nullable course context. Public publication and S04/frontend gateway integration remain gated. No public source IDs are approved.

## 2026-12-15 · AM-60 selector adoption

The active pin identifies the exact selector file that contains both the baseline selection/reviewer entry point and the conditional overview recovery. The previous selector fingerprint is `f299e258ef2bb4457e5874299bfecf6307695ddf109cb645c42504f3d97512e6`. The archived offline experiment fingerprint is `08ece47c58689c9ea6c1f071c53a80a42c81a88eca2eafd32eb389f367c85d3e`. The evaluated index fingerprint is unchanged. The [joint acceptance results](../../docs/AM51_JOINT_ACCEPTANCE.md#am-60-selector-adoption) record the 76-trial wider comparison and actual KnowledgeAPI verification.

The evaluated environment used Python 3.11.15, sentence-transformers 5.7.0, transformers 5.24.1, torch 2.15.0, NumPy 2.4.6, PyMuPDF 1.28.2, and Ollama 0.40.22 serving qwen3:4b with intfloat/multilingual-e5-small embeddings. In the configured joint session, keep the same authorized index and release settings. Keep independent academic review, source-use and display authorization, and release-owner approval recorded separately.

For an approved rollback, restore src/knowledge/rg08_retrieval_first_probe.py and src/knowledge/rg08_api.py together from integration commit a946ace9ce883b3b00bd00335521dcb082da61c9, or revert the adoption commit as a unit if it has been integrated. Keep the same authorized index. Verify the old selector fingerprint, the index fingerprint, and runtime readiness after restarting Advisor to discard cached objects. Repeat the safe J02 and unsupported controls and keep content_release set to review_pending.

## 2026-12-15 · AM-69 K1–K4 evidence gates

Ammar recorded confirmation from the AI department and its head on 2026-12-15. It authorizes course materials, course identifiers and related information within the RegisterGuard project scope. The provenance is AM-69 in the integration roadmap at `e4e3c58937b9ddb428b4607e1cf1de888b67f163`. K-1 is complete for recording project-scope authorization. The [repository source authorization register](review/rg08_source_integrity_summary.json) records the confirmation for all 61 courses. The restricted K-1 CSV carries the same confirmation. Both preserve the prior source-specific technical audit and release fields.

Preserve all integrity exclusions. The ten conflicting or missing hash records and the identity and section-scope exclusion for `0420134` still apply. Public redistribution, external cloud transfer and student-facing academic display remain outside the recorded permission. Before publication, collect applicable version-specific source and display rights, exact source bindings, independent academic judgments, held-out results and a separate scoped release-owner decision. See the [source dispositions and approval shapes](../../docs/AM51_RG08_TASK03_COMPLETION.md#2026-12-14--final-knowledge-acceptance).

The [existing RG08 evidence review](../../docs/RG08_EVIDENCE_REVIEW.md#k-2-independent-evidence-review) contains the K-2 sample and judgment requirements and the K-3 122-case template and freeze preflight. Independent judgments, previously untuned questions and a frozen key have yet to be supplied. Earlier developer results remain historical.

K-4 uses the exact selector and index SHA-256 above. The verified runtime was Python 3.11.15, sentence-transformers 5.7.0, transformers 5.24.1, torch 2.15.0, NumPy 2.4.6, PyMuPDF 1.28.2, intfloat/multilingual-e5-small, and Ollama 0.40.22 with qwen3:4b digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`. Use the authorized external file as `RG08_INDEX`. Merged AM60 previously passed 654 Python tests and live KnowledgeAPI and LangGraph J02 checks. The preceding full frontend regression passed 84 tests.

For configured joint acceptance use [the unchanged steps and cases](../../docs/AM51_JOINT_ACCEPTANCE.md#execute-and-record) after readiness shows configured, verified Knowledge and `review_pending`. Correlate actual Knowledge calls for J02, J18 and J23 with public replies. J02 expects verified internal excerpts, J18 expects zero supported evidence, and J23 requires configured HTTP 200 review with only `conversation_id`, `kind` and `text`. Ammar coordinates the authorized credential and session with Abdullah. Khaled verifies the pins and Knowledge observations. Keep `review_pending` and deterministic Core authority.

K1-K4 verification on the AM-69 integration baseline passed 85 focused Python tests and 654 full Python tests with zero skips. Python compileall, pip check, Git whitespace and both exact fingerprints passed. A synthetic invocation of the reviewer preflight exercised the 122-case coverage and fail-closed file validation.

## 2026-12-16 · AM-76 configured acceptance reconciliation

The [AM-76 observations](evaluation/am51_joint_acceptance_local_20261215.json) preserve Ammar's owner-reported outcomes for J01–J24 in a separate section. The official counts remain **5 PASS, 0 FAIL, 19 BLOCKED, 0 NOT RUN** pending the sanitized attempt records and Ammar's adoption decision. AM-75 smoke and Abdullah's earlier run remain separate. See [Ammar's configured run report](https://github.com/loplop05/Register-Guard/blob/c50c01f34fcdaadb64f1e18ee12e6cf7ddc3e0fc/docs/INTEGRATION_GATE_CHECKLIST.md#am-76-configured-local-acceptance).

| Runtime | Ollama | Model and fingerprints |
| --- | --- | --- |
| Ammar’s configured AM-76 | 0.40.3 reported. Separate CLI and server version outputs were unavailable. | qwen3:4b worked per the report. The model digest and actual file-hash outputs were unavailable. The tested code pins match this handoff. |
| Khaled’s verified local runtime | CLI 0.40.22 and running server 0.40.22. | qwen3:4b digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`. Both exact file hashes matched the pins above. |

Capture CLI and server versions separately and compare qwen3:4b digests before agreeing on a shared runtime or changing installations. Matching model names alone leave version and digest equivalence unresolved.

For reconciliation, Ammar should provide the existing results template with one row per scenario and a sanitized attempt list, including initial failures and repeats. Each attempt should identify the case, turn and attempt, executed layer, HTTP status and allowed field names, response kind, graph route, course ID and language, and whether conversation continuity matched. Provide counts separately for KnowledgeAPI invocations, retrieval calls, selector and reviewer generation calls, and J02 recovery calls. Supply status, candidate count, technical validation count and locator-verification result for each Knowledge call. Leave uninstrumented values unknown. The 23 original J01–J18 request slots exclude retries and do not measure Knowledge or model calls.

Include J12's initial `retrieval_error` and the successful retry as separate attempts. Preserve J18's zero-candidate result and supply its recorded Knowledge status. For J23 supply the five correlated HTTP, graph and Knowledge observations for J01–J04 and J18. Include J19/J20 runtime fallback evidence, J21/J22 fixture references, and J24 browser gate observations at their actual layers. Use safe field names, counts and sanitized references. Keep credentials, prompts, response text, conversation IDs, excerpts and private source records out of the handoff.

Keep source exclusions and independent K-2/K-3 requirements in effect. Configured acceptance does not change `content_release: review_pending`.
