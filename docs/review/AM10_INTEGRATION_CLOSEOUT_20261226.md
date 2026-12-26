# AM-10 integration closeout — 26 December 2026

Status: release audit complete; owner-authorized final merge execution. This file is the pre-merge evidence snapshot. Verified final SHAs and execution outcome are recorded in [tracker #61](https://github.com/loplop05/Register-Guard/issues/61) and the [v1.0 release record](https://github.com/loplop05/Register-Guard/releases).

## Authorization and baseline

Ammar authorized completing repository checks and merging remaining work into `integration/Ammar`, then explicitly included the five historical branches. Main merge, release publication and deployment are not performed by this closeout.

- Feature candidate: `5b1928ab28d49a821306e9e5cd4155e2016191f2`; reviewed PR #60.
- Verified Integration merge: `89ca509ac814de8ac4144970525006f078324fb8`, parents `34501cfea01481f80f3a3e3a98de9c46f76ea53f` and `5b1928ab28d49a821306e9e5cd4155e2016191f2`. Its file tree is identical to the candidate.
- Main remains `db11eafd30acf285f469426eefadfc954a6a0dbb`.
- Work is isolated on `codex/am83-integration-closeout`; the branch label is not a new roadmap task. The primary checkout and teammate branches are untouched.

## Repository administration verified and applied

- Both `main` and `integration/Ammar` now require a PR, one approving review, stale-review dismissal, last-push approval by someone else, resolved conversations and up-to-date `regression` / `preview-image` checks bound to GitHub Actions app 15368. Enforcement includes administrators. Force pushes and branch deletion are disabled; no bypass is configured. Auto-merge remains disabled.
- `.github/workflows/deploy-pages.yml` is `disabled_manually`. Its integrated YAML contains only `workflow_dispatch`, with no push trigger. The existing static site remains published; no new deployment was triggered.
- Repository Webhooks page and authenticated API show zero hooks. Installed repository apps were Codex, Cursor, Devin and Graphify; no hosting app was listed.
- Signed-in Railway showed one accessible workspace, Ammar Al-Haroun's Projects, and zero projects. No service or deployment was created. This does not certify accounts/workspaces outside this account's access.
- GitHub deployment records observed only the existing `github-pages` environment.

## Separate historical branch review

63 remote branch tips were already ancestors of the candidate. Six remaining tips were reviewed individually. Three-way previews exposed conflicting old Agent/Core code, dependency files and release documentation; those conflicts were reported before reconciliation. Current reviewed product files are retained explicitly. This is history consolidation, not reintroduction of obsolete code or provisional academic data.

| Branch | Source | Resolution |
| --- | --- | --- |
| `feat/abdullah-agent` | `c3e111a` | Superseded Agent prototype, empty evidence scaffold and provisional synthetic files; retain reviewed Agent, catalog and dependency tree. |
| `feat/ammar-core-input-validation` | `0f88f00` | Current Core includes the validation behavior and expanded safety tests. Keep current release CI. Preserve the original UI specification in a dated archive. |
| `feat/ammar-doc-cleanup` | `0ca0cc8` | Old document moves and status snapshots conflict with newer canonical paths, source gates and memory. Retain current files; original organization remains in history. |
| `feat/ammar-ui-director-skill` | `8de7c63` | Restore the five UI Director skill/reference files. Correct only the obsolete no-frontend stack statement. |
| `feat/ui-ammar-design-system` | `934c700` | Visual assets already match current files, except corrected license whitespace and newer screenshots. Keep the completed current handoff. |
| `fix/abdullah-am81-advisor-regressions` | `bfac630` | All six named regression functions (seven parameterized cases) and contextual eligibility fixes are already in the reviewed runtime. Keep newer race/recovery fixes. |

Each branch has a separate two-parent reconciliation commit, retaining its original history. Reconciliation uses the current tree deliberately, plus the restored skill and archived specification. Original source branches are unchanged. All 69 inspected remote branch tips are ancestors of this proposed consolidation. No runtime, catalog, protected artifact, active workflow, frontend, contract or dependency file differs from Integration.

## Verification

On candidate `5b1928ab28d49a821306e9e5cd4155e2016191f2` using the existing project Python environment:

- `python -m pytest -q`: **1007 passed, 1 skipped, 355 subtests passed**, 46.48 seconds. The skip is the Linux-only command branch on Windows.
- `npm ci`: success, 169 packages audited, zero findings.
- `npm run test:unit -- --maxWorkers=1`: **118 passed across 15 files**, 38.17 seconds. One worker follows the documented contention limitation; assertions and time limits are unchanged.
- `npm run lint`, `npm run typecheck`, `npm run build`, `python -m compileall -q src tests`, and `python -m pip check`: PASS.
- `python -m pip_audit` and `npm audit --omit=dev`: zero known vulnerabilities.
- Production build retains the existing 769.10 kB JavaScript chunk warning.
- Exact-head [CI 51955092953](https://github.com/loplop05/Register-Guard/actions/runs/51955092953) passed both jobs, including the Linux container build/import and static build. Linux reports 1008 backend tests, 355 subtests and 118 frontend tests. This CI result is distinct from the local Windows count.
- Integration validation was explicitly dispatched on `89ca509ac814de8ac4144970525006f078324fb8`: [run 51986887629](https://github.com/loplop05/Register-Guard/actions/runs/51986887629). **PASS**, both regression/security and Linux image jobs completed successfully on the actual Integration merge SHA.
- Actual loopback smoke on the unchanged integrated product tree: backend health OK, 61 Catalog courses, synthetic OOP eligible and Big Data ineligible with prerequisite 0142334; built frontend HTML and JavaScript asset served successfully. Advisor messaging disabled, provider keys removed from the child environment, zero provider requests. Both owned API/frontend processes stopped.
- The consolidation preserves the tested product tree byte-for-byte; no duplicate functional rerun is claimed for documentation-only additions. Its own PR CI and link/ancestry/whitespace checks remain required.

No paid model calls, protected source transfers, fabricated reviews, review dismissals, deployments or main mutations occurred. Academic `review_pending` and original index/selector pins remain unchanged. Earlier evaluation failures and approved K3/screen-reader deferrals remain historical limitations.

## Remaining protected steps

The historical consolidation must pass its own CI and receive a genuine independent approval before it can merge into Integration. The new protection applies to this work too. Then verify all branch tips are ancestors of remote Integration and refresh the final Integration-to-main PR. Main merge needs its required checks/review and Ammar's explicit authorization. Keep tracker #61 and the draft release pending until main is verified.

Input: reviewed release plus historical Git branches. Processing: compare content, preserve newer verified behavior, retain original histories and check the protected result. Output: integrated MVP and a reviewable consolidation, with deployment disabled. Teammates' working branches are never rewritten.

## Final owner authorization

Ammar explicitly approved merging #62 and #63 and a temporary exception to `required_approving_review_count` and `require_last_push_approval` for those two merge operations. The original protection is saved and restored immediately after each operation, including on failure. Administrator enforcement, strict CI, conversation resolution and force-push/deletion restrictions are preserved. No GitHub reviewer approval is claimed for this owner-approved exception.

Final execution is verified against actual GitHub merge results, exact-head CI and final branch state before tracker closure. Main remains undeployed. This dated audit does not claim a future merge SHA; the final execution record links above contain the verified outcome.
