# Private deployment preparation

Status: templates only; no account, service, TLS endpoint or deployment exists.
The installed dependency audit also reports four unresolved advisories in
transitive `orjson 3.13.0`; no fixed release is listed by the audit. Deployment
must wait for an accepted remediation. Do not suppress the findings or downgrade
blindly. Pip and pytest were updated locally to remove their audit findings.
Full Knowledge release remains blocked on source artifacts and independent review.
Disabling the separate V6 projection here does not approve reduced release scope.
Do not enable student access until the full acceptance gates pass.

Use one Linux host, one API worker and Nginx serving the built React app on the
same HTTPS origin. An existing identity service must authorize every request.
The API binds loopback only. No browser API base URL or CORS wildcard is needed.
This avoids a separate frontend host and cross-origin session configuration.
No host, identity provider, recurring cost or public access has been approved.

## Build and provision

Create an immutable release directory under `/opt/registerguard/releases/<commit>`.
Use Python 3.11 and Node 22; install `requirements.txt`, `requirements-rg08.txt`
and `sentence-transformers>=3,<6` in its virtual environment. Run the complete
regression suite before packaging. Run `npm ci`, `npm run test:unit`,
`npm run lint`, `npm run typecheck` and `npm run build` in `frontend`.
The regular build uses `/api` on the same origin; do not use Pages mode.

Provision the approved index separately into `/var/lib/registerguard`, read-only
to the service. Its SHA-256 must be
`5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`.
The deployed selector must match
`cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`.
Run `matches_runtime_artifacts` before starting. Prewarm the approved multilingual
E5 embedding model into `/var/cache/registerguard/huggingface` as the service user;
offline flags prevent production downloads. Keep private sources, traces, the V6
projection and credentials out of build artifacts, Git and public web roots.
Provision the full authorized source set separately once recovered and reviewed.

Create the unprivileged `registerguard` service account. Install private backend
configuration from `backend.env.example` into `/etc/registerguard/backend.env`.
Set the exact HTTPS origin and a separate random ASCII proxy secret of at least
32 characters. Never reuse the OpenAI key as this secret. Use an isolated provider
project with an operator-enforced spending limit and billing alerts. The app's
token/rate/deadline controls do not enforce a durable monetary limit across restarts.
The synthetic evaluation budget and production billing are separate approvals.

## Proxy and activation

Install `registerguard.service` and point `/opt/registerguard/current` at the
verified release. Backend readiness is a loopback operator health check;
messaging must be verified through the authenticated HTTPS origin.

Render `nginx.conf.template` into a private root-owned configuration using an
explicit envsubst allowlist: `RG_HOSTNAME`, `RG_TLS_CERTIFICATE`,
`RG_TLS_PRIVATE_KEY`, `RG_AUTH_VERIFY_URL`, `RG_ADVISOR_PROXY_SECRET`.
Do not substitute Nginx variables such as `$host` or `$rg_subject`.
The auth verification URL must be a trusted private or verified HTTPS endpoint.
Do not log rendered configuration, proxy headers, keys or message bodies.
Validate with `nginx -t` before any reload. Install valid TLS certificates;
never bypass certificate validation. Configure host firewall ingress for the
approved private audience and HTTPS only; do not expose port 8000.

An unauthenticated request must fail at the proxy; forged subject/secret headers
must not gain access. Verify oversized requests fail, ingress limits return 429,
unapproved origins fail message/reset requests, sessions stay isolated, and
authorized English/Arabic synthetic messages pass. Verify Core results and
Knowledge citations against the full accepted release scope. Failure of the
identity service must deny access. No deployment is ready before these checks.

## Rollback

Record the previous release commit and index fingerprint before activation.
On failure, stop messaging access at the identity gateway, restore `current` to
the previous verified release, restart the API and check authenticated health,
readiness and critical workflows. Keep the prior private artifact versions;
never overwrite them with a candidate. In-memory conversations are lost on restart.

CI runs in `.github/workflows/release-validation.yml`. Deployment is intentionally
not automated until a real target, identity service and protected environment
are supplied and verified. These templates have not been exercised on a Linux host.
