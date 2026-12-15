# RG08 — Full-corpus worklog and handoff status

2026-11-27: completed corpus review and normalization, pinned section mapping, full index (486 owner chunks), hybrid retrieval, generation stabilization, extractive ID selection and evaluation. Full batch 146 cases completed; known limitations remain. Final internal API installed and live checked. Full regression 478 passed; archived 10 experimental modules and 10 associated test files with verified external backup; post-cleanup regression 332 passed. Archive owner directory: `../RG08_Backups/RG08_Archived_Experiments_20261127_162712` (manifest and originals). No runtime modules intentionally removed. Historical tests remain reproducible only with restored archive and matching environment.

Current team entry point: [API handoff](RG08_API_HANDOFF.md). Current evidence and limitations: [evaluation](../../docs/RG08_EVIDENCE_REVIEW.md), [limitations](../../docs/RG08_KNOWN_LIMITATIONS.md). PR #33 is merged and the adopted selector has passed KnowledgeAPI and LangGraph smoke checks. AM-69 confirms project-use authorization. Independent review, frozen held-out inputs, configured joint HTTP acceptance, any necessary transfer approval, and release approval remain open.

## Final owner update

2026-12-03: final selector installed; 55 focused and 507 full tests passed; post-tuning 139/160, fresh 33/44; live adapter 7/8 expected and 8/8 safe; byte-identical index rebuild. See [final delivery](../../docs/RG08_FINAL_DELIVERY.md). Internal review only; independent human review deferred.

2026-12-16: AM-76 owner-reported observations were reconciled against the 24 scenario identifiers. The per-attempt records and adoption decision remain pending. The [current API handoff](RG08_API_HANDOFF.md#2026-12-16--am-76-configured-acceptance-reconciliation) records the Ollama version comparison and trace requirements.
