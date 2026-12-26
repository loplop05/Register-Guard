# Remaining work — prioritized execution backlog

Use these IDs in the single GitHub tracker. Status is verified against the current commit, not a percentage of code written. All tasks start open until supported by fresh or still-applicable evidence. Keep one active implementation task at a time where files overlap.

| ID | Priority | Task / completion evidence |
|---|---|---|
| RG-F01 | P0 | Refresh remote state, current code, reviews, CI and existing gate checklist. Record SHAs, reproducible startup and sanitized baseline conversations, latency and costs. |
| RG-F02 | P0 | Improve answer quality. Trace poor actual responses across prompts, classification, routing, model settings, memory, context truncation, templates, validation/fallback and retrieval. Fix demonstrated causes; compare the same realistic cases before and after. |
| RG-F03 | P0 | Verify latest plan context from actual React state to validated API/Agent/Core. Change selections in active conversation; prove current state wins, completed vs desired vs hypothetical remain distinct, no cross-session access. |
| RG-F04 | P0 | Implement genuine streaming where safe. Provider → backend → frontend, validated output boundary, cancellation, errors, RTL/Markdown, no duplicate messages, meaningful processing states. Prove incremental transport and actual browser rendering. |
| RG-F05 | P0 | Validate full Agent routing and tool execution. Trace representative routes, correct tool arguments and results, follow-ups, mixed intents, failures and bounded calls. Core stays sole eligibility authority. |
| RG-F06 | P1 | Verify RAG/source integrity and approved publication boundaries. Check fingerprints, candidate inactive, citations and unsupported controls; correct only demonstrable defects. Document missing evidence/coverage limitations. |
| RG-F07 | P1 | Execute focused bilingual acceptance suite in 02_ADVISOR_ACCEPTANCE.md, with actual application and synthetic data. Record actual outputs and explicit Ammar acceptance. |
| RG-F08 | P1 | Verify UI/API workflows, course tree, planning, eligibility, user guide, keyboard/labels/RTL/mobile/reflow and chat UX. Repair regressions only; no unrelated redesign. |
| RG-F09 | P1 | Verify privacy/security/performance/spend guardrails, fallback and stream-specific cancellation/accounting. Record actual timings and costs; use existing limits. |
| RG-F10 | P2 | Run final regression, dependency audits, lint/typecheck, builds and CI on final candidate; reconcile failures/skip counts honestly. |
| RG-F11 | P2 | Reconcile existing approvals and required new targeted reviews for changed scope. Update PR description and verify exact final SHA. |
| RG-F12 | P2 | Prevent automatic Pages/public deployment before final main merge. Verify triggers and other deployment integrations; keep authorized manual workflow. |
| RG-F13 | P2 | Merge approved candidate into `integration/Ammar`; validate actual integration commit and smoke-test integrated product. |
| RG-F14 | P2 | Create/update one final integration-to-main PR, satisfy protection/checks/reviews, merge and verify final `main` commit. |
| RG-F15 | P2 | Close tracker with concise evidence summary, final SHAs, limitations, release readiness and no-deployment confirmation. |

## Implementation notes for highest priorities
- RG-F02: favor a coherent natural response assembled from validated facts, relevant prior turns and student preferences, rather than concatenating generic canned paragraphs. Keep deterministic decisions and ungrounded model output separate. Do not reduce safety to make answers sound better. Do not claim course difficulty/workload without data; explain assumptions and ask for preferences if needed. Keep existing model; evaluate reasoning/config changes against quality and cost.
- RG-F03: inspect real client payload, backend context validation and graph checkpoints. The backend recomputes authoritative eligibility, never trusts client-supplied status. Bind every turn/stream to its own validated plan snapshot; if the plan changes midstream, cancel or clearly invalidate stale output and ensure the next turn uses new selections. Do not mutate real plan from a what-if question.
- RG-F04: inspect existing protocol and deployment compatibility; choose the smallest appropriate streaming extension (e.g. POST fetch stream/SSE framing) without breaking existing clients. Only expose independently validated semantic units or deterministic verified text. Buffer full drafts when validation requires it. Clearly distinguish progress events, safe content chunks, completion, failure and cancellation. A UI typing effect is not streaming. Preserve access controls and budgets for long-lived requests, abort upstream work where supported, settle usage conservatively after cancellation, and never retry after visible partial content in a way that duplicates or contradicts it.
- RG-F05: retain graph rather than rebuilding. Trace minimal route → tool → validated result → response → frontend. Not every query requires Core and Knowledge. When needed, both can contribute with correct scope. Detect routing regressions, irrelevant clarifications, stale tool results and unnecessary loops. Never expose private graph state or internal evidence to public clients.

## Existing blockers and dispositions
| Item | Baseline / required disposition |
|---|---|
| Official PR approvals | Both recorded on `da7baa6` as verified 24 Dec. Not a current blocker for that SHA; fresh reviews where changed scope or branch protection requires. |
| Security audits | Prior failures reportedly resolved by supported dependency upgrades; rerun after edits. No suppression. |
| Advisor response experience | Ammar reports poor quality. Open until practical acceptance. |
| Streaming | Reported absent. Verify baseline and deliver safe real streaming. |
| Plan awareness | Designed and historically tested, but live state changes need fresh end-to-end evidence. |
| Knowledge | Narrow MVP approved. Historical LR01, LR33–36 positive coverage/repeatability failures remain documented. V6/pilot scope and missing source-specific approvals are not unrestricted publication. Abstain for unavailable/unapproved evidence. |
| Pages | Previously reported auto-deploy on main; confirm actual workflow and make manual before merge. |
| Deployment | Not authorized in this handover. Hosting access/budget remain separate. |

Do not resurrect old requirements that Ammar explicitly deferred. A real defect found in the focused acceptance suite must be fixed or explicitly remain a blocker; do not simply relabel it as deferred.
