"""Shared, bounded OpenAI Responses API access for AM-81."""

from __future__ import annotations

import asyncio
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from enum import StrEnum
import hashlib
import json
import os
from statistics import median
from threading import Lock
from time import monotonic, sleep
from typing import Any, Awaitable, Callable, Mapping, TypeVar

from langchain_openai import ChatOpenAI
from src.advisor_stream import check_cancelled
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
)

MODEL = "gpt-6-luna"
MAX_REQUEST_SECONDS = 30.0
MAX_APP_RETRIES = 1
ADVISOR_MAX_OUTPUT_TOKENS = 1200
KNOWLEDGE_MAX_OUTPUT_TOKENS = 512
MAX_RESERVED_INPUT_TOKENS = 96_000
INPUT_ENVELOPE_RESERVE_TOKENS = 2_048

# Standard short-context rates as of 2026-12-19, USD per million tokens.
INPUT_USD_PER_MILLION = 0.10
CACHED_INPUT_USD_PER_MILLION = 0.01
CACHE_WRITE_USD_PER_MILLION = 0.125
OUTPUT_USD_PER_MILLION = 0.50

T = TypeVar("T")


class Stage(StrEnum):
    ROUTING = "routing"
    CLASSIFICATION = "classification"
    EXTRACTION = "extraction"
    EVIDENCE_SELECTION = "evidence_selection"
    KNOWLEDGE_GENERATION = "knowledge_generation"
    OVERVIEW_RECOVERY = "overview_recovery"
    ANSWER_DRAFTING = "answer_drafting"


REASONING_BY_STAGE: Mapping[Stage, str] = {
    Stage.ROUTING: "none",
    Stage.CLASSIFICATION: "none",
    Stage.EXTRACTION: "none",
    Stage.EVIDENCE_SELECTION: "none",
    Stage.KNOWLEDGE_GENERATION: "none",
    Stage.OVERVIEW_RECOVERY: "none",
    Stage.ANSWER_DRAFTING: "medium",
}


class ProviderConfigError(ValueError):
    """The backend provider configuration is invalid."""


class MissingCredentialsError(RuntimeError):
    """The OpenAI credential is not configured."""


class RequestDeadlineExceeded(TimeoutError):
    """The complete Advisor request used its time allowance."""


class CostBudgetExceeded(RuntimeError):
    """A request would exceed the configured evaluation cost budget."""


class ErrorCategory(StrEnum):
    MISSING_CREDENTIALS = "missing_credentials"
    CONFIGURATION = "configuration"
    TIMEOUT = "timeout"
    CONNECTION = "connection"
    UPSTREAM = "upstream"
    RATE_LIMITED = "rate_limited"
    AUTHENTICATION = "authentication"
    PERMISSION = "permission"
    INVALID_REQUEST = "invalid_request"
    USAGE_UNAVAILABLE = "usage_unavailable"
    PROVIDER = "provider"
    INTERNAL = "internal"


class ProviderCallError(RuntimeError):
    """A normalized provider error with no request or credential content."""

    def __init__(self, category: ErrorCategory):
        self.category = category
        super().__init__(f"OpenAI request failed ({category.value}).")


@dataclass(frozen=True, slots=True)
class ProviderSettings:
    api_key: str = field(repr=False)
    model: str = MODEL
    deadline_seconds: float = MAX_REQUEST_SECONDS
    advisor_max_input_tokens: int = 16_000
    knowledge_max_input_tokens: int = MAX_RESERVED_INPUT_TOKENS
    advisor_max_output_tokens: int = ADVISOR_MAX_OUTPUT_TOKENS
    knowledge_max_output_tokens: int = KNOWLEDGE_MAX_OUTPUT_TOKENS

    @classmethod
    def from_environment(
        cls, environ: Mapping[str, str] | None = None
    ) -> "ProviderSettings":
        values = os.environ if environ is None else environ
        model = values.get("OPENAI_MODEL", MODEL).strip()
        if model != MODEL:
            raise ProviderConfigError("OPENAI_MODEL must be gpt-6-luna.")

        deadline = _positive_float(
            values.get("OPENAI_REQUEST_DEADLINE_SECONDS", "30"),
            "OPENAI_REQUEST_DEADLINE_SECONDS",
        )
        if deadline > MAX_REQUEST_SECONDS:
            raise ProviderConfigError("Request deadline cannot exceed 30 seconds.")

        advisor_limit = _bounded_int(
            values.get("OPENAI_ADVISOR_MAX_OUTPUT_TOKENS", "1200"),
            "OPENAI_ADVISOR_MAX_OUTPUT_TOKENS",
            ADVISOR_MAX_OUTPUT_TOKENS,
        )
        knowledge_limit = _bounded_int(
            values.get("OPENAI_KNOWLEDGE_MAX_OUTPUT_TOKENS", "512"),
            "OPENAI_KNOWLEDGE_MAX_OUTPUT_TOKENS",
            KNOWLEDGE_MAX_OUTPUT_TOKENS,
        )
        advisor_input_limit = _bounded_int(
            values.get("OPENAI_ADVISOR_MAX_INPUT_TOKENS", "16000"),
            "OPENAI_ADVISOR_MAX_INPUT_TOKENS",
            MAX_RESERVED_INPUT_TOKENS,
        )
        knowledge_input_limit = _bounded_int(
            values.get("OPENAI_KNOWLEDGE_MAX_INPUT_TOKENS", str(MAX_RESERVED_INPUT_TOKENS)),
            "OPENAI_KNOWLEDGE_MAX_INPUT_TOKENS",
            MAX_RESERVED_INPUT_TOKENS,
        )
        return cls(
            api_key=values.get("OPENAI_API_KEY", "").strip(),
            model=model,
            deadline_seconds=deadline,
            advisor_max_input_tokens=advisor_input_limit,
            knowledge_max_input_tokens=knowledge_input_limit,
            advisor_max_output_tokens=advisor_limit,
            knowledge_max_output_tokens=knowledge_limit,
        )


def _positive_float(value: str, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ProviderConfigError(f"{name} must be a positive number.") from None
    if result <= 0:
        raise ProviderConfigError(f"{name} must be a positive number.")
    return result


def _bounded_int(value: str, name: str, maximum: int) -> int:
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise ProviderConfigError(f"{name} must be an integer.") from None
    if not 1 <= result <= maximum:
        raise ProviderConfigError(f"{name} must be between 1 and {maximum}.")
    return result


@dataclass(frozen=True, slots=True)
class RequestDeadline:
    expires_at: float

    @classmethod
    def start(
        cls,
        seconds: float = MAX_REQUEST_SECONDS,
        *,
        clock: Callable[[], float] = monotonic,
    ) -> "RequestDeadline":
        if seconds <= 0 or seconds > MAX_REQUEST_SECONDS:
            raise ProviderConfigError("Request deadline must be between 0 and 30 seconds.")
        return cls(expires_at=clock() + seconds)

    def remaining(self, *, clock: Callable[[], float] = monotonic) -> float:
        remaining = self.expires_at - clock()
        if remaining <= 0:
            raise RequestDeadlineExceeded("The Advisor request deadline expired.")
        return min(remaining, MAX_REQUEST_SECONDS)


_ACTIVE_DEADLINE: ContextVar[RequestDeadline | None] = ContextVar(
    "registerguard_openai_deadline", default=None
)
_ACTIVE_LEDGER: ContextVar[Any | None] = ContextVar("registerguard_openai_ledger", default=None)
_ACTIVE_STAGE: ContextVar[Stage | None] = ContextVar("registerguard_openai_stage", default=None)
_ACTIVE_COST_BUDGET: ContextVar[Any | None] = ContextVar(
    "registerguard_openai_cost_budget", default=None
)


@contextmanager
def request_deadline_scope(deadline: RequestDeadline):
    token = _ACTIVE_DEADLINE.set(deadline)
    try:
        yield deadline
    finally:
        _ACTIVE_DEADLINE.reset(token)


def current_request_deadline() -> RequestDeadline:
    return _ACTIVE_DEADLINE.get() or RequestDeadline.start()


def current_call_ledger() -> "CallLedger | None":
    return _ACTIVE_LEDGER.get()


def current_cost_budget() -> "CostBudget | None":
    return _ACTIVE_COST_BUDGET.get()


@contextmanager
def cost_budget_scope(budget: "CostBudget"):
    """Share one conservative spend cap across every nested model call."""
    token = _ACTIVE_COST_BUDGET.set(budget)
    try:
        yield budget
    finally:
        _ACTIVE_COST_BUDGET.reset(token)


def current_reasoning_stage() -> Stage:
    return _ACTIVE_STAGE.get() or Stage.ROUTING


def run_with_request_deadline(
    work: Callable[[], T],
    deadline: RequestDeadline,
    ledger: "CallLedger | None" = None,
    cost_budget: "CostBudget | None" = None,
) -> T:
    """Run synchronous request work with one shared deadline in its context."""
    deadline_token = _ACTIVE_DEADLINE.set(deadline)
    ledger_token = _ACTIVE_LEDGER.set(ledger)
    budget_token = _ACTIVE_COST_BUDGET.set(cost_budget)
    try:
        return work()
    finally:
        _ACTIVE_COST_BUDGET.reset(budget_token)
        _ACTIVE_LEDGER.reset(ledger_token)
        _ACTIVE_DEADLINE.reset(deadline_token)


@contextmanager
def reasoning_stage_scope(stage: Stage):
    token = _ACTIVE_STAGE.set(stage)
    try:
        yield stage
    finally:
        _ACTIVE_STAGE.reset(token)


def build_luna_chat_model(
    stage: Stage,
    *,
    deadline: RequestDeadline,
    environ: Mapping[str, str] | None = None,
) -> ChatOpenAI:
    """Create the shared LangChain bridge using Responses API settings."""
    settings = ProviderSettings.from_environment(environ)
    if not settings.api_key:
        raise MissingCredentialsError("OPENAI_API_KEY is not configured.")
    if not isinstance(stage, Stage):
        raise ProviderConfigError("Use a supported OpenAI reasoning stage.")
    output_limit = _stage_output_limit(stage, settings)
    return ChatOpenAI(
        model=MODEL,
        api_key=settings.api_key,
        use_responses_api=True,
        store=False,
        reasoning_effort=REASONING_BY_STAGE[stage],
        max_completion_tokens=output_limit,
        max_retries=0,
        timeout=min(settings.deadline_seconds, deadline.remaining()),
    )


def with_luna_structured_output(
    model: Any,
    schema: Any,
    *,
    include_raw: bool = True,
) -> Any:
    """Use Responses function calling for schema-validated model output.

    Some Agent schemas contain dynamic-key maps. Responses JSON Schema mode
    rejects those schemas, while function calling supports the existing
    post-call Pydantic validation and safely falls back when strict mode cannot
    represent the full schema.
    """

    return model.with_structured_output(
        schema,
        method="function_calling",
        include_raw=include_raw,
    )


def provider_readiness_fields(
    environ: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Report configuration only; never make a live availability request."""
    values = os.environ if environ is None else environ
    model = values.get("OPENAI_MODEL", MODEL).strip() or MODEL
    try:
        settings = ProviderSettings.from_environment(values)
    except ProviderConfigError:
        status = "invalid_configuration"
    else:
        status = "configured" if settings.api_key else "missing_credentials"
    return {
        "llm_provider": "openai",
        "llm_status": status,
        "llm_model": model,
    }


def configured_request_deadline() -> RequestDeadline:
    """Use the configured deadline, with a safe 30-second limit on bad config."""
    try:
        seconds = ProviderSettings.from_environment().deadline_seconds
    except ProviderConfigError:
        seconds = MAX_REQUEST_SECONDS
    return RequestDeadline.start(seconds)


def normalize_provider_error(error: BaseException) -> ErrorCategory:
    if isinstance(error, ProviderCallError):
        return error.category
    if isinstance(error, MissingCredentialsError):
        return ErrorCategory.MISSING_CREDENTIALS
    if isinstance(error, ProviderConfigError):
        return ErrorCategory.CONFIGURATION
    if isinstance(error, (TimeoutError, APITimeoutError)):
        return ErrorCategory.TIMEOUT
    if isinstance(error, (ConnectionError, APIConnectionError)):
        return ErrorCategory.CONNECTION
    if isinstance(error, AuthenticationError):
        return ErrorCategory.AUTHENTICATION
    if isinstance(error, PermissionDeniedError):
        return ErrorCategory.PERMISSION
    if isinstance(error, RateLimitError):
        return ErrorCategory.RATE_LIMITED

    status = getattr(error, "status_code", None)
    if status == 401:
        return ErrorCategory.AUTHENTICATION
    if status == 403:
        return ErrorCategory.PERMISSION
    if status == 429:
        return ErrorCategory.RATE_LIMITED
    if status in (400, 404, 422):
        return ErrorCategory.INVALID_REQUEST
    if status in (408, 409) or (isinstance(status, int) and status >= 500):
        return ErrorCategory.UPSTREAM
    if status is not None:
        return ErrorCategory.PROVIDER
    return ErrorCategory.INTERNAL


@dataclass(frozen=True, slots=True)
class TokenUsage:
    input_tokens: int
    output_tokens: int
    cached_input_tokens: int = 0

    @property
    def cost_usd(self) -> float:
        cached = min(self.input_tokens, max(0, self.cached_input_tokens))
        uncached = max(0, self.input_tokens - cached)
        return (
            uncached * INPUT_USD_PER_MILLION
            + cached * CACHED_INPUT_USD_PER_MILLION
            + max(0, self.output_tokens) * OUTPUT_USD_PER_MILLION
        ) / 1_000_000

    @property
    def conservative_cost_usd(self) -> float:
        """Use the cache-write rate so budget settlement cannot undercount input."""
        return (
            max(0, self.input_tokens) * CACHE_WRITE_USD_PER_MILLION
            + max(0, self.output_tokens) * OUTPUT_USD_PER_MILLION
        ) / 1_000_000

    @classmethod
    def from_response(cls, response: Any) -> "TokenUsage | None":
        raw_response = _read_value(response, "raw", None)
        if raw_response is not None:
            response = raw_response
        usage = _read_value(response, "usage_metadata")
        if not usage:
            usage = _read_value(_read_value(response, "response_metadata", {}), "token_usage")
        if not usage:
            return None

        input_tokens = _read_value(usage, "input_tokens", None)
        output_tokens = _read_value(usage, "output_tokens", None)
        if input_tokens is None:
            input_tokens = _read_value(usage, "prompt_tokens", None)
        if output_tokens is None:
            output_tokens = _read_value(usage, "completion_tokens", None)
        if not isinstance(input_tokens, int) or not isinstance(output_tokens, int):
            return None
        details = _read_value(usage, "input_token_details", {})
        cached = _read_value(details, "cached_tokens", None)
        if cached is None:
            details = _read_value(usage, "prompt_tokens_details", {})
            cached = _read_value(details, "cached_tokens", 0)
        return cls(
            input_tokens=max(0, input_tokens),
            output_tokens=max(0, output_tokens),
            cached_input_tokens=max(0, int(cached or 0)),
        )


@dataclass(frozen=True, slots=True)
class ModelCallRecord:
    stage: str
    prompt_sha256: str
    attempt: int
    latency_seconds: float
    input_tokens: int | None
    output_tokens: int | None
    cached_input_tokens: int | None
    cost_usd: float
    budget_cost_usd: float
    error_category: str | None


def _read_value(value: Any, name: str, default: Any = None) -> Any:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _request_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Mapping):
        return {str(key): _request_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_request_value(item) for item in value]
    if hasattr(value, "content"):
        return {
            "type": type(value).__name__,
            "content": _request_value(value.content),
        }
    return str(value)


def _request_fingerprint_and_bound(request_context: Any) -> tuple[str, int]:
    if request_context is None:
        raise ProviderConfigError("A bounded request context is required.")
    serialized = json.dumps(
        _request_value(request_context),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    fingerprint = hashlib.sha256(serialized).hexdigest()
    # UTF-8 byte count upper-bounds token count. Reserve extra space for the
    # Responses envelope, role markers, and the small tool schemas used here.
    return fingerprint, len(serialized) + INPUT_ENVELOPE_RESERVE_TOKENS


def parsed_output(response: Any) -> Any:
    """Unwrap LangChain's include_raw structured output without hiding parse errors."""
    if not isinstance(response, Mapping) or "raw" not in response or "parsed" not in response:
        return response
    if response.get("parsing_error") is not None or response.get("parsed") is None:
        raise ProviderCallError(ErrorCategory.PROVIDER) from None
    return response["parsed"]


def generate_structured_json(
    prompt: str,
    schema: Mapping[str, Any],
    *,
    stage: Stage,
    deadline: RequestDeadline | None = None,
    max_input_tokens: int | None = None,
    max_output_tokens: int | None = None,
    max_retries: int = MAX_APP_RETRIES,
    environ: Mapping[str, str] | None = None,
) -> str:
    """Call Luna once for a strict JSON result and return only the parsed object."""
    active_deadline = deadline or current_request_deadline()
    model_schema = dict(schema)
    model_schema.setdefault(
        "title", "RegisterGuard" + "".join(part.title() for part in stage.value.split("_"))
    )

    def request(_timeout: float) -> Any:
        model = build_luna_chat_model(
            stage, deadline=active_deadline, environ=environ
        )
        structured = with_luna_structured_output(model, model_schema)
        return structured.invoke(prompt)

    response = invoke_with_retry(
        request,
        deadline=active_deadline,
        stage=stage,
        max_input_tokens=max_input_tokens,
        max_output_tokens=max_output_tokens,
        max_retries=max_retries,
        request_context={"prompt": prompt, "schema": model_schema},
    )
    value = parsed_output(response)
    if not isinstance(value, dict):
        raise ProviderCallError(ErrorCategory.PROVIDER) from None
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _stage_output_limit(stage: Stage, settings: ProviderSettings | None = None) -> int:
    if stage is Stage.ANSWER_DRAFTING:
        return (settings or ProviderSettings(api_key="")).advisor_max_output_tokens
    return (settings or ProviderSettings(api_key="")).knowledge_max_output_tokens


def _stage_input_limit(stage: Stage, settings: ProviderSettings | None = None) -> int:
    configured = settings or ProviderSettings(api_key="")
    if stage in {
        Stage.KNOWLEDGE_GENERATION,
        Stage.OVERVIEW_RECOVERY,
        Stage.EVIDENCE_SELECTION,
    }:
        return configured.knowledge_max_input_tokens
    return configured.advisor_max_input_tokens


@dataclass(slots=True)
class CallLedger:
    model: str = MODEL
    calls: int = 0
    retries: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0
    estimated_cost_usd: float = 0.0
    latencies_seconds: list[float] = field(default_factory=list)
    error_categories: list[str] = field(default_factory=list)
    prompt_hashes: list[str] = field(default_factory=list)
    stages: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    call_records: list[ModelCallRecord] = field(default_factory=list)

    def record(
        self,
        elapsed_seconds: float,
        *,
        usage: TokenUsage | None,
        attempt: int,
        stage: Stage,
        prompt_hash: str,
        error: ErrorCategory | None = None,
        reserved_cost_usd: float = 0.0,
    ) -> None:
        elapsed = max(0.0, elapsed_seconds)
        self.calls += 1
        self.retries += int(attempt > 0)
        self.latencies_seconds.append(elapsed)
        self.prompt_hashes.append(prompt_hash)
        self.stages.append(stage.value)
        self.call_records.append(ModelCallRecord(
            stage=stage.value,
            prompt_sha256=prompt_hash,
            attempt=attempt + 1,
            latency_seconds=elapsed,
            input_tokens=usage.input_tokens if usage else None,
            output_tokens=usage.output_tokens if usage else None,
            cached_input_tokens=usage.cached_input_tokens if usage else None,
            cost_usd=usage.cost_usd if usage else reserved_cost_usd,
            budget_cost_usd=usage.conservative_cost_usd if usage else reserved_cost_usd,
            error_category=error.value if error else None,
        ))
        if usage is not None:
            self.input_tokens += usage.input_tokens
            self.output_tokens += usage.output_tokens
            self.cached_input_tokens += usage.cached_input_tokens
            self.estimated_cost_usd += usage.cost_usd
        else:
            self.estimated_cost_usd += reserved_cost_usd
        if error is not None:
            self.error_categories.append(error.value)

    def record_evidence_ids(self, identifiers: list[str]) -> None:
        for identifier in identifiers:
            if isinstance(identifier, str) and identifier and identifier not in self.evidence_ids:
                self.evidence_ids.append(identifier)

    def latency_summary(self) -> dict[str, float | int]:
        samples = sorted(self.latencies_seconds)
        if not samples:
            return {"sample_size": 0, "p50_seconds": 0.0, "p95_seconds": 0.0, "max_seconds": 0.0}
        p50 = median(samples)
        p95 = samples[max(0, int(0.95 * len(samples) + 0.999999) - 1)]
        return {
            "sample_size": len(samples),
            "p50_seconds": p50,
            "p95_seconds": p95,
            "max_seconds": samples[-1],
        }


@dataclass(slots=True)
class _Reservation:
    amount_usd: float
    settled: bool = False


@dataclass(slots=True)
class CostBudget:
    """Thread-safe pre-request reservations for a capped synthetic evaluation."""

    limit_usd: float = 5.0
    reserved_usd: float = 0.0
    spent_usd: float = 0.0
    blocked_reservations: int = 0
    _lock: Lock = field(default_factory=Lock, repr=False)

    def reserve(self, max_input_tokens: int, max_output_tokens: int) -> _Reservation:
        if max_input_tokens < 1 or max_input_tokens > MAX_RESERVED_INPUT_TOKENS:
            raise ProviderConfigError(
                f"Input reservation must be between 1 and {MAX_RESERVED_INPUT_TOKENS} tokens."
            )
        if not 1 <= max_output_tokens <= ADVISOR_MAX_OUTPUT_TOKENS:
            raise ProviderConfigError("Output reservation exceeds the configured limit.")
        # Reserve at cache-write input rates so an uncached prompt is never under-reserved.
        amount = (
            max_input_tokens * CACHE_WRITE_USD_PER_MILLION
            + max_output_tokens * OUTPUT_USD_PER_MILLION
        ) / 1_000_000
        with self._lock:
            if self.spent_usd + self.reserved_usd + amount > self.limit_usd:
                self.blocked_reservations += 1
                raise CostBudgetExceeded("The evaluation cost limit would be exceeded.")
            self.reserved_usd += amount
        return _Reservation(amount_usd=amount)

    def settle(self, reservation: _Reservation, usage: TokenUsage | None) -> None:
        with self._lock:
            if reservation.settled:
                raise RuntimeError("Cost reservation was already settled.")
            reservation.settled = True
            self.reserved_usd -= reservation.amount_usd
            self.spent_usd += (
                reservation.amount_usd
                if usage is None
                else usage.conservative_cost_usd
            )


def invoke_with_retry(
    factory: Callable[[float], T],
    *,
    deadline: RequestDeadline,
    stage: Stage,
    ledger: CallLedger | None = None,
    cost_budget: CostBudget | None = None,
    max_input_tokens: int | None = None,
    max_output_tokens: int | None = None,
    max_retries: int = MAX_APP_RETRIES,
    request_context: Any = None,
    clock: Callable[[], float] = monotonic,
    pause: Callable[[float], None] = sleep,
) -> T:
    ledger = ledger if ledger is not None else current_call_ledger()
    if not isinstance(stage, Stage):
        raise ProviderConfigError("Use a supported OpenAI reasoning stage.")
    if not 0 <= max_retries <= MAX_APP_RETRIES:
        raise ProviderConfigError("Application retries must be between 0 and 1.")
    settings = ProviderSettings.from_environment()
    input_limit = _stage_input_limit(stage, settings)
    if max_input_tokens is None:
        max_input_tokens = input_limit
    if not 1 <= max_input_tokens <= min(input_limit, MAX_RESERVED_INPUT_TOKENS):
        raise ProviderConfigError(
            f"Input reservation must be between 1 and {min(input_limit, MAX_RESERVED_INPUT_TOKENS)} tokens."
        )
    prompt_hash, input_upper_bound = _request_fingerprint_and_bound(request_context)
    if input_upper_bound > max_input_tokens:
        raise ProviderConfigError("Request context exceeds its conservative input budget.")
    return _run_sync(
        factory,
        deadline=deadline,
        stage=stage,
        ledger=ledger,
        cost_budget=cost_budget,
        max_input_tokens=max_input_tokens,
        max_output_tokens=max_output_tokens,
        max_retries=max_retries,
        prompt_hash=prompt_hash,
        clock=clock,
        pause=pause,
    )


def _run_sync(
    factory: Callable[[float], T],
    *,
    deadline: RequestDeadline,
    stage: Stage,
    ledger: CallLedger | None,
    cost_budget: CostBudget | None,
    max_input_tokens: int,
    max_output_tokens: int | None,
    max_retries: int,
    prompt_hash: str,
    clock: Callable[[], float],
    pause: Callable[[float], None],
) -> T:
    output_limit = _stage_output_limit(stage) if max_output_tokens is None else max_output_tokens
    if output_limit > _stage_output_limit(stage):
        raise ProviderConfigError("Output reservation exceeds the stage limit.")
    cost_budget = cost_budget if cost_budget is not None else current_cost_budget()
    for attempt in range(max_retries + 1):
        check_cancelled()
        timeout = deadline.remaining(clock=clock)
        reservation = cost_budget.reserve(max_input_tokens, output_limit) if cost_budget else None
        started = clock()
        try:
            with request_deadline_scope(deadline), reasoning_stage_scope(stage):
                response = factory(timeout)
        except Exception as error:
            category = normalize_provider_error(error)
            if reservation is not None:
                cost_budget.settle(reservation, None)
            if ledger is not None:
                ledger.record(
                    clock() - started,
                    usage=None,
                    attempt=attempt,
                    stage=stage,
                    prompt_hash=prompt_hash,
                    error=category,
                    reserved_cost_usd=reservation.amount_usd if reservation else 0.0,
                )
            check_cancelled()
            if category in (ErrorCategory.TIMEOUT, ErrorCategory.CONNECTION, ErrorCategory.UPSTREAM) and attempt < max_retries:
                pause(min(0.2, deadline.remaining(clock=clock) / 10))
                continue
            raise ProviderCallError(category) from None

        usage = TokenUsage.from_response(response)
        if reservation is not None:
            cost_budget.settle(reservation, usage)
        if ledger is not None:
            ledger.record(
                clock() - started,
                usage=usage,
                attempt=attempt,
                stage=stage,
                prompt_hash=prompt_hash,
                error=ErrorCategory.USAGE_UNAVAILABLE if usage is None else None,
                reserved_cost_usd=reservation.amount_usd if reservation else 0.0,
            )
        if usage is None and cost_budget is not None:
            raise ProviderCallError(ErrorCategory.USAGE_UNAVAILABLE) from None
        return response
    raise AssertionError("The bounded retry loop did not return or raise.")


async def ainvoke_with_retry(
    factory: Callable[[float], Awaitable[T]],
    *,
    deadline: RequestDeadline,
    stage: Stage,
    ledger: CallLedger | None = None,
    cost_budget: CostBudget | None = None,
    max_input_tokens: int | None = None,
    max_output_tokens: int | None = None,
    max_retries: int = MAX_APP_RETRIES,
    request_context: Any = None,
    clock: Callable[[], float] = monotonic,
    pause: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> T:
    ledger = ledger if ledger is not None else current_call_ledger()
    if not isinstance(stage, Stage):
        raise ProviderConfigError("Use a supported OpenAI reasoning stage.")
    if not 0 <= max_retries <= MAX_APP_RETRIES:
        raise ProviderConfigError("Application retries must be between 0 and 1.")
    settings = ProviderSettings.from_environment()
    input_limit = _stage_input_limit(stage, settings)
    if max_input_tokens is None:
        max_input_tokens = input_limit
    if not 1 <= max_input_tokens <= min(input_limit, MAX_RESERVED_INPUT_TOKENS):
        raise ProviderConfigError(
            f"Input reservation must be between 1 and {min(input_limit, MAX_RESERVED_INPUT_TOKENS)} tokens."
        )
    prompt_hash, input_upper_bound = _request_fingerprint_and_bound(request_context)
    if input_upper_bound > max_input_tokens:
        raise ProviderConfigError("Request context exceeds its conservative input budget.")
    output_limit = _stage_output_limit(stage) if max_output_tokens is None else max_output_tokens
    if output_limit > _stage_output_limit(stage):
        raise ProviderConfigError("Output reservation exceeds the stage limit.")
    cost_budget = cost_budget if cost_budget is not None else current_cost_budget()
    for attempt in range(max_retries + 1):
        timeout = deadline.remaining(clock=clock)
        reservation = cost_budget.reserve(max_input_tokens, output_limit) if cost_budget else None
        started = clock()
        try:
            with request_deadline_scope(deadline), reasoning_stage_scope(stage):
                response = await factory(timeout)
        except Exception as error:
            category = normalize_provider_error(error)
            if reservation is not None:
                cost_budget.settle(reservation, None)
            if ledger is not None:
                ledger.record(
                    clock() - started,
                    usage=None,
                    attempt=attempt,
                    stage=stage,
                    prompt_hash=prompt_hash,
                    error=category,
                    reserved_cost_usd=reservation.amount_usd if reservation else 0.0,
                )
            if category in (ErrorCategory.TIMEOUT, ErrorCategory.CONNECTION, ErrorCategory.UPSTREAM) and attempt < max_retries:
                await pause(min(0.2, deadline.remaining(clock=clock) / 10))
                continue
            raise ProviderCallError(category) from None

        usage = TokenUsage.from_response(response)
        if reservation is not None:
            cost_budget.settle(reservation, usage)
        if ledger is not None:
            ledger.record(
                clock() - started,
                usage=usage,
                attempt=attempt,
                stage=stage,
                prompt_hash=prompt_hash,
                error=ErrorCategory.USAGE_UNAVAILABLE if usage is None else None,
                reserved_cost_usd=reservation.amount_usd if reservation else 0.0,
            )
        if usage is None and cost_budget is not None:
            raise ProviderCallError(ErrorCategory.USAGE_UNAVAILABLE) from None
        return response
    raise AssertionError("The bounded retry loop did not return or raise.")
