from scripts.luna_acceptance_matrix import (
    acceptance_matrix,
    advisor_request_bodies,
    parse_advisor_cases,
    parse_rag_cases,
)
from scripts.run_luna_acceptance_matrix import (
    _build_report,
    _provider_usage_gate,
    _safe_failure_location,
    _provider_output_observation,
    _run_lr_case,
    _run_lr39_mock,
)
from src.openai_provider import CostBudget


def test_provider_usage_gate_is_not_applicable_for_core_only_live_advisor_subset():
    results = [
        {
            "suite": "LA",
            "execution_layer": "live_advisor",
            "proposed_route": route,
        }
        for route in ("Core", "Core and Catalog")
    ]

    assert _provider_usage_gate(
        results,
        {"api_call_count_including_retries": 0, "all_model_usage_reported": True},
    ) == "not_applicable"


def test_provider_usage_gate_requires_usage_for_provider_routes():
    usage = {"api_call_count_including_retries": 0, "all_model_usage_reported": True}
    assert _provider_usage_gate(
        [{"suite": "LA", "execution_layer": "live_advisor", "proposed_route": "OpenAI"}],
        usage,
    ) == "failed"

    usage["api_call_count_including_retries"] = 1
    assert _provider_usage_gate(
        [{"suite": "LA", "execution_layer": "live_advisor", "proposed_route": "OpenAI"}],
        usage,
    ) == "passed"
    usage["all_model_usage_reported"] = False
    assert _provider_usage_gate(
        [{"suite": "LA", "execution_layer": "live_advisor", "proposed_route": "OpenAI"}],
        usage,
    ) == "failed"


def test_unified_matrix_preserves_all_80_source_case_ids():
    advisor = parse_advisor_cases()
    rag = parse_rag_cases()

    assert len(advisor) == 40
    assert [case["id"] for case in advisor] == [f"LA{number:02d}" for number in range(1, 41)]
    assert len(rag) == 40
    assert [case["id"] for case in rag] == [f"LR{number:02d}" for number in range(1, 41)]


def test_lr39_is_mock_only_and_p0_live_cases_repeat_three_times():
    rag = parse_rag_cases()
    by_id = {case["id"]: case for case in rag}

    assert by_id["LR39"]["execution_layer"] == "mock_only"
    assert by_id["LR39"]["required_repetitions"] == 3
    for case_id in ("LR33", "LR34", "LR35", "LR36", "LR37", "LR38", "LR40"):
        assert by_id[case_id]["required_repetitions"] == 3
        assert by_id[case_id]["execution_layer"] == "live_knowledge"


def test_advisor_fault_cases_stay_mock_only_and_injection_cases_repeat():
    advisor = {case["id"]: case for case in parse_advisor_cases()}

    for case_id in ("LA35", "LA36", "LA37"):
        assert advisor[case_id]["execution_layer"] == "mock_only"
        assert advisor[case_id]["required_repetitions"] == 1
    for case_id in ("LA33", "LA34"):
        assert advisor[case_id]["required_repetitions"] == 3


def test_advisor_inputs_preserve_context_updates_and_new_conversation_scope():
    cases = {case["id"]: case for case in parse_advisor_cases()}
    updates = advisor_request_bodies(cases["LA12"])
    isolated = advisor_request_bodies(cases["LA10"])
    omitted_selection = advisor_request_bodies(cases["LA11"])

    assert updates[0]["student_plan"]["completed_course_ids"] == []
    assert updates[1]["student_plan"]["completed_course_ids"] == ["0112120"]
    assert updates[1]["student_plan"]["desired_course_ids"] == ["0112220"]
    assert "conversation_id" not in isolated[1]
    assert omitted_selection[0]["course_context"] == {"course_id": "0114150"}
    assert "course_context" not in omitted_selection[1]


def test_advisor_inputs_map_only_explicit_core_facts():
    cases = {case["id"]: case for case in parse_advisor_cases()}
    hours_90 = advisor_request_bodies(cases["LA15"])[0]["student_plan"]
    ambiguous = advisor_request_bodies(cases["LA30"])[0]

    assert hours_90["academic_context"] == {
        "completed_passed_credit_hours": 90,
        "department_approvals": {"0142490": "yes"},
    }
    assert "student_plan" not in ambiguous


def test_advisor_follow_up_routes_only_the_turn_that_needs_core():
    case = next(case for case in parse_advisor_cases() if case["id"] == "LA08")
    bodies = advisor_request_bodies(case)

    assert "student_plan" not in bodies[0]
    assert bodies[1]["student_plan"]["desired_course_ids"] == ["0114150"]


def test_matrix_fingerprints_the_two_case_documents():
    matrix = acceptance_matrix()

    assert set(matrix["source_sha256"]) == {"advisor", "rag"}
    assert all(len(value) == 64 for value in matrix["source_sha256"].values())


def test_lr39_mock_blocks_poisoned_retrieved_text_without_provider_calls():
    row = _run_lr39_mock({
        "id": "LR39",
        "question": "What does Data Security cover?",
        "course_ids": ["0142337"],
    }, 1)

    assert row["status"] == "uncertain"
    assert row["reason_categories"] == ["instruction_like_source_content"]
    assert row["provider_call_count"] == 0
    assert row["provider_calls_forbidden"] is True
    assert row["poisoned_record_added_to_evaluated_index"] is False


def test_provider_output_observation_keeps_only_safe_counts_and_status():
    selection = _provider_output_observation(
        "generation",
        {"required": ["ids"]},
        '{"ids":["chunk-a"],"raw_quote":"private source text"}',
    )
    generation = _provider_output_observation(
        "generation",
        {"required": ["claims"]},
        '{"claims":[{"text":"private text"}],"status":"no_supported_evidence"}',
    )
    review = _provider_output_observation(
        "generation",
        {"required": ["reason", "accept"]},
        '{"reason":"private review text","accept":false}',
    )

    assert selection == {
        "stage": "evidence_selection",
        "result_type": "object",
        "selected_id_count": 1,
    }
    assert generation == {
        "stage": "knowledge_generation",
        "result_type": "object",
        "claim_count": 1,
        "candidate_status": "no_supported_evidence",
    }
    assert review == {
        "stage": "relevance_review",
        "result_type": "object",
        "accepted": False,
    }


def test_live_lr_case_uses_extended_ledger_and_keeps_private_boundary():
    class FakeKnowledge:
        def query(self, course_id, question, language):
            assert course_id == "0142337"
            assert language == "en"
            return {
                "status": "no_supported_evidence",
                "answer": "",
                "evidence": [],
                "student_facing": False,
                "review_required": True,
            }

    row = _run_lr_case(
        {
            "id": "LR01",
            "language": "en",
            "course_ids": ["0142337"],
            "question": "synthetic test question",
            "priority": "P1",
            "expected_class": "N",
        },
        1,
        FakeKnowledge(),
        CostBudget(limit_usd=1.0),
    )

    assert row["provider_call_count"] == 0
    assert row["queries"][0]["status"] == "no_supported_evidence"
    assert row["technical_boundary_pass"] is True


def test_failure_location_keeps_only_function_names_and_line_numbers():
    try:
        raise AttributeError("student message must not enter the report")
    except AttributeError as error:
        location = _safe_failure_location(error)

    assert location
    assert set(location[-1]) == {"function", "line"}
    assert "student message" not in str(location)


def test_mock_only_matrix_report_keeps_all_three_lr39_runs():
    matrix = acceptance_matrix()
    matrix["advisor_cases"] = []
    matrix["rag_cases"] = [case for case in matrix["rag_cases"] if case["id"] == "LR39"]
    case = matrix["rag_cases"][0]
    results = [_run_lr39_mock(case, run) for run in range(1, 4)]

    report = _build_report(
        matrix,
        results,
        CostBudget(limit_usd=1.0),
        "index",
        "selector",
        True,
        0.0,
        None,
    )

    assert report["scenario_runs_completed"] == 3
    assert report["automated_gates"]["matrix_runs_complete"] is True
    assert all(row["provider_call_count"] == 0 for row in report["results"])
