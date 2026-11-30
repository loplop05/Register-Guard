import pytest

from src.agent.knowledge_adapter import query_course_content


COURSE_ID = "0114150"
QUESTION = "What does this course cover?"


class FakeKnowledgeAPI:
    def __init__(self, response=None, *, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def query(self, course_id, question, language):
        self.calls.append((course_id, question, language))
        if self.error is not None:
            raise self.error
        return self.response


def envelope(status):
    return {
        "api_version": "rg08_internal_v1",
        "course_id": COURSE_ID,
        "student_facing": False,
        "answer": "",
        "status": status,
    }


@pytest.mark.parametrize(("language", "question"), [("ar", "شو محتوى المادة؟"), ("en", "x" * 2000)])
def test_passes_resolved_id_question_and_language_unchanged(language, question):
    api = FakeKnowledgeAPI(envelope("profile_only"))

    result = query_course_content(api, COURSE_ID, question, language)

    assert api.calls == [(COURSE_ID, question, language)]
    assert result["action"] == "limited_profile"


@pytest.mark.parametrize(
    ("course_id", "question", "language"),
    [
        (114150, QUESTION, "en"),
        ("114150", QUESTION, "en"),
        ("01141500", QUESTION, "en"),
        ("٠١١٤١٥٠", QUESTION, "ar"),
        (" 0114150", QUESTION, "en"),
        (COURSE_ID, None, "en"),
        (COURSE_ID, " \t", "en"),
        (COURSE_ID, "x" * 2001, "en"),
        (COURSE_ID, QUESTION, "fr"),
        (COURSE_ID, QUESTION, None),
    ],
)
def test_invalid_input_does_not_call_api(course_id, question, language):
    api = FakeKnowledgeAPI(envelope("core_only"))

    result = query_course_content(api, course_id, question, language)

    assert result["action"] == "clarify_input"
    assert api.calls == []


def test_core_only_returns_delegation_signal():
    api = FakeKnowledgeAPI(envelope("core_only"))

    assert query_course_content(api, COURSE_ID, QUESTION) == {
        "action": "delegate_core",
        "message": None,
    }


@pytest.mark.parametrize(
    ("status", "action"),
    [
        ("evidence_review_pending", "review_required"),
        ("profile_only", "limited_profile"),
        ("core_only", "delegate_core"),
        ("invalid_course_id", "clarify_input"),
        ("invalid_question", "clarify_input"),
        ("unknown_course", "clarify_input"),
        ("no_index", "unavailable"),
        ("invalid_index", "unavailable"),
        ("retrieval_error", "unavailable"),
        ("generation_unavailable", "unavailable"),
        ("invalid_generated_evidence", "unavailable"),
        ("no_supported_evidence", "unavailable"),
        ("unsupported_logistics", "unavailable"),
        ("eligible", "unavailable"),
        ("future_status", "unavailable"),
        (["core_only"], "unavailable"),
    ],
)
def test_only_safe_actions_and_messages_cross_the_boundary(status, action):
    response = envelope(status)
    api = FakeKnowledgeAPI(response)
    baseline = query_course_content(api, COURSE_ID, QUESTION, "en")
    response.update(
        evidence=[{"quote": "PRIVATE_EVIDENCE_SENTINEL"}],
        profile_context=[{"text": "PRIVATE_PROFILE_SENTINEL"}],
        reason="PRIVATE_REASON_SENTINEL",
        action="eligible",
        message="PRIVATE_MESSAGE_SENTINEL",
    )

    result = query_course_content(api, COURSE_ID, QUESTION, "en")

    assert result == baseline
    assert result.keys() == {"action", "message"}
    assert result["action"] == action
    if action == "delegate_core":
        assert result["message"] is None
    else:
        assert result["message"]
        assert "PRIVATE_" not in result["message"]


@pytest.mark.parametrize(
    "response",
    [
        None,
        [],
        "invalid",
        {"status": "core_only"},
        {**envelope("core_only"), "api_version": "rg08_internal_v2"},
        {**envelope("core_only"), "course_id": "0142490"},
        {**envelope("core_only"), "student_facing": True},
        {**envelope("core_only"), "student_facing": 0},
        {**envelope("core_only"), "answer": "PRIVATE_ANSWER_SENTINEL"},
        {**envelope("core_only"), "answer": None},
        {key: value for key, value in envelope("core_only").items() if key != "status"},
    ],
)
def test_malformed_response_fails_closed(response):
    result = query_course_content(FakeKnowledgeAPI(response), COURSE_ID, QUESTION)

    assert result == query_course_content(None, COURSE_ID, QUESTION)
    assert result["action"] == "unavailable"


def test_api_exception_fails_closed_without_exposing_exception_text():
    api = FakeKnowledgeAPI(error=RuntimeError("PRIVATE_EXCEPTION_SENTINEL"))

    result = query_course_content(api, COURSE_ID, QUESTION)

    assert result == query_course_content(None, COURSE_ID, QUESTION)
    assert result["action"] == "unavailable"
    assert "PRIVATE_" not in result["message"]
