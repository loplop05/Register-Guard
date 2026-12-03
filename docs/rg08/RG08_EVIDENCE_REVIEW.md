# RG08 — Current evaluation record

2026-11-27 | Full corpus | Internal only.

- 61 profiles, 56 educational, 5 limited, 486 chunks on owner machine. Local reconstruction produced 487 with another PyMuPDF version.
- Retrieval development benchmark: hybrid hit@5 108/112; hit@10 112/112; anchor matches, not answer accuracy.
- Extractive smoke: 19 completed, 16 expected behavior, 14 exact status, 7/10 educational candidates, 9/9 boundaries.
- Full batch: 146 completed; 117 expected behavior; retrieval anchors 111/112; selected anchor hits 80/112; 84/112 educational candidates (75%, below proposed 80%); Arabic 35/56, English 49/56. Core 2/2, logistics 2/2, mixed 6/6, profile 10/10, unknown 2/2, negative 11/12. Zero reported integrity/transport/invalid failures; median LLM case 7.258 s. B133 accepted unrelated algorithms evidence for sourdough baking. Selected anchor hit measures chunk membership, not necessarily quote relevance. No independent human review; these are development metrics, not validated accuracy.
- Final API installation 47 tests passed. Full regression 478 passed in 17.59 s; pip check passed. Live API 8/8 contract and evidence checks, 7/8 expected status; B133 reproduced. First educational request 76.43 s, subsequent English 5.815 s (cold start likely contributes).
- Cleanup: 10 experimental modules and 10 test files archived externally; 16 protected modules unchanged; 332 remaining tests passed in 16.68 s. Reduced count reflects archived tests, not new failures.

Historical reports and archived code remain with Khaled outside Git. No original-source independent verification or student-facing approval. Final integration tests on Ammar's branch remain pending.

## Final owner update

2026-12-03 update: historical results above retained. See [final delivery](RG08_FINAL_DELIVERY.md) for AI triage, initial 160, post-tuning 160, fresh 44, failures and limitations. No independent human or complete semantic review.
