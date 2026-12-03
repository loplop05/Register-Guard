> **Historical development record — not current setup instructions.** See [current API handoff](RG08_API_HANDOFF.md), [worklog](RG08_WORKLOG.md) and [current evaluation](../../docs/rg08/RG08_EVIDENCE_REVIEW.md). Experimental modules may have been archived.

# Phase 05 — Retrieval benchmark (development)

Use the existing Full Index and Retriever. 112 topic queries (56 Arabic and 56 English), 10 limited-profile routing checks, one unknown-course check. Topic labels are manually authored from the active KB, and relevance is approximated by token-normalized evidence anchors, not exhaustive human relevance judgments. These are development cases, not held-out evaluation. Hit@5 means at least one anchor-bearing chunk within the first five, not full recall or answer correctness. Profile checks test routing, not generated answers. No answerability threshold is inferred from dense/RRF ranking. No release approval.

Compare BM25, dense and RRF hybrid using intfloat/multilingual-e5-small with the existing query/passage prefixes. Optional sentence-transformers dependency and first-use model download are needed for semantic comparison; all document/query encoding is local. The benchmark uses one semantic retriever for both semantic methods. Record model revision and dependency versions before final reproducibility work. No selection until results and failure cases are reviewed. Separate unsupported questions and independent held-out evaluation are later required.

The reconstructed corpus has 487 chunks (PyMuPDF 1.26.7); owner development index has 486 chunks (1.28.2). Labels are text anchors rather than hardcoded chunk IDs so the benchmark checks each build; missing anchors fail explicitly. Existing pilot and Core/Agent unchanged.
