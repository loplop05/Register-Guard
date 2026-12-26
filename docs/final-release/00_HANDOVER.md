# RegisterGuard — Final release handover

**Issued:** 24 December 2026 | **Coordinator:** Khaled Alzeer | **Authorizing lead:** Ammar Alharoun

## Mission
Complete the real RegisterGuard university MVP, with particular attention to the quality of the AI Advisor, real streaming and the existing LangGraph Agent. Coordinate remaining work from Ammar, Abdullah and Khaled through a single implementation workflow. Deliver verified code into `integration/Ammar`, then `main`. This is a release closeout, not another roadmap.

## Start here
1. Read existing `AGENTS.md` (if present), current `docs/INTEGRATION_GATE_CHECKLIST.md`, repository runbooks, PR #60 and its reviews. The repository implementation is the technical authority. Do not overwrite existing instructions.
2. Fetch current remote refs; inspect open PRs, working tree, review states, branch protection, CI and deployment triggers. Preserve uncommitted work; never reset or force-push it.
3. Read [remaining work](01_REMAINING_WORK.md), [Advisor acceptance](02_ADVISOR_ACCEPTANCE.md), [release checklist](03_RELEASE_CHECKLIST.md) and [progress log](04_PROGRESS.md).
4. Create or reuse one GitHub issue using [tracker template](05_GITHUB_TRACKER.md); assign Khaled if allowed. Use the same task IDs throughout. GitHub issue = status/links; these files = requirements and evidence summary. Avoid duplicate trackers.
5. Reproduce the current product before edits. Implement and validate in priority order. Update progress on each verified milestone. Do not wait for another planning prompt.

## Repository and baseline
- Repository: https://github.com/loplop05/Register-Guard
- PR: https://github.com/loplop05/Register-Guard/pull/60
- Feature branch: `feat/openai-migration`; target: `integration/Ammar`; final branch: `main`.
- GitHub metadata and review records inspected 24 Dec 2026: PR #60 open, ready, mergeable, not merged. Head `da7baa66621b85283d03cbb30a85164e018f0598`; base `34501cfea01481f80f3a3e3a98de9c46f76ea53f`.
- Abdullah (`abdullahabutaleb`) recorded APPROVED on that exact head 22 Dec 2026 21:42 UTC; Khaled (`khaledAlzeer`) recorded APPROVED on that exact head 23 Dec 2026 09:05 UTC. Earlier changes-requested reviews are historical. Recheck effective review requirements and whether new changes invalidate approvals.
- Last reported main: `db11eafd30acf285f469426eefadfc954a6a0dbb` (not refreshed in this package).
- [CI run 51137413186](https://github.com/loplop05/Register-Guard/actions/runs/51137413186): both jobs passed according to PR description and both reviews. Recorded 953 Python passed, 1 platform skip, 355 subtests; 98 frontend tests; lint, typecheck, build, container build/import, zero-finding Python/npm audits. These are baseline reports, not new test runs by the package author.
- Abdullah recorded 42 focused tests; Khaled recorded 112 focused offline tests. Neither claims new independent paid live semantic scoring. Khaled's local overlay differed from final pinned dependencies; exact-head CI is the pinned dependency evidence.
- Ammar subsequently reported unsatisfactory Advisor answers and no streaming. These are product concerns; reproduce and measure them on the current code before assigning root cause.

## Ownership and authorization
Khaled is authorized by Ammar to coordinate and implement remaining work across Core/API/frontend/integration (Ammar), Advisor/Agent (Abdullah), and RAG/Knowledge (Khaled). Use one implementation worktree/session; ask collaborators to review rather than concurrently editing the same files. Khaled may coordinate merges subject to actual repository permissions, required genuine reviews and branch protection. Ammar retains product acceptance and public deployment authorization. For changes Khaled authors, obtain independent eligible review; do not self-certify or impersonate another reviewer. If branch protection requires a particular reviewer or permission, comply or record the blocker.

## Non-negotiable constraints
- Deterministic Core is the only eligibility authority; no AI override, invented academic rules, false course availability or registration approval. Preserve validated contracts, IDs and leading zeros. Unknown rules stay uncertain.
- Preserve LangGraph, actual React/FastAPI application, validated catalog, evaluated RG08 index and active selector; candidate index stays inactive. No alternate production LLM or automatic model fallback. Retain configured OpenAI model `gpt-6-luna` and existing Responses API boundary; changes to model require separate approval. Deterministic fallback remains available.
- Keep `content_release=review_pending`. Withhold unsupported/unapproved source-specific answers and citations. Private artifacts stay private. Use synthetic student records only. Provider context minimized, `store=False`, backend-only secrets, no private evidence or raw conversation logs in public Git.
- Preserve authentication, proxy/origin/session isolation, rate limits, persistent spending controls, 30-second total deadline and bounded retries. No SDK/application retry multiplication; at most one transient application retry inside deadline.
- Existing approved paid evaluation cap is $5 cumulative, last reported conservative bound $0.81038475; verify current ledger before calls. Never reset the cap/ledger or assume remaining funds. No paid calls in ordinary CI.
- Approved simplified MVP scope: focused bilingual browser acceptance and targeted independent reviews. Exhaustive 122-case K3, three-run matrix and formal screen-reader speech certification remain deferred. Retain keyboard, labels, focus, RTL/LTR and mobile/reflow checks. Historical failures must not be rewritten as passes.
- No public deployment, paid hosting setup, release tag that triggers deployment, or unrelated feature work. Make Pages deployment manual before main merge. Do not bypass security checks or branch protections.

## Done means
All mandatory tasks in the release checklist are supported by real evidence, Ammar accepts the actual Advisor experience, relevant reviewers cover the final code, and the verified integration-to-main PR is merged. Report final SHAs, checks, known limitations and deployment readiness separately from deployment itself.
