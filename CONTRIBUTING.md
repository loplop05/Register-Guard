# Contributing

Use a feature branch and open a reviewed pull request targeting `main`.
Keep commits small and do not edit another teammate's owned directories.

Before opening a PR:

```powershell
python -m pytest -q
```

Shared contracts in `src/contracts.py` are an integration boundary. Contract
changes require team agreement and a review from the integration lead.
