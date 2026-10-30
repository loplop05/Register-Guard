# Core logic

This package owns the deterministic RegisterGuard decisions:

- `catalog.py` loads and validates Khaled's reviewed CSV data.
- `checker.py` computes eligibility without an LLM or retrieval call.
- `alternatives.py` selects at most three stable, verified alternatives.

Unknown, ambiguous, malformed, or unreviewed data must never produce an
`eligible` result. Course IDs remain strings so leading zeroes are preserved.
