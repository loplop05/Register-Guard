# RG08 — Implementation and operation (current)

Start with [API handoff](../../data/knowledge/RG08_API_HANDOFF.md) for installation, exact index provisioning, usage, status handling and Agent adapter. Run from repository root in existing Python 3.11 venv. Use the evaluated index; do not silently rebuild or re-pin.

Runtime: rg08_api → rg08_retrieval_first_probe → shared rg08_full_generation_probe, rg08_retriever, rg08_full_index and dependencies. Despite their names, these probe modules are active and must stay. Hybrid BM25 + multilingual E5 small, top 10, Qwen3:4b local structured ID selection and model review, verbatim quotations and pinned provenance. The old rg08_service and pilot CLI remain compatibility paths only.

Data: 61 PDFs, metadata, alignment reviews, pinned baseline and section maps; 56 content profiles and five limited profiles. See [KB policy](../../data/knowledge/RG08_PROJECT_KB_POLICY.md). For development rebuild only, `python -m src.knowledge.rg08_full_index build --out <external-file>`; verification does not authorize a new API pin. Compare dependency versions and resulting bytes before any change.

Validation: `python -m pip check`, `python -m pytest -q`, `git diff --check`; live internal smoke in API handoff. No Core/Agent/UI changes included. See [evaluation](RG08_EVIDENCE_REVIEW.md) and [limitations](RG08_KNOWN_LIMITATIONS.md).
