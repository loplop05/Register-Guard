# RegisterGuard

RegisterGuard is an AI-assisted course registration advisor for a small,
reviewed pilot catalog. It explains deterministic eligibility decisions and
does not register courses or claim seat availability.

## Local setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

There is no web frontend yet. The future web client will call the shared Agent
workflow and deterministic Core contracts.

Course decisions are computed by `src/core/`; the agent may explain results but
must not decide eligibility.
