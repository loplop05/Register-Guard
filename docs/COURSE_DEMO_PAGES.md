# GitHub Pages course demo

This site is a **course presentation**, not university registration software.
The URL is `https://loplop05.github.io/Register-Guard/` after the main-branch
Pages workflow succeeds.

GitHub Pages hosts static files and cannot run the Python API. The Pages build
therefore exports a public catalog and one saved Core result per course using
`python -m scripts.export_pages_demo`. Each result uses a synthetic request:
no completed courses, exactly one desired course, no message, and no academic
facts. The browser rejects any other eligibility request and explains the
limit. It does not calculate a new eligibility status or send a request to
`/api/v1`.

The AI Advisor remains disabled, and no RG-08 evidence or citations are
published. The full local version still uses FastAPI, the deterministic Core,
and the existing gated Advisor. The independent K2/K3 evidence review and
student-facing release gate remain separate from this course demo.

## Verify locally

From the repository root, use Python 3.11 and the declared dependencies:

```powershell
python -m pytest -q
python -m scripts.export_pages_demo
cd frontend
npm ci
npm run test:unit
npm run lint
npm run build -- --mode pages
npm run preview -- --mode pages --host 127.0.0.1 --port 4173
```

Open `http://127.0.0.1:4173/Register-Guard/`. The browser test
`python frontend/scripts/pages_demo_qa.py` checks the catalog, a saved Core
result, the closed Advisor, both languages, and 320px reflow while that preview
is running.

The Pages workflow runs on pushes to `main`. In the repository Settings →
Pages, set Build and deployment → Source to **GitHub Actions**. Its build output
is `frontend/dist`; only that output is published.
