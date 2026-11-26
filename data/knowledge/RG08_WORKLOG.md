# RG-08 — Consolidated worklog

Owner: Khaled | Updated 2026-11-26 | Branch `feat/khaled-syllabus-rag`

## History
- 2026-11-12: defined source version/provenance, single active PDF, Core-only rules and local RAG architecture. Preserve original sources and record discrepancies; missing prerequisites are not proof of absence.
- Syllabus preparation: eight groups uploaded through 141a30f. Known group commits: 36e42f2 supporting required, 6a99803 university required, 28bc590 university elective, 141a30f major elective. 61 catalog/metadata records; generated/missing-source records remain nonofficial.
- November 26 local implementation: audit, corpus, BM25, optional dense/hybrid, service API, pilot admission, evaluation and experimental quote/coverage/generation stages through V16. Retain dependency-linked diagnostics and tests; do not treat them as stable Agent API.
- Local pilot 0114150 only: 7 chunks reported; owner approval restricted to internal content evaluation; permission to redistribute unverified. 60 courses blocked.
- Preflight: pytest collection import failure in test_rg08_evaluation.py repaired locally; reported 186 RG08 tests and 345 full-project tests passed (8.81 seconds for full suite), compile and index checks passed. Not post-merge results.
- Live diagnostic: 12 executed, 3 positive drafts of 4, 4 unsupported abstentions, 2 Core routes, 2 logistics abstentions, simulated Ollama outage abstention. No execution errors reported. Arabic IP false abstention; Arabic cybersecurity English answer. Trace showed wrong quote selected despite relevant top hit; coverage rejected it. Temporary PYTHONPATH solved external-script import error.
- Fresh audit: 61 records, 51 matching active hashes, 6 mismatches, 4 missing/legacy active hashes, 1 approved and 60 blocked. See limitations; no hash rewrites or additional approval.
- Sync: merged origin/integration/Ammar 53cc8b5 into local 3f28fad; nine incoming documentation/skill files, no conflict reported. Core issues remain Ammar-owned.
- File organization: 54 audited files verified by local script, 9 archived, 45 retained including refreshed CSVs; no source edits, permanent deletions or index rebuild reported. Backup RG08_Organization_20261126_202905_377.
- Source review: three generated draft meanings supported by original PDF; no independent human/blind approval. See docs/RG08_EVIDENCE_REVIEW.md.

## Current checkpoint
Documentation patch prepared. Handoff review, post-sync tests, publication/allowlist review, RG08 commit, push and PR pending. No new RG08 commit/push performed by documentation package. Record actual test outputs and commit IDs after execution, not anticipated results.
