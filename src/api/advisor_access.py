"""Same-origin Advisor access and bounded admission for one API worker."""

import asyncio
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hmac import compare_digest
from ipaddress import ip_address
import logging
import os
from pathlib import Path
import re
from secrets import token_hex
from threading import BoundedSemaphore, Lock
from time import monotonic
from urllib.parse import urlsplit

from fastapi import HTTPException, Request, Response
from dotenv import load_dotenv
from pydantic import ValidationError

from src.openai_provider import (
    CallLedger,
    configured_request_deadline,
    current_cost_budget,
    run_with_request_deadline,
)

_COOKIE = "rg_advisor_session"
_SESSION_ID = re.compile(r"[0-9a-f]{32}")
_SUBJECT = re.compile(r"[A-Za-z0-9_.:@-]{1,128}")
_workers = ThreadPoolExecutor(max_workers=2, thread_name_prefix="advisor")
_slots = BoundedSemaphore(2)
_rate_lock = Lock()
_window = 60
_per_actor_limit = 6
_window_started = monotonic()
_total = 0
_per_actor: dict[str, int] = defaultdict(int)
_logger = logging.getLogger(__name__)
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def _loopback(host: str | None) -> bool:
    try:
        return ip_address(host or "").is_loopback
    except ValueError:
        return False


def access(request: Request, response: Response | None = None) -> tuple[str, str | None]:
    """Read operator configuration and identify the caller without logging credentials."""
    mode = os.getenv("RG_ADVISOR_MESSAGING", "disabled")
    if mode not in {"local", "proxy"}:
        return "disabled", None
    origin = os.getenv("RG_ADVISOR_ORIGIN", "")
    try:
        parsed = urlsplit(origin)
        parsed.port
    except ValueError:
        return "missing_configuration", None
    if not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        return "missing_configuration", None
    if mode == "local" and (parsed.scheme != "http" or not _loopback(parsed.hostname)):
        return "missing_configuration", None
    if mode == "proxy" and parsed.scheme != "https":
        return "missing_configuration", None
    if request.headers.get("sec-fetch-site") == "cross-site" or (
        request.method == "POST" and request.headers.get("origin") != origin
    ):
        return "access_required", None
    if mode == "proxy":
        secret = os.getenv("RG_ADVISOR_PROXY_SECRET", "")
        if len(secret) < 32 or not secret.isascii():
            return "missing_configuration", None
        token = request.headers.get("x-rg-proxy-secret", "")
        subject = request.headers.get("x-rg-advisor-subject", "")
        if not token.isascii() or not compare_digest(token, secret) or not _SUBJECT.fullmatch(subject):
            return "access_required", None
        return "available", "proxy:" + subject
    if not request.client or not _loopback(request.client.host) or request.headers.get("host") != parsed.netloc:
        return "access_required", None
    session = request.cookies.get(_COOKIE, "")
    if not _SESSION_ID.fullmatch(session):
        if response is None:
            return "access_required", None
        session = token_hex(16)
        response.set_cookie(_COOKIE, session, httponly=True, samesite="strict", path="/api/v1/advisor", max_age=1800)
    return "available", "local:" + session


def require_access(request: Request) -> str:
    state, actor = access(request)
    if actor is None:
        raise HTTPException(403 if state == "access_required" else 503, "Advisor messaging is unavailable.")
    return actor


async def read_json(request: Request, schema):
    if request.headers.get("content-type", "").partition(";")[0].strip().lower() != "application/json":
        raise HTTPException(415, "Use application/json.")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 16384:
            raise HTTPException(413, "Advisor request is too large.")
        body.extend(chunk)
    try:
        return schema.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "Invalid Advisor request.") from None


async def run_message(actor: str, work, *, admit=None):
    """Bound complete upstream work even after an HTTP timeout or disconnect."""
    global _total, _window_started
    deadline = configured_request_deadline()
    ledger = CallLedger()
    cost_budget = current_cost_budget()
    rate_actor = "local" if actor.startswith("local:") else actor
    with _rate_lock:
        now = monotonic()
        if now - _window_started >= _window:
            _per_actor.clear()
            _total = 0
            _window_started = now
        if _total >= 30 or _per_actor.get(rate_actor, 0) >= _per_actor_limit or not _slots.acquire(blocking=False):
            raise HTTPException(429, "The advisor is busy. Try again shortly.", headers={"Retry-After": "60"})
        _per_actor[rate_actor] += 1
        _total += 1
    try:
        if admit is not None:
            work = admit()
        future = _workers.submit(run_with_request_deadline, work, deadline, ledger, cost_budget)
    except Exception:
        _slots.release()
        raise
    def record_completion(_future):
        _slots.release()
        if not ledger.calls:
            return
        latency = ledger.latency_summary()
        _logger.info(
            "advisor_openai_usage model=%s calls=%d retries=%d input_tokens=%d "
            "output_tokens=%d cached_input_tokens=%d estimated_cost_usd=%.8f "
            "latency_samples=%d latency_p50=%.3f latency_p95=%.3f latency_max=%.3f",
            ledger.model,
            ledger.calls,
            ledger.retries,
            ledger.input_tokens,
            ledger.output_tokens,
            ledger.cached_input_tokens,
            ledger.estimated_cost_usd,
            latency["sample_size"],
            latency["p50_seconds"],
            latency["p95_seconds"],
            latency["max_seconds"],
        )

    future.add_done_callback(record_completion)
    pending = asyncio.wrap_future(future)
    # Consume eventual exceptions if the browser has already stopped waiting.
    pending.add_done_callback(lambda result: None if result.cancelled() else result.exception())
    try:
        return await asyncio.wait_for(asyncio.shield(pending), timeout=deadline.remaining())
    except TimeoutError:
        raise HTTPException(504, "The advisor timed out.") from None
