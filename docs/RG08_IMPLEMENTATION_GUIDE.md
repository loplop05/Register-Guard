# RG-08 — Implementation and local operation

Internal single-course pilot. Start with [HANDOFF.md](HANDOFF.md) for the Agent contract. Run from repository root in the existing venv. Dependency policy requires Ammar coordination.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-rg08.txt
python -m pytest -q
```

Core dependency: PyMuPDF. Optional sentence-transformers for dense/hybrid experiments; optional local Ollama qwen3:4b for diagnostic generation. Neither is required for BM25 evidence-only use. Do not enable generation for students.

## Audit and local index
```powershell
$backup = "..\RG08_Backups"
New-Item -ItemType Directory -Force $backup | Out-Null
python -m src.knowledge.rg08_cli audit --out "$backup/rg08_final_fresh_audit.json" --manifest "$backup/rg08_final_fresh_manifest.csv" --discrepancies "$backup/rg08_final_fresh_discrepancies.csv"
python -m src.knowledge.rg08_pilot_approval verify
```

Pilot verify/build requires Khaled branch; do not bypass. Use `build` only for authorized missing/stale pilot index, not automatic approval. Trusted index outside repository at `../RG08_Backups/rg08_pilot_0114150_index.json`. Abdullah coordinates permitted provisioning with Khaled/Ammar; no index committed. See handoff for Python call and response statuses.

## Modules
- `rg08_audit.py`: metadata/source admission checks and reports.
- `rg08_corpus.py`: structured metadata or adapted PDF extraction, section chunks and lineage.
- `rg08_retriever.py`: BM25, optional dense/hybrid (verified relevance gate required).
- `rg08_service.py`: read-only stable Python entry point; no Core execution, no eligibility decisions.
- `rg08_models.py`: result structures; `rg08_cli.py`: audit/build/ask/evaluate.
- `rg08_pilot_approval.py`: restricted local pilot gate and verification.
- V10–V16 and other diagnostics: experimental, retained for reproducibility; not Agent entry points.

## Regression and release
Run `python -m pytest -q`, `python -m compileall -q src tests`, `git diff --check` and staged diff checks after final docs. Record actual outputs; historical 345/345 is not a post-merge result. Review generated artifacts, source permissions, and dependency/contracts with Ammar. No Core/Agent changes from this patch. See limitations before any student-facing activation.
