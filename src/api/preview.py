"""One managed service for an authenticated university preview."""

import json
import math
import os
from pathlib import Path
import re
from secrets import compare_digest
from threading import Lock
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request
from fastapi.security import HTTPBasic
from starlette.responses import PlainTextResponse
from starlette.exceptions import HTTPException as StaticHTTPException
from starlette.staticfiles import StaticFiles

from src.openai_provider import CostBudget, cost_budget_scope


class FileCostBudget(CostBudget):
    """Keep reservations across restarts; an interrupted call keeps its full cost."""

    def __init__(self, path: Path, limit: float):
        if not math.isfinite(limit) or limit <= 0:
            raise ValueError('Preview spending limit must be positive and finite.')
        super().__init__(limit_usd=limit)
        self.path = path
        self.guard = Lock()
        if path.exists():
            record = json.loads(path.read_text(encoding='utf-8'))
            values = [record['spent_usd'], record['reserved_usd']]
            if any(not isinstance(v, (float, int)) or not math.isfinite(v) or v < 0 for v in values):
                raise ValueError('Invalid preview spending ledger.')
            self.spent_usd = sum(values)
        self._save()

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix('.tmp')
        with temporary.open('w', encoding='utf-8') as stream:
            json.dump({'spent_usd': self.spent_usd, 'reserved_usd': self.reserved_usd}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(self.path)

    def reserve(self, max_input_tokens, max_output_tokens):
        with self.guard:
            reservation = super().reserve(max_input_tokens, max_output_tokens)
            self._save()
            return reservation

    def settle(self, reservation, usage):
        with self.guard:
            super().settle(reservation, usage)
            self._save()


class Frontend(StaticFiles):
    async def get_response(self, path, scope):
        normalized = path.replace('\\', '/').lstrip('/')
        try:
            return await super().get_response(path, scope)
        except StaticHTTPException as error:
            if error.status_code != 404 or normalized.startswith(('api/', 'assets/')) or '.' in normalized:
                raise
            return await super().get_response('index.html', scope)


def create_app():
    """Fail closed until preview credentials, HTTPS origin and volume are configured."""
    os.environ['LANGSMITH_TRACING'] = 'false'
    os.environ['LANGCHAIN_TRACING_V2'] = 'false'
    users = json.loads(os.environ.get('RG_PREVIEW_USERS_JSON', '{}'))
    if not isinstance(users, dict) or not users or any(
        not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', user)
        or not isinstance(password, str) or not password.isascii() or len(password) < 20
        for user, password in users.items()
    ):
        raise ValueError('Configure individual preview users with passwords of at least 20 ASCII characters.')
    origin = urlsplit(os.environ.get('RG_ADVISOR_ORIGIN', ''))
    origin.port
    secret = os.environ.get('RG_ADVISOR_PROXY_SECRET', '')
    if (origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
            or origin.path or origin.query or origin.fragment
            or len(secret) < 32 or not secret.isascii()
            or os.environ.get('RG_ADVISOR_MESSAGING') != 'proxy'):
        raise ValueError('Configure proxy mode, the exact HTTPS origin and a separate proxy secret.')
    ledger_path = Path(os.environ['RG_PREVIEW_LEDGER'])
    if not ledger_path.is_absolute():
        raise ValueError('Preview ledger must use an absolute path on persistent storage.')
    budget = FileCostBudget(ledger_path, float(os.environ.get('RG_PREVIEW_BUDGET_USD', '1')))
    from src.api.app import app as api
    from src.knowledge.rg08_api import INDEX_SHA256, matches_runtime_artifacts
    if not matches_runtime_artifacts(os.environ['RG08_INDEX'], INDEX_SHA256):
        raise ValueError('The approved Knowledge index and selector are required.')
    static = Path(os.environ.get('RG_FRONTEND_DIST', 'frontend/dist')).resolve()
    if not (static / 'index.html').is_file():
        raise ValueError('Build the frontend before starting the preview.')
    app = FastAPI(
        routes=[route for route in api.routes if route.path.startswith('/api/')],
        docs_url=None, redoc_url=None, openapi_url=None, lifespan=api.router.lifespan_context,
    )
    credentials = HTTPBasic(auto_error=False)

    @app.middleware('http')
    async def protect(request: Request, call_next):
        if request.url.path == '/api/v1/health' and request.method == 'GET':
            return await call_next(request)
        if request.headers.get('host') != origin.netloc:
            return PlainTextResponse('Invalid preview host.', status_code=400)
        try:
            supplied = await credentials(request)
        except HTTPException:
            supplied = None
        valid = supplied and supplied.username in users and compare_digest(
            supplied.password.encode(), users[supplied.username].encode()
        )
        if not valid:
            return PlainTextResponse('Preview authentication required.', status_code=401,
                                     headers={'WWW-Authenticate': 'Basic realm="RegisterGuard preview"'})
        # Identity comes only from authenticated server configuration.
        excluded = {b'authorization', b'x-rg-advisor-subject', b'x-rg-proxy-secret'}
        request.scope['headers'] = [(k, v) for k, v in request.scope['headers'] if k not in excluded] + [
            (b'x-rg-advisor-subject', supplied.username.encode()),
            (b'x-rg-proxy-secret', secret.encode()),
        ]
        with cost_budget_scope(budget):
            response = await call_next(request)
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    app.mount('/', Frontend(directory=static, html=True))
    return app
