# RG08 — Limitations snapshot (2026-11-27)

> **Historical status:** The provider and runtime observations below predate the AM-81 OpenAI migration. For current setup and release status, use [the Luna migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [the 2026-12-20 evaluation handoff](../LUNA_RAG_EVALUATION.md). Historical Ollama availability is not current configuration or fallback behavior.

Internal integration only, 2026-11-27. B133 accepted unrelated evidence even after model review; API blocks automatic approved answers but does not repair semantics. 28/112 educational requests did not produce candidates; Arabic candidate rate 62.5% vs English 87.5%. Some accepted excerpts are excessive or irrelevant; reviewer may use surrounding chunk rather than chosen quote. Source-language excerpts are not translated; Arabic extraction has RTL/font artifacts. Heuristic question decomposition and same-model review are fallible. No score is calibrated confidence.

61 active project PDFs are project-adapted/supplied sources, not independently verified official university documents. Preserve qualifications, particularly related-source shared overview for 0125220. Five limited profiles: 0142451, 0142453, 0142490, 0142491, 0142492. No current logistics, registration or eligibility from RAG. AM-69 confirms project-scope use. Public redistribution and student-facing academic publication require separate approval. Index and selector exact-byte pins require authorized provisioning; other dependencies/model weights not pinned. Cold startup and local Ollama availability affected latency during this historical baseline; this does not describe the current provider.

Release gates: authorized source access, independent human review of relevance/coverage and factual accuracy, reliable unsupported/mixed handling, explicit approval, Agent/UI non-disclosure tests, post-merge regression. Until then no student-facing academic answer. Core remains authoritative. See the current Luna migration plan and evaluation handoff for provider and release status. Historical Core issues require Ammar's own verification; this work makes no claim they are resolved.

## Final owner update

2026-12-03 update: B133 rejected in targeted and live tests; H088 rejected post-tuning. Fresh Arabic candidate availability 3/12; 11/24 educational abstentions. Exact index rebuild achieved on owner environment only. Release gates remain open. See [final delivery](RG08_FINAL_DELIVERY.md).
