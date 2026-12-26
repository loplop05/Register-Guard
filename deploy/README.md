# Managed university preview

One Railway service builds the React frontend and serves it with FastAPI using
the root Dockerfile. HTTPS is managed by the host. No Nginx, separate frontend
host, identity service or staging infrastructure is required. The Dockerfile is
a build package, not another running service. No hosting account is configured
and no deployment has occurred.

Use one replica and one Uvicorn worker. `src.api.preview:create_app` serves the
SPA, authenticates individual pilot users with HTTP Basic over HTTPS, and passes
their validated identity into the existing Advisor proxy boundary. Client identity
headers are replaced. Health alone is public for managed health checks. No new
login UI, real student records or university registration is provided.

## Required private configuration

Set these only as managed runtime secrets, never frontend/build variables:

| Variable | Value |
| --- | --- |
| OPENAI_API_KEY | Backend-only OpenAI project key |
| OPENAI_MODEL | gpt-6-luna |
| RG_PREVIEW_USERS_JSON | JSON object of individual usernames and separate random ASCII passwords, each at least 20 characters |
| RG_ADVISOR_MESSAGING | proxy |
| RG_ADVISOR_ORIGIN | Exact managed HTTPS origin, without trailing slash |
| RG_ADVISOR_PROXY_SECRET | Separate random ASCII secret, at least 32 characters |
| RG08_INDEX | /data/rg08_full_index.json |
| RG08_INDEX_VERSION | evaluated |
| RG08_PROJECT_INFORMATION_INDEX | disabled until the authorized projection is available |
| RG_PREVIEW_LEDGER | /data/openai-budget.json |
| RG_PREVIEW_BUDGET_USD | Explicit cumulative cap for this preview, e.g. 1 |

Attach one persistent volume at `/data`, writable by UID 10001. Privately upload
the approved index to that volume, outside the image and web root. Do not upload
raw academic sources or traces to public storage. Factory startup verifies index
SHA-256 `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf`
and selector SHA-256 `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`.
The embedding cache also uses `/data`; the first retrieval may load the approved
public embedding model. Prewarm before practical Knowledge testing.

The service reserves cost before provider calls and persists reservations before
sending. Restarts retain unsettled reservations conservatively. Never delete the
ledger to reset spend. Do not run multiple replicas/workers against this file.
Keep the existing 30-second deadline, 16 KB message limit, two concurrent jobs,
six messages/minute/user and 30 total/minute. Also configure Railway's account
usage limit/alerts and an isolated provider project. Runtime secrets never enter
the frontend stage. LangSmith tracing is disabled for privacy and to reduce
exposure to the transitive orjson dependency.

## Activation and rollback

After account/cost/access authorization, deploy the reviewed commit using its
Dockerfile; set managed health path `/api/v1/health`, attach the volume, provision
secrets/index and generate the HTTPS domain. Update the exact origin and redeploy.
Verify unauthenticated access is denied, authenticated SPA deep links work,
forged identity headers cannot impersonate users, wrong origins fail, rate/cost
limits hold, and real English/Arabic messages work. Verify Core results and
representative Knowledge answers/abstentions against the approved MVP checklist.
Source-specific approval is still required before displaying syllabus citations.

Rollback by selecting the previous verified deployment in Railway. Keep the same
private index and budget volume; verify health, login and critical workflows.
Conversations are in memory and reset on restart. Revoke preview access by
removing the affected credentials from the runtime secret and redeploying.

The dependency audit must remain visible. Four orjson advisories have no fixed
release listed as of the current audit. App JSON uses standard JSON/Pydantic;
remote LangGraph SDK endpoints are unused, and tracing is disabled. The full
regression observed zero orjson loads/dumps calls, which reduces demonstrated
exposure but does not prove all future paths unreachable. No public launch or
security exception is implied. A time-bounded protected-preview risk decision
must be explicit; new reachable usage requires remediation before proceeding.

Expected initial budget: roughly $15–30/month depending on measured RAM/CPU,
plus OpenAI usage. Railway Hobby starts at $5/month with $5 included usage;
RAM is $10/GB/month, CPU $20/vCPU/month, volume $0.15/GB/month and egress extra.
Confirm an explicit monthly limit before creating a paid service. Pricing source:
https://docs.railway.com/pricing/plans . Actual cost is unmeasured.
