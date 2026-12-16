"""Project internal KnowledgeAPI results onto safe Advisor actions."""

import re


def query_course_content(
    knowledge, course_id: str, question: str, language: str = "ar", *,
    review_candidate=None, distinguish_failure=False,
) -> dict[str, str | None]:
    """Query an injected KnowledgeAPI for an already-resolved course ID."""
    english = isinstance(language, str) and language == "en"
    clarify = {
        "action": "clarify_input",
        "message": (
            "Please specify the course and question in Arabic or English."
            if english
            else "يرجى تحديد المادة والسؤال بالعربية أو الإنجليزية."
        ),
    }
    unavailable = {
        "action": "unavailable",
        "message": (
            "No approved course content answer is available right now."
            if english
            else "لا تتوفر حالياً إجابة معتمدة عن محتوى المادة."
        ),
    }

    if (
        not isinstance(course_id, str)
        or not re.fullmatch(r"[0-9]{7}", course_id)
        or not isinstance(question, str)
        or len(question) > 2000
        or not question.strip()
        or not isinstance(language, str)
        or language not in ("ar", "en")
    ):
        return clarify
    if knowledge is None:
        return unavailable

    try:
        response = knowledge.query(course_id, question, language)
        if (
            not isinstance(response, dict)
            or response.get("api_version") != "rg08_internal_v1"
            or response.get("course_id") != course_id
            or response.get("student_facing") is not False
            or response.get("answer") != ""
        ):
            return unavailable

        # Only fixed actions and messages may cross the internal API boundary.
        match response.get("status"):
            case "core_only":
                return {"action": "delegate_core", "message": None}
            case "evidence_review_pending":
                if review_candidate is not None:
                    try:
                        review_candidate(course_id, question, response)
                    except Exception:
                        # Internal preparation must not change the public fallback.
                        pass
                return {"action": "review_required", "message": unavailable["message"]}
            case "profile_only":
                return {
                    "action": "limited_profile",
                    "message": (
                        "Detailed approved course content is unavailable."
                        if english
                        else "لا يتوفر وصف تعليمي تفصيلي معتمد لهذه المادة."
                    ),
                }
            case "invalid_course_id" | "invalid_question" | "unknown_course":
                return clarify
            case "no_supported_evidence" | "generation_unavailable" | "invalid_generated_evidence" | "retrieval_error" as status:
                if distinguish_failure:
                    return {"action": status, "message": None}
    except Exception:
        return unavailable

    return unavailable
