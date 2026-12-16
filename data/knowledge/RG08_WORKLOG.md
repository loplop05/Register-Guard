# RG08 — Full-corpus worklog and handoff status

2026-11-27: completed corpus review and normalization, pinned section mapping, full index (486 owner chunks), hybrid retrieval, generation stabilization, extractive ID selection and evaluation. Full batch 146 cases completed; known limitations remain. Final internal API installed and live checked. Full regression 478 passed; archived 10 experimental modules and 10 associated test files with verified external backup; post-cleanup regression 332 passed. Archive owner directory: `../RG08_Backups/RG08_Archived_Experiments_20261127_162712` (manifest and originals). No runtime modules intentionally removed. Historical tests remain reproducible only with restored archive and matching environment.

Current team entry point: [API handoff](RG08_API_HANDOFF.md). Current evidence and limitations: [evaluation](../../docs/RG08_EVIDENCE_REVIEW.md), [limitations](../../docs/RG08_KNOWN_LIMITATIONS.md). PR #33 is merged and the adopted selector has passed KnowledgeAPI and LangGraph smoke checks. AM-69 confirms project-use authorization. Independent review, frozen held-out inputs, configured joint HTTP acceptance, any necessary transfer approval, and release approval remain open.

## Final owner update

2026-12-03: final selector installed; 55 focused and 507 full tests passed; post-tuning 139/160, fresh 33/44; live adapter 7/8 expected and 8/8 safe; byte-identical index rebuild. See [final delivery](../../docs/RG08_FINAL_DELIVERY.md). Internal review only; independent human review deferred.

2026-12-16: AM-76 owner-reported observations were reconciled against the 24 scenario identifiers. The per-attempt records and adoption decision remain pending. The [current API handoff](RG08_API_HANDOFF.md#2026-12-16--am-76-configured-acceptance-reconciliation) records the Ollama version comparison and trace requirements.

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
