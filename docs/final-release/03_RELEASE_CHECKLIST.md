# Final integration and release gates

Every checkbox needs evidence linked to the relevant SHA. Do not tick from historical results after affected code changes. Keep current repository gate rules; this checklist complements rather than overrides them.

## A. Candidate readiness
- [ ] RG-F01–F09 complete, or a documented noncritical limitation accepted by Ammar; no unresolved critical defect.
- [ ] Advisor real bilingual browser acceptance and Ammar's actual product acceptance recorded.
- [ ] Current-plan synchronization, Agent execution, safe genuine streaming, cancellation and deterministic fallback verified.
- [ ] Core statuses, missing prerequisites, credits and alternatives match actual verified rules; no invented policy, IDs or citations.
- [ ] RG08 evaluated index and selector match approved fingerprints below; candidate remains inactive; `content_release=review_pending` preserved.
- [ ] Unsupported/unreviewed Knowledge scope abstains; source access/permission not expanded; private source artifacts not committed.
- [ ] Auth/session/origin, rate/concurrency, deadline, retry and persistent budget controls verified for normal and streaming routes; provider credentials backend-only; no leakage to logs or bundle.
- [ ] Keyboard, labels, focus, RTL/LTR, reflow and mobile checks pass. Formal screen-reader speech certification remains deferred.

Approved fingerprints reported and reviewed at baseline:
- Evaluated index SHA-256: `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`
- Active selector SHA-256: `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`
Do not modify pins to make failing validation pass. Use repo-defined locations and fingerprint commands.

## B. Regression and review
- [ ] Run existing full backend/frontend suites and focused new regression tests. Record command, environment, exact SHA, passed/failed/skipped and reason for each relevant skip.
- [ ] Lint, typecheck, compilation/dependency consistency, production build and existing container/Pages build checks pass as applicable.
- [ ] Python/npm security audits pass; no silenced findings or bypass.
- [ ] Exact-head CI required jobs green; PR description states actual scope and remaining limitations, not historical-only claims.
- [ ] Genuine reviews cover final changed scope and actual branch protection. Baseline PR #60 has Khaled/Abdullah approvals on `da7baa6`; preserve them as historical evidence and obtain any new required approvals. If Khaled authored changes, obtain independent eligible review. Ammar confirms product acceptance and any required release decision. Do not dismiss real objections to force merge.

## C. Integration and main
- [ ] Inspect automatic deploy triggers (GitHub Pages and any external auto-deploy integrations). Change Pages deployment to manual `workflow_dispatch` before merging main, preserving build/CI checks and later authorized deployment. If external automatic public deployment cannot be disabled within permissions, stop before main merge. Do not trigger deployment.
- [ ] Keep changes in existing `feat/openai-migration` / PR #60 if appropriate and authorized; otherwise use a narrowly scoped follow-up PR targeting `integration/Ammar`. Avoid conflicting PRs. If merging baseline separately, make sure the improved candidate is integrated and verified before main.
- [ ] Merge only after required checks/reviews pass. Record exact source and resulting integration SHA and PR link. Verify merge tree and clean status.
- [ ] Smoke-test actual integrated frontend/backend and run required integration CI; no release if regressions appear.
- [ ] Compare `integration/Ammar` against current `main`, create/reuse final release PR, confirm approved code and manual deployment trigger are included. All mandatory checks and reviews green.
- [ ] Merge into `main` via protected PR workflow. Fetch and verify final SHA and remote status; inspect final CI and confirm no public deployment triggered.
- [ ] Close tracker only after evidence is recorded. No public deployment or release tag that would cause deployment; obtain separate hosting/budget/access authorization later.

## D. Consolidated closeout
Record final PR links, SHAs, test counts, security results, Advisor before/after examples, streaming traces and timing/cost summary, plan snapshot test, Agent routes, Knowledge limitations, reviewer links and remaining blockers. State one of: BLOCKED, READY FOR INTEGRATION, INTEGRATED / MAIN PENDING, MAIN VERIFIED / NOT DEPLOYED. Do not claim deployment readiness beyond the verified scope. Report protected preview setup separately; a passing container build is not a deployed application.
