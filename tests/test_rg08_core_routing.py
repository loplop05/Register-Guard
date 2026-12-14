from __future__ import annotations

import pytest

from src.knowledge.rg08_api import KnowledgeAPI
from src.knowledge.rg08_service import is_core_question


@pytest.mark.parametrize(
    "question",
    [
        "هل أنا مؤهل للتسجيل هذا المقرر؟",
        "انا مؤهلة للتسجيل في المقرر؟",
    ],
)
def test_arabic_eligibility_question_is_routed_to_deterministic_core(tmp_path, question):
    assert is_core_question(question)

    # Core routing happens before the index or any model is loaded.
    response = KnowledgeAPI(tmp_path / "index-not-needed.json").query(
        "0114150", question, "ar"
    )

    assert response["status"] == "core_only"
    assert response["answer"] == ""
    assert response["evidence"] == []
