# AM-82 K2/K3 evidence preparation status

**Date:** 2026-12-21  
**Branch:** `feat/openai-migration`, local HEAD `26e18e0`  
**PR #60:** Open, Draft, head `26e18e0`, base `integration/Ammar` at `34501cf`

## Scope and integrity

- Previous Strict results remain historical and unchanged. The local V6 source path is a separate evaluation scope and cannot replace them.
- No production code, index, selector, or historical score was changed for this evidence-preparation task.
- No OpenAI request was made. The approved two LR01 repetitions were blocked before execution because the exact evaluated RG08 index file is absent from its configured private location. A rebuilt 486-chunk development index has a different SHA-256 (`33a45e…`) from the frozen evaluated index (`511224…`) and was not used as a substitute.
- The configured private V6 projection and its complete 22-reference directory are also absent. Fourteen public publisher references were acquired outside the repository and matched their manifest SHA-256 values. Eight owner-supplied or owner-associated originals remain unavailable locally: 0120001, 0142337, 0142338, 0142436, 0142443, 0420101, 0420155, and 0420261. The full offline V6 evaluation therefore remains blocked.
- The worktree has concurrent uncommitted Advisor/API, prompt, evaluator, and test changes outside this task. They were left untouched and are not covered by the prior run fingerprints or this review.

## Recovered passage evidence

A protected local package outside Git reconstructs source passage text from current source PDFs and metadata for 14 saved attempts: the LR01 diagnostic-5 and focused observations, plus three saved attempts each for LR33–LR36. It contains 95 attempt-candidate passage records, with all saved candidate IDs matched to current source records, and 12 returned internal evidence records with reconstructed text.

The old sanitized run reports did not preserve full provider prompts, exact selected IDs for rejected cases, or internal generated claim drafts. A selection count is therefore not treated as an exact selected passage. The recovered source text prepares reviewers to inspect candidate pools; it does not by itself close K2 claim grounding.

## Source findings

| Case | Source-backed finding | Remaining K2 gap |
| --- | --- | --- |
| LR01 | The exact-hash 2021/2022 ZUJ Machine Learning plan identifies course 0142232 and supports the distinction between supervised learning from labeled examples and unsupervised discovery of latent structure on page 1. | This verifies the V6 note only. Historical Strict candidate metadata maps to a different recorded original course. Two approved Strict repetitions were not run because the pinned index is absent; saved model selection IDs and claim text are incomplete. |
| LR33 | Current project material contains image-processing ILO text and a reference to five objectives in an original DOCX. | The original owner-associated DOCX is unavailable locally. The saved three attempts lack exact selected IDs and claim drafts, so neither the five objectives nor model grounding can be independently accepted. |
| LR34 | The current 0142436 project adaptation contains the expected Python, real-data, machine-learning, and neural-network topics. | The exact owner-associated source file is unavailable locally, and the source record maps a different printed course ID. Treat the material as local project information pending source-owner and independent reviewer acceptance. Saved model selection IDs and claim drafts are absent. |
| LR35 | The exact-hash ZUJ plan identifies course 0125220, Internet Application Programming, and supports the HTML5, CSS3, and JavaScript claims on page 1. | This verifies the V6 source note. Historical Strict candidate metadata maps to a different recorded original course. The three saved live attempts do not retain exact selected IDs or claim drafts. |
| LR36 | Reconstructed returned section 03 passages support C4, S1, and S4 in the 0114150 project adaptation. The locator overlay maps active project page 1 to original page 2. | The original user-supplied PDF is unavailable locally; claim drafts and full prompts were not retained. One run also returned a section 04 schedule passage, which is not itself a learning outcome and needs a reviewer relevance decision. Automated relevance acceptance is not human source approval. |

Direct source records checked: [ZUJ Machine Learning plan](https://www.zuj.edu.jo/wp-content/uploads/2022/11/Machine-Learning.pdf), SHA-256 `4d20923f87211d190627bdf23306784d5ec5e44fcc37f5fb7edf8a068a078653`; [ZUJ Internet Application Programming plan](https://www.zuj.edu.jo/ZUJ-CMS/Uploaded_Files/Dept_Program_1_638682222047500044.pdf), SHA-256 `fa05e1d411983f5f8e5d14d3bd21552ad523ed0f36bf7425237e24bd01425c00`. The relevance, claim, and citation findings above distinguish V6 source support from historical Strict runtime behavior.

## Adjudication result

- **V6 source note, LR01 — source fact supported.** The matching official 0142232 plan states the supervised/labeled and unsupervised/unlabeled distinction on printed page 1. This is source-only verification, not a retrieval or live-model score.
- **V6 source note, LR35 — source fact supported.** The matching official 0125220 plan identifies Internet Application Programming and supports the HTML5, CSS3, and JavaScript summary on printed page 1. This does not establish program-wide equivalence or repair the historical Strict evidence binding.
- **Strict LR01 — blocked.** The stored run has incomplete selection/claim traces, and the two approved matching repetitions could not run without the exact evaluated index.
- **LR33 — blocked.** The owner-associated DOCX that contains the five objectives is missing locally. The recovered project PDF text does not establish those five objectives, and the rejected-run outputs do not identify selected IDs or claims.
- **LR34 — partial source support, not accepted.** The current project adaptation supports the listed topic family. The owner-associated source file and full cross-course mapping evidence are missing, while the metadata records a different printed course ID. No claim-level live judgment is possible from the saved outputs.
- **LR35 Strict behavior — blocked.** The V6 publisher source supports the expected facts, but historical Strict candidate metadata refers to a different recorded original course and lacks exact selected IDs/claims. Do not call this a model failure or a pass across the two scopes.
- **LR36 — source support and locator mapping supported; relevance/claim release still blocked.** Returned section 03 evidence supports C4, S1, and S4 in the project adaptation. The source map assigns active page 1 to original page 2. One third-run section 04 schedule passage is related background, not itself an outcome; score its relevance separately. No student-facing response was released, and no generated claim draft remains for claim-level acceptance.
- **LR23 — retain section 02.** The checked V6 note and frozen case anchor agree on section 02; the original image needed to support a section 03 move is not available.

These findings are scoped source adjudications. They do not satisfy the full K2 threshold, independent K3, or release gate.

## Independent review materials

- [`AM82_K2_ADJUDICATION_TEMPLATE.csv`](AM82_K2_ADJUDICATION_TEMPLATE.csv) has 17 rows, including the two not-run LR01 slots and the saved LR33–LR36 attempts. Scores and decisions are blank for the independent reviewer.
- [`AM82_K3_HELD_OUT_TEMPLATE.csv`](AM82_K3_HELD_OUT_TEMPLATE.csv) has 122 blank held-out slots: English and Jordanian Arabic for each of the 61 profiles. The independent reviewer must supply and freeze prompts and source-backed oracles before any generation. No prompts or expected answers were authored by this evaluator.
- [`../evaluation/AM82_LOCATOR_OVERLAY_20261221.md`](../evaluation/AM82_LOCATOR_OVERLAY_20261221.md) records the approved LR32/LR36 page changes and LR23 section-02 disposition.

The protected passage file remains local and is not attached to a public PR comment. Independent reviewers still need access through the approved restricted source-review process. K2/K3 acceptance, screen-reader acceptance, the missing frozen index, and full V6 evaluation are open gates. **DO NOT MERGE YET.**
