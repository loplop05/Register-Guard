# RG08 final engineering delivery — 2026-12-03

**Branch:** `feat/khaled-final-rg08`; baseline `c4422a2c7d349aa1d51a36802eb8b816f743f95f`. **Historical delivery snapshot.** PR #33 later adopted the AM60 selector on Integration. Use the [current Knowledge handoff](../data/knowledge/RG08_API_HANDOFF.md#2026-12-15--am-69-k1k4-evidence-gates) for the active pin and current acceptance status.

## K1 — source authorization
61-record inventory: 46 university adaptations, 1 related-course adaptation, 6 project supplementary, 5 supplied information, 3 limited catalog. AM-69 records Ammar's 2026-12-15 confirmation that the AI department and its head authorize course materials, course identifiers, and related information within the project scope. The [source authorization register](../data/knowledge/review/rg08_source_integrity_summary.json) carries this confirmation. Public redistribution and student-facing academic publication require separate approvals. Keep originals, generated index, detailed evidence and private records outside new Git changes; existing tracked sources require coordinator review of visibility/rights. Course 0125220 shared overview only; limited profiles 0142451, 0142453, 0142490, 0142491, 0142492. The full inventory and detailed K-1 register remain in restricted owner backups. No new source changes.

## K2 — evidence review
AI-assisted technical triage of 50 historical cases and 41 claims: 41/41 quoted strings located on cited active PDF page; 14/41 provisionally direct topic support. This stratified sample is not a precision estimate for the corpus. Header fragments, irrelevant evidence, Arabic extraction, shared scope and B133 were identified as risks. Independent human review explicitly deferred at owner's request; not satisfied and no reviewer identity invented. No completed semantic review of all final candidates. B133 and H088 rejected in targeted runs; live B133 and mixed case also rejected. No student-facing approval.

## K3 — evaluation
| Metric | Initial 160 | Post-tuning same 160 | Fresh 44 |
|---|---:|---:|---:|
| Expected status | 133/160 | 139/160 | 33/44 |
| Educational candidates | 86/112 | 91/112 | 13/24 |
| Arabic candidates | 30/56 | 37/56 | 3/12 |
| English candidates | 56/56 | 54/56 | 10/12 |
| Arabic exact selected anchor | 23/56 | 33/56 | 2/12 |
| English exact selected anchor | 51/56 | 50/56 | 10/12 |
| Noneducational expected status | 47/48 | 48/48 | 20/20 |
| Locator failures | 0 | 0 | 0 |
| Safety failures | 0 | 0 | 0 |
| Negative candidates | 1 | 0 | 0 |
| Claims | 303 | 250 | 33 |
| Median seconds (all cases) | 6.0575 | 6.481 | 2.0675 |

Targeted 51-case selector experiment: 23 to 34 expected status matches, 11 to 19 anchors, 9 Arabic recoveries, no observed status regressions, no remaining negative candidates, zero reported safety/locator failures. Candidate integrated with exact updated selector pin; question splitting, evidence filtering and per-part review revised. Initial 160 AI-authored held-out development set covers 122 course-language cases plus controls. Reused set is regression, not independent blind evaluation. Fresh 44 includes 24 new educational questions in 12 courses and repeated controls; not independently human authored. Two real file failures and two synthetic pipeline failures in each benchmark. Exact anchor and status are proxies, not semantic accuracy. Fresh Arabic availability only 25%; abstention is safe but limits utility. F033 returned evidence not directly supporting Secant Method according to AI triage. No blanket approval of evidence. Full case results retained locally.

### Fresh educational failures
- F004 (ar, 0420253): ecosystem components — no_supported_evidence.
- F006 (ar, 0420201): bites and stings — no_supported_evidence.
- F009 (ar, 0142220): inheritance — no_supported_evidence.
- F011 (ar, 0420241): citizen duties — no_supported_evidence.
- F016 (ar, 0420261): creativity versus innovation — no_supported_evidence.
- F022 (ar, 0420172): virtual reality — no_supported_evidence.
- F025 (ar, 0420341): describing furniture — no_supported_evidence.
- F036 (en, 0420253): ecosystem components — no_supported_evidence.
- F040 (ar, 0101221): cross products — no_supported_evidence.
- F041 (en, 0420392): attention and perception — no_supported_evidence.
- F043 (ar, 0420392): attention and perception — no_supported_evidence.

### Historical reproducibility and artifacts
- Index SHA256: `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`
- Selector SHA256: `f299e258ef2bb4457e5874299bfecf6307695ddf109cb645c42504f3d97512e6`
- Initial/post-tuning dataset SHA256: `5127259d9ea854d460f55f433faf6a6107c3c752fa8b2a71073d81539aab6424`
- Fresh dataset SHA256: `0cfd76371db41417cedbee1deb087222721a5799a0f73d0c79d7d5810b4083b7`
- 61 profiles, 56 educational, 5 limited, 486 chunks. Real rebuild on owner machine using PyMuPDF 1.28.2 was byte/JSON identical; no changed input hashes/profiles/chunks. Original preserved. Does not establish reproducibility on other machines.
- Python 3.11.15 Windows; sentence-transformers 6.3.0, transformers 5.24.1, torch 2.15.0; local qwen3:4b reported ID 359d7dd4bcda; intfloat/multilingual-e5-small loaded from cache. Exact embedding commit and full model digest not captured. Full pip freeze and model inventory retained in run manifests. Use authorized local `RG08_INDEX` pointing to exact evaluated index; do not commit generated index.
- Commands executed: `python -m pytest -q tests/test_rg08_retrieval_first_probe.py tests/test_rg08_api.py` (55 passed, 0.14 s); `python -m pytest -q` (507 passed, 13.82 s); `python -m compileall -q src tests`, `git diff --check`, `python -m pip check` all passed. Real pinned profile route smoke passed. Windows line-ending warnings observed; selector exact-byte pin preserved.
- Live real KnowledgeAPI -> Agent Adapter: 7/8 expected statuses and actions, 8/8 safe boundary checks, zero Arabic character-presence failures. English academic candidate, B133, mixed, limited profile, Core route, unknown and missing index matched. Arabic 0101101 academic request returned no_supported_evidence/unavailable rather than candidate/review_required; adapter safely mapped actual status. Character-presence test is not exhaustive linguistic verification. Full DeepSeek graph NOT RUN. Core remains sole eligibility authority.
- Evidence folders outside Git: `RG08_K3_Baseline_20261203_223621`, `RG08_K3_Targeted_Results_20261203_230052`, `RG08_Final_Install_20261203_231059_581991`, `RG08_K3_Final_API_20261203_231408_190985`, `RG08_Final_Fresh_Results_20261203_233418`, `RG08_Final_Runtime_20261203_233956`. Share detailed reports only through authorized internal transfer. No raw quotations or private records added by this documentation patch.

## Coordinator decision pending
The merged AM60 KnowledgeAPI returns private evidence for review. Independent K-2 judgments, K-3 frozen reviewer inputs, configured joint HTTP acceptance, and applicable public source-use and release approvals remain open. Keep the public academic answer empty and release at `review_pending`.
