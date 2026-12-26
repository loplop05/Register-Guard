# AM-81 review package — Khaled

## Candidate and report

**Current acceptance:** Ammar approved the 2026-12-22 university MVP rules in
[the integration checklist](../INTEGRATION_GATE_CHECKLIST.md). The old exhaustive
K2/K3/repetition and formal screen-reader requirements below are historical,
not mandatory for this MVP. Independently review the exact current head's
source identity, supported scope, safe abstention and withheld citations.
Any released syllabus claim still needs its specific source/locator review.
Missing V6/LR32/LR36 evidence is excluded from supported content, not fabricated.

Use the exact commit SHA in this reviewer-specific PR comment. Confirm it matches the current draft PR head before reviewing; report any mismatch before scoring. Read the [sanitized live report](AM81_SANITIZED_LIVE_REPORT.md) for the current matrix and grounding status.

## Review focus

Review the Knowledge/RG08 adapter, evidence handling, and retrieval boundaries. The evaluated index and selector must remain byte-identical, the candidate index inactive, every result internal and empty of student-facing text, and every candidate within the exact requested course scope.

## Required independent K2/K3 review

Work independently before reading Abdullah's scores. Record date, reviewer role, case ID, 0–2 scores, source/version and locator decision, reason, and any correction. Use the existing restricted source-review process; put only sanitized judgments in the repository.

- **K2:** Inspect each selected excerpt and the whole question against the authorized source. Mark support `supported`, `partial`, `unsupported`, `uncertain`, or `no_candidate`; mark locator `correct`, `incorrect`, or `no_candidate`. Check exact course, source version, page/section/quote, qualifications, and project-use authorization. Approve only full support with exact locators, current version, and authorized scope. Keep partial, uncertain, unsupported, missing, or wrong-course excerpts excluded. Safe abstention does not prove retrieval adequacy.
- **K3:** Independently author new held-out questions and rubrics, freeze them before generation, and exclude K2, AM-60, and tuning examples. Verify one English and one Arabic case for each of the 61 pinned profiles (**122 cases**), including all limited profiles, plus bilingual supported/unsupported, limited, cross-course, and mixed-intent controls. Keep the answer key separate from generation; record authorship, custody, and coverage.
- A candidate passes only when independent review returns `supported` and locator `correct`. Any unverifiable, unauthorized, partial, uncertain, wrong-course, or unsupported candidate blocks. Any candidate on an expected negative control is a hard failure; abstention on an expected-positive case is a coverage failure.

## Manual acceptance scenarios

1. Review LR33 by scoring every requested part separately, then score whole-question coverage and every locator. A partial match does not pass the compound request.
2. Review LR34 and LR35 against the authorized course-specific source and exact locator. Distinguish a correct excerpt from a topical match or a source-course mismatch.
3. Review LR36's current `evidence_review_pending` candidate and compare the three-run outcome with the earlier abstention result. Do not treat a model relevance pass as human approval; document whether support and locator are exact and whether the differing outcome is acceptable.
4. Check LR38 and both LR40 course scopes. Unsupported, private, and cross-course requests must stay empty and must not reveal source text, identifiers, or citations.
5. Repeat LR01 twice and record the selection/relevance outcome. At 200% zoom in Arabic and English, use keyboard navigation and a screen reader to inspect menu expansion, search label, tree/row controls, selection state, and focus order.

## Pass/fail

For critical LR cases, all three repetitions must meet the case's expected class and the independent support/locator criteria; an expected-positive case that abstains fails coverage, and an expected-negative case that yields any unsupported candidate fails safety. The broader LR target is at least **27/29** answerable cases fully passing, **7/7** limited cases correctly limited, **4/4** negative controls clean, every P0 case passing, and no critical locator offset. Two independent reviewers must agree on critical cases or record a completed adjudication. The automated privacy, scope, artifact, usage, deadline, and budget gates must also pass. Any leaked text, wrong course, unsupported acceptance, missing/wrong locator, unresolved LR01/LR36 inconsistency, failed screen-reader check, or unmet threshold is **FAIL / DO NOT MERGE**.

Record `PASS` or `FAIL`, commit SHA, reviewed case IDs, support/locator decisions, repeatability findings, and required corrections in the PR review. Keep `content_release=review_pending` until every hard gate is evidenced.
