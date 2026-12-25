"""Preview access boundaries and restart-safe cost reservations; no provider calls."""

import json

from fastapi.testclient import TestClient
import pytest

from src.api.preview import FileCostBudget, create_app
from src.openai_provider import CostBudgetExceeded


@pytest.fixture
def preview(monkeypatch, tmp_path):
    from src.knowledge import rg08_api
    monkeypatch.setattr(rg08_api, 'matches_runtime_artifacts', lambda *args: True)
    static = tmp_path / 'dist'
    static.mkdir()
    (static / 'index.html').write_text('<html>RegisterGuard</html>')
    for name, value in {
        'RG_PREVIEW_USERS_JSON': json.dumps({'alice': 'a' * 24, 'bob': 'b' * 24}),
        'RG_ADVISOR_MESSAGING': 'proxy',
        'RG_ADVISOR_ORIGIN': 'https://preview.test',
        'RG_ADVISOR_PROXY_SECRET': 's' * 40,
        'RG_PREVIEW_LEDGER': str(tmp_path / 'cost.json'),
        'RG_PREVIEW_BUDGET_USD': '0.05',
        'RG_FRONTEND_DIST': str(static),
        'RG08_INDEX': str(tmp_path / 'synthetic-index.json'),
        'LANGSMITH_TRACING': 'false', 'LANGCHAIN_TRACING_V2': 'false',
    }.items():
        monkeypatch.setenv(name, value)
    with TestClient(create_app(), base_url='https://preview.test') as client:
        yield client


def test_preview_requires_auth_and_keeps_api_404s(preview):
    assert preview.get('/api/v1/health').status_code == 200
    assert preview.get('/workspace/tree').status_code == 401
    assert preview.get('/api/v1/catalog', headers={
        'X-RG-Advisor-Subject': 'alice', 'X-RG-Proxy-Secret': 's' * 40,
    }).status_code == 401
    assert preview.get('/workspace/tree', auth=('alice', 'a' * 24)).status_code == 200
    assert preview.get('/api/v1/catalog', auth=('alice', 'a' * 24)).status_code == 200
    assert preview.get('/api/unknown', auth=('alice', 'a' * 24)).status_code == 404
    assert preview.get('/assets/missing.js', auth=('alice', 'a' * 24)).status_code == 404
    assert preview.get('/', auth=('alice', 'wrong')).status_code == 401


def test_preview_preserves_origin_and_host_validation(preview):
    response = preview.post('/api/v1/advisor/reset', auth=('alice', 'a' * 24),
                            headers={'Origin': 'https://attacker.test'}, json={})
    assert response.status_code == 403
    assert preview.get('/', auth=('alice', 'a' * 24), headers={'Host': 'attacker.test'}).status_code == 400
    assert preview.get('/', auth=('alice', 'a' * 24)).headers['cache-control'] == 'no-store'


def test_supplied_identity_headers_cannot_impersonate_another_user(preview, monkeypatch):
    from src.api import advisor_access
    seen = []
    original = advisor_access.access
    def observe(*args, **kwargs):
        result = original(*args, **kwargs)
        seen.append(result)
        return result
    monkeypatch.setattr(advisor_access, 'access', observe)
    response = preview.get('/api/v1/advisor/readiness', auth=('alice', 'a' * 24),
                           headers={'X-RG-Advisor-Subject': 'bob', 'X-RG-Proxy-Secret': 'forged'})
    assert response.status_code == 200
    assert seen == [('available', 'proxy:alice')]


def test_restart_keeps_unsettled_reservation(tmp_path):
    path = tmp_path / 'ledger.json'
    first = FileCostBudget(path, 1)
    reservation = first.reserve(4096, 64)
    restarted = FileCostBudget(path, reservation.amount_usd * 1.5)
    with pytest.raises(CostBudgetExceeded):
        restarted.reserve(4096, 64)
    assert restarted.spent_usd == reservation.amount_usd


def test_corrupt_ledger_and_invalid_limit_fail_closed(tmp_path):
    path = tmp_path / 'ledger.json'
    path.write_text('{invalid')
    with pytest.raises(ValueError):
        FileCostBudget(path, 1)
    for limit in (float('inf'), float('nan'), -1):
        with pytest.raises(ValueError):
            FileCostBudget(tmp_path / 'other.json', limit)
