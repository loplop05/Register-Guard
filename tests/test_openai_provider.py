"""Synthetic tests for shared Luna configuration and request controls."""

import asyncio
from types import SimpleNamespace

import pytest

import src.openai_provider as provider


def response(input_tokens=100, output_tokens=50, cached_tokens=0):
    return SimpleNamespace(
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "input_token_details": {"cached_tokens": cached_tokens},
        }
    )


class StatusError(Exception):
    def __init__(self, status_code):
        self.status_code = status_code


def test_settings_reject_alternate_models_and_oversized_deadlines():
    with pytest.raises(provider.ProviderConfigError):
        provider.ProviderSettings.from_environment({"OPENAI_MODEL": "other-model"})
    with pytest.raises(provider.ProviderConfigError):
        provider.ProviderSettings.from_environment({"OPENAI_REQUEST_DEADLINE_SECONDS": "31"})
    with pytest.raises(provider.ProviderConfigError):
        provider.ProviderSettings.from_environment({"OPENAI_ADVISOR_MAX_OUTPUT_TOKENS": "1201"})


def test_settings_hide_credentials_and_readiness_only_reports_configuration():
    settings = provider.ProviderSettings.from_environment({"OPENAI_API_KEY": "sk-synthetic"})

    assert "sk-synthetic" not in repr(settings)
    assert provider.provider_readiness_fields({}) == {
        "llm_provider": "openai",
        "llm_status": "missing_credentials",
        "llm_model": "gpt-6-luna",
    }
    assert provider.provider_readiness_fields({"OPENAI_API_KEY": "sk-synthetic"})["llm_status"] == "configured"


def test_model_factory_uses_responses_api_reasoning_limits_and_no_sdk_retries(monkeypatch):
    captured = {}

    def fake_chat_openai(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(provider, "ChatOpenAI", fake_chat_openai)
    deadline = provider.RequestDeadline.start(10)

    provider.build_luna_chat_model(
        provider.Stage.ROUTING,
        deadline=deadline,
        environ={"OPENAI_API_KEY": "sk-synthetic"},
    )
    assert captured["model"] == "gpt-6-luna"
    assert captured["use_responses_api"] is True
    assert captured["store"] is False
    assert captured["reasoning_effort"] == "none"
    assert captured["max_completion_tokens"] == 512
    assert captured["max_retries"] == 0
    assert captured["timeout"] <= 10
    assert captured["api_key"] == "sk-synthetic"

    provider.build_luna_chat_model(
        provider.Stage.ANSWER_DRAFTING,
        deadline=deadline,
        environ={"OPENAI_API_KEY": "sk-synthetic"},
    )
    assert captured["reasoning_effort"] == "medium"
    assert captured["max_completion_tokens"] == 1200


def test_installed_langchain_bridge_builds_responses_schemas_and_required_tools():
    from src.agent.intake import IntakeBoundaryDecision, IntakeExtraction
    from src.agent.advisor_tools import lookup_course_details_tool
    from src.agent.request_understanding import RequestUnderstanding
    from src.api.advisor_intents import IntentDecision

    model = provider.build_luna_chat_model(
        provider.Stage.CLASSIFICATION,
        deadline=provider.RequestDeadline.start(),
        environ={"OPENAI_API_KEY": "sk-synthetic"},
    )
    structured = [
        provider.with_luna_structured_output(model, schema)
        for schema in (
            IntakeBoundaryDecision,
            IntakeExtraction,
            RequestUnderstanding,
            IntentDecision,
        )
    ]
    routed = model.bind_tools([lookup_course_details_tool], tool_choice="required")

    assert all(item is not None for item in structured)
    assert routed is not None


def test_agent_structured_output_uses_responses_function_calling():
    captured = {}

    class CapturingModel:
        def with_structured_output(self, schema, *, method, include_raw):
            captured.update(schema=schema, method=method, include_raw=include_raw)
            return self

    schema = {"type": "object", "properties": {"status": {"type": "string"}}}
    result = provider.with_luna_structured_output(CapturingModel(), schema)

    assert result is not None
    assert captured == {
        "schema": schema,
        "method": "function_calling",
        "include_raw": True,
    }


def test_knowledge_stages_use_none_and_smaller_output_limit(monkeypatch):
    captured = {}
    monkeypatch.setattr(provider, "ChatOpenAI", lambda **kwargs: captured.update(kwargs) or object())

    for stage in (provider.Stage.KNOWLEDGE_GENERATION, provider.Stage.OVERVIEW_RECOVERY):
        provider.build_luna_chat_model(
            stage,
            deadline=provider.RequestDeadline.start(),
            environ={"OPENAI_API_KEY": "sk-synthetic"},
        )
        assert captured["reasoning_effort"] == "none"
        assert captured["max_completion_tokens"] == 512


def test_structured_generation_uses_strict_schema_and_returns_only_parsed_json(monkeypatch):
    captured = {}
    raw = response(20, 5)

    class StructuredModel:
        def with_structured_output(self, schema, *, method, include_raw):
            captured.update(schema=schema, method=method, include_raw=include_raw)
            return self

        def invoke(self, prompt):
            captured["prompt"] = prompt
            return {"raw": raw, "parsed": {"ids": ["S1"]}, "parsing_error": None}

    monkeypatch.setattr(
        provider,
        "build_luna_chat_model",
        lambda stage, *, deadline, environ=None: captured.update(stage=stage) or StructuredModel(),
    )

    result = provider.generate_structured_json(
        "synthetic prompt",
        {"type": "object", "required": ["ids"]},
        stage=provider.Stage.KNOWLEDGE_GENERATION,
        max_input_tokens=4096,
        max_output_tokens=50,
        max_retries=0,
        environ={"OPENAI_API_KEY": "sk-synthetic"},
    )

    assert result == '{"ids":["S1"]}'
    assert captured["stage"] is provider.Stage.KNOWLEDGE_GENERATION
    assert captured["method"] == "function_calling"
    assert captured["include_raw"] is True
    assert captured["schema"]["title"] == "RegisterGuardKnowledgeGeneration"
    assert captured["prompt"] == "synthetic prompt"


def test_application_retry_count_cannot_exceed_one():
    with pytest.raises(provider.ProviderConfigError):
        provider.invoke_with_retry(
            lambda _timeout: response(),
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.ROUTING,
            max_retries=2,
            request_context="synthetic",
        )


def test_missing_credentials_and_expired_deadline_fail_before_model_creation(monkeypatch):
    monkeypatch.setattr(provider, "ChatOpenAI", lambda **kwargs: pytest.fail("model must not be created"))
    with pytest.raises(provider.MissingCredentialsError):
        provider.build_luna_chat_model(
            provider.Stage.CLASSIFICATION,
            deadline=provider.RequestDeadline.start(),
            environ={},
        )

    now = [10.0]
    deadline = provider.RequestDeadline.start(1.0, clock=lambda: now[0])
    now[0] = 11.0
    with pytest.raises(provider.RequestDeadlineExceeded):
        deadline.remaining(clock=lambda: now[0])


def test_streamed_model_buffers_raw_output_and_closes_on_cancellation():
    from threading import Event
    from langchain_core.messages import AIMessageChunk
    from src.advisor_stream import TurnStream, invoke_tool_model, stream_scope

    events = []
    stop = Event()
    closed = []

    class Model:
        def stream(self, messages):
            try:
                yield AIMessageChunk(content="private draft")
                yield AIMessageChunk(content=" still private")
            finally:
                closed.append(True)

    with stream_scope(TurnStream(lambda *event: events.append(event), stop)):
        result = invoke_tool_model(Model(), [])
    assert result.content == "private draft still private"
    assert events == [("progress", "provider")] and closed == [True]
    with stream_scope(TurnStream(lambda *_: stop.set(), stop)):
        with pytest.raises(InterruptedError):
            invoke_tool_model(Model(), [])
    assert closed == [True, True]


def test_cancelled_stream_settles_reservation_without_retry():
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope

    stop = Event()
    budget = provider.CostBudget(limit_usd=0.01)
    ledger = provider.CallLedger()
    calls = []

    def interrupted(_timeout):
        calls.append(1)
        stop.set()
        raise StatusError(503)

    with stream_scope(TurnStream(lambda *_: None, stop)), pytest.raises(InterruptedError):
        provider.invoke_with_retry(
            interrupted, deadline=provider.RequestDeadline.start(10), stage=provider.Stage.ROUTING,
            request_context={"question": "synthetic"}, cost_budget=budget, ledger=ledger,
        )
    assert calls == [1] and ledger.calls == 1 and ledger.retries == 0
    assert ledger.estimated_cost_usd > 0


def test_retry_is_bounded_and_records_each_call_and_retry():
    calls = []
    ledger = provider.CallLedger()
    budget = provider.CostBudget(limit_usd=0.01)

    def call(timeout):
        calls.append(timeout)
        if len(calls) == 1:
            raise StatusError(503)
        return response()

    result = provider.invoke_with_retry(
        call,
        deadline=provider.RequestDeadline.start(5),
        stage=provider.Stage.KNOWLEDGE_GENERATION,
        ledger=ledger,
        cost_budget=budget,
        max_input_tokens=4096,
        max_output_tokens=50,
        request_context="synthetic",
        pause=lambda _seconds: None,
    )

    assert result.usage_metadata["input_tokens"] == 100
    assert len(calls) == 2
    assert ledger.calls == 2
    assert ledger.retries == 1
    assert ledger.error_categories == ["upstream"]
    assert ledger.prompt_hashes[0] == ledger.prompt_hashes[1]
    assert ledger.stages == ["knowledge_generation", "knowledge_generation"]
    assert ledger.input_tokens == 100
    assert ledger.output_tokens == 50
    assert ledger.call_records[-1].budget_cost_usd > ledger.call_records[-1].cost_usd
    assert budget.reserved_usd == 0
    assert budget.spent_usd > 0


@pytest.mark.parametrize("status", [400, 401, 403, 404, 422, 429])
def test_nontransient_provider_failures_do_not_retry(status):
    calls = []

    def call(_timeout):
        calls.append(1)
        raise StatusError(status)

    with pytest.raises(provider.ProviderCallError):
        provider.invoke_with_retry(
            call,
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.ROUTING,
            pause=lambda _seconds: None,
            request_context="synthetic",
        )
    assert len(calls) == 1


def test_budget_reserves_before_a_call_and_stops_before_the_limit():
    budget = provider.CostBudget(limit_usd=0.0001)
    called = False

    def call(_timeout):
        nonlocal called
        called = True
        return response()

    with pytest.raises(provider.CostBudgetExceeded):
        provider.invoke_with_retry(
            call,
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.KNOWLEDGE_GENERATION,
            cost_budget=budget,
            max_input_tokens=3000,
            max_output_tokens=512,
            request_context="synthetic",
        )
    assert called is False
    assert budget.spent_usd == 0
    assert budget.reserved_usd == 0


def test_budget_settles_from_observed_usage_at_the_conservative_cache_write_rate():
    usage = provider.TokenUsage(input_tokens=100, output_tokens=20, cached_input_tokens=100)
    budget = provider.CostBudget(limit_usd=0.01)
    reservation = budget.reserve(max_input_tokens=4096, max_output_tokens=100)

    budget.settle(reservation, usage)

    assert budget.reserved_usd == 0
    assert budget.spent_usd == usage.conservative_cost_usd
    assert budget.spent_usd > usage.cost_usd


def test_provider_failure_consumes_reservation_and_retry_obeys_deadline():
    now = [0.0]
    deadline = provider.RequestDeadline.start(1.0, clock=lambda: now[0])
    budget = provider.CostBudget(limit_usd=0.01)
    ledger = provider.CallLedger()
    calls = []

    def call(_timeout):
        calls.append(1)
        raise StatusError(503)

    def pause(_seconds):
        now[0] = 1.0

    with pytest.raises(provider.RequestDeadlineExceeded):
        provider.invoke_with_retry(
            call,
            deadline=deadline,
            stage=provider.Stage.ROUTING,
            ledger=ledger,
            cost_budget=budget,
            max_input_tokens=4096,
            max_output_tokens=100,
            request_context="synthetic",
            clock=lambda: now[0],
            pause=pause,
        )
    assert len(calls) == 1
    assert ledger.calls == 1
    assert ledger.estimated_cost_usd > 0
    assert budget.spent_usd > 0


def test_missing_usage_is_an_error_and_cost_reservation_is_kept():
    ledger = provider.CallLedger()
    budget = provider.CostBudget(limit_usd=0.01)

    with pytest.raises(provider.ProviderCallError) as caught:
        provider.invoke_with_retry(
            lambda _timeout: SimpleNamespace(content="synthetic"),
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.CLASSIFICATION,
            ledger=ledger,
            cost_budget=budget,
            max_input_tokens=4096,
            max_output_tokens=50,
            request_context="synthetic",
        )

    assert caught.value.category is provider.ErrorCategory.USAGE_UNAVAILABLE
    assert ledger.error_categories == ["usage_unavailable"]
    assert budget.spent_usd > 0


def test_call_ledger_reports_latency_sample_and_stage_output_cap():
    ledger = provider.CallLedger()
    for duration in (0.3, 0.1, 0.2):
        ledger.record(
            duration,
            usage=None,
            attempt=0,
            stage=provider.Stage.ROUTING,
            prompt_hash="synthetic-hash",
        )

    assert ledger.latency_summary() == {
        "sample_size": 3,
        "p50_seconds": 0.2,
        "p95_seconds": 0.3,
        "max_seconds": 0.3,
    }
    with pytest.raises(provider.ProviderConfigError):
        provider.invoke_with_retry(
            lambda _timeout: response(),
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.OVERVIEW_RECOVERY,
            max_output_tokens=513,
            request_context="synthetic",
        )


def test_complete_request_scope_shares_budget_and_captures_prompt_fingerprint():
    budget = provider.CostBudget(limit_usd=0.001)
    ledger = provider.CallLedger()

    def request():
        provider.invoke_with_retry(
            lambda _timeout: response(100, 25),
            deadline=provider.current_request_deadline(),
            stage=provider.Stage.KNOWLEDGE_GENERATION,
            max_input_tokens=4096,
            max_output_tokens=50,
            request_context={"prompt": "synthetic-only", "schema": {"type": "object"}},
        )
        provider.current_call_ledger().record_evidence_ids(["chunk:synthetic-1"])

    provider.run_with_request_deadline(
        request, provider.RequestDeadline.start(), ledger, budget
    )

    assert ledger.calls == 1
    assert ledger.prompt_hashes[0] and len(ledger.prompt_hashes[0]) == 64
    assert ledger.evidence_ids == ["chunk:synthetic-1"]
    assert budget.reserved_usd == 0
    assert 0 < budget.spent_usd < budget.limit_usd


def test_input_size_is_checked_before_any_provider_request():
    called = False

    def call(_timeout):
        nonlocal called
        called = True
        return response()

    with pytest.raises(provider.ProviderConfigError):
        provider.invoke_with_retry(
            call,
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.ROUTING,
            max_input_tokens=2048,
            request_context="synthetic",
        )
    assert not called


def test_async_retry_uses_the_same_bounded_policy():
    async def run():
        calls = []

        async def call(_timeout):
            calls.append(1)
            if len(calls) == 1:
                raise StatusError(503)
            return response()

        return await provider.ainvoke_with_retry(
            call,
            deadline=provider.RequestDeadline.start(),
            stage=provider.Stage.KNOWLEDGE_GENERATION,
            pause=lambda _seconds: asyncio.sleep(0),
            request_context="synthetic",
        ), calls

    result, calls = asyncio.run(run())
    assert result.usage_metadata["output_tokens"] == 50
    assert len(calls) == 2
