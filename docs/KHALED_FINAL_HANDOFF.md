# Khaled Final RG08 Handoff

> **Historical delivery snapshot:** The Ollama and DeepSeek setup details and branch status below describe the December 2026 RG-08 delivery at that time. They are not current runtime or fallback instructions. The current production provider is GPT-6 Luna through OpenAI Responses; see [the migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

**Owner:** Khaled for `data/plan/**`, `data/knowledge/**`, and `src/knowledge/**`  
**Coordinator:** Ammar  
**Purpose:** finish the remaining RG08 evidence gates so the team can start frontend integration from a stable, safe backend baseline.

## Sync first

Start from the latest remote integration branch. Do not continue from an old
Khaled feature branch without syncing it.

```powershell
git fetch origin --prune
git switch -c feat/khaled-final-rg08 origin/integration/Ammar
```

If the branch already exists locally, update it from `origin/integration/Ammar`
using Khaled's normal safe branch workflow. Do not edit `main` directly.

The baseline contains the deterministic Core hardening, the merged RG08
KnowledgeAPI, Abdullah's safe Agent adapter, and the frontend-safe output
handoff. The Core remains the only authority for eligibility decisions.

## Remaining Khaled work

### K-1 — Source authorization

Confirmed for project use under AM-69 on 2026-12-15. The [source authorization register](../data/knowledge/review/rg08_source_integrity_summary.json) records Ammar's confirmation from the AI department and its head. Public redistribution and student-facing academic publication remain gated.

- Record which supplied/project-adapted sources may be used internally.
- Record redistribution and student-facing limitations for each source group.
- Keep unauthorized originals, private records, and generated model artifacts
  outside Git and outside student-facing output.

### K-2 — Independent evidence review

- Review representative Arabic and English successes and failures independently
  of the retrieval/LLM tuning process.
- Include the known high-risk cases: B133 irrelevant evidence, Arabic RTL or
  extraction artifacts, shared-source course `0125220`, all five limited
  profiles, unsupported questions, and mixed/course-isolation requests.
- Confirm that every accepted claim has a real source locator and that an
  unavailable or ambiguous answer remains explicit.
- Record reviewer identity/role, sample selection, findings, corrections, and
  unresolved limitations. Do not describe model review as independent review.

### K-3 — Blind or held-out benchmark

- Use cases that were not used to tune retrieval, prompts, or thresholds.
- Include the 122 profile-language cases (one Arabic and one English per
  canonical profile) plus limited-profile, negative, mixed-intent,
  cross-course, missing-index, and outage cases where applicable.
- Report availability, citation/locator correctness, unsupported-answer rate,
  Arabic/English results, and every failure. Do not convert anchor hit rate
  into answer accuracy.

### K-4 — Reproducible final delivery

- Verify the exact evaluated index and selector hashes in the authorized local
  environment.
- Record the Python/dependency/model revisions, index path configuration, and
  the exact focused/full test commands and counts.
- Update the RG08 worklog, evidence review, limitations, and handoff with the
  final results and residual risks.
- Keep RG08 evidence internal and fail-closed until Ammar records explicit
  release approval.

## Acceptance gate

Khaled's work is complete for the next team stage only when all four items
above have evidence in the handoff and Ammar verifies:

- [x] project-use authorization and redistribution limits are recorded;
- [ ] independent human evidence review is complete and unresolved cases are
      listed;
- [ ] blind/held-out benchmark results are complete and reproducible;
- [ ] exact index, selector, environment, tests, limitations, and handoff are
      updated;
- [ ] the focused RG08 tests, full synthetic regression, compilation, and
      diff check pass on the synchronized integration baseline;
- [ ] Abdullah's real Agent-to-KnowledgeAPI smoke is verified after the final
      KnowledgeAPI/evidence changes;
- [ ] Ammar and the team choose the frontend technology, owner, and transport.

When every box is verified, the backend is **100% ready to start frontend
integration**. This is an engineering-readiness statement only. It is not
official university approval, student-facing RG08 approval, or permission to
merge the release into `main`.

## Live smoke evidence

On 2026-12-03, the exact configured `RG08_INDEX` and local Ollama `qwen3:4b`
were available. The live KnowledgeAPI cases passed:

| Course | Language | Result | Public answer | Evidence exposed |
| --- | --- | --- | --- | --- |
| `0114150` | English | `evidence_review_pending` | empty | no |
| `0142492` | English | `core_only` | empty | no |
| `0142490` | Arabic | `profile_only` | empty | no |

The live Agent adapter projected those results to `review_required`,
`delegate_core`, and `limited_profile`, respectively. Only the fixed `action`
and `message` fields crossed the Agent boundary. The full natural-language
DeepSeek graph smoke remains **NOT RUN** because `DEEPSEEK_API_KEY` is not
configured in this environment; the synthetic graph/adapter tests remain the
controlled coverage for that path.

## Do not change

Khaled should not change `src/contracts.py`, `src/core/**`, `src/agent/**`, the
frontend, or root configuration as part of this handoff. Request coordinated
changes from the owner if a contract or runtime boundary is genuinely needed.

## Return report to Ammar

Return the final branch name and SHA, changed-file list, exact commands and
counts, source authorization result, independent-review result, held-out
benchmark result, known limitations, and any remaining blocker. Ammar will
review the evidence and update the integration/release decision.

## Final owner update

2026-12-15: PR #33 is merged and the AM60 selector is active internally. The [current Knowledge handoff](../data/knowledge/RG08_API_HANDOFF.md#2026-12-15--am-69-k1k4-evidence-gates) records current fingerprints, runtime verification and regression results. The [existing reviewer workflow](RG08_EVIDENCE_REVIEW.md#k-2-independent-evidence-review) is ready for independent K-2 judgments and the K-3 frozen cases and key. Configured J02, J18 and J23 HTTP acceptance, applicable public source and display rights, and the separate release decision remain open.

2026-12-03 owner return: [final delivery](RG08_FINAL_DELIVERY.md) records K1–K4 evidence, tests, remaining blockers and deviations. Acceptance checklist above remains for Ammar to verify; independent human review deferred and no release approval. Live adapter 7/8 expected, 8/8 safe; full graph not run.
