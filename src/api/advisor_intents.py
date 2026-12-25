"""Bounded intent classification over public task cues only."""

import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict

from src.agent.llm import get_llm
from src.openai_provider import (
    Stage,
    current_request_deadline,
    invoke_with_retry,
    parsed_output,
    with_luna_structured_output,
)

_WORDS = frozenset("""
    start new beginner first semester term next plan planning prepare organize arrange
    list show courses classes modules current already finished finished completed passed
    earned hours credits selected desired picks suggestions suggest recommend alternatives
    learn study studying taught learnable instruction instructional subject material module units focuses focus teaches covers
    تعلم اتعلم بندرس ادرس شرح بتناول موضوع محاور مادة مقرر
    طالب جديد جاي القادم فصل اول ابدا بلش ابلش ترتيب خطة خطتي الحالي الحالية
    خلصت مخلصها منتهي انهيت اجتزت ناجح ناجحة ساعة ساعات معي عندي اخترت اخترتها
    المقررات المواد مواد مقررات بدائل اقترحلي انصحني ترشيح حاب ماخذها ابدأ
""".split())
_PRIVATE = re.compile(
    r"@|(?:https?://\S+)|\b[0-9٠-٩]{8,}\b|\b(?:password|api key|student id|my name|address|phone|"
    r"i (?:have |had |already )?(?:earned|completed|passed))\b|"
    r"(?<![\u0621-\u064a])(?:رقمي|اسمي|عنواني|هويتي|سرية)(?![\u0621-\u064a])|"
    r"(?:معي|عندي|خلصت|ناجح|جبت|معدلي)\s*[0-9٠-٩]|(?:[0-9٠-٩]+)\s*(?:ساع|credits?)|"
    r"\b(?:my (?:gpa|grade)|i (?:got|scored|received)\s+\d)\b",
    re.IGNORECASE,
)


class IntentDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent: Literal["planning", "completed", "desired", "passed_hours", "recommendations", "course_content", "unknown"]


def contains_private_details(question: str) -> bool:
    return bool(_PRIVATE.search(question))


def classify_intent(question: str) -> str | None:
    normalized = re.sub(r"[أإآ]", "ا", unicodedata.normalize("NFKC", question).casefold())
    cues = [word for word in re.findall(r"[^\W\d_]+", normalized) if word in _WORDS][:20]
    if len(cues) < 2:
        return None
    try:
        messages = [
            ("system", "Classify the public task words into one of the permitted planning or course content intents. "
             "Use unknown unless the cues are sufficient. Return only the structured intent. Never infer student facts."),
            ("human", " ".join(cues)),
        ]
        result = invoke_with_retry(
            lambda _timeout: with_luna_structured_output(
                get_llm(), IntentDecision
            ).invoke(messages),
            deadline=current_request_deadline(),
            stage=Stage.CLASSIFICATION,
            request_context={"messages": messages, "schema": IntentDecision.model_json_schema()},
        )
        decision = IntentDecision.model_validate(parsed_output(result))
    except Exception:
        return None
    if decision.intent == "course_content" and not set(cues).intersection({
        "learn", "study", "studying", "taught", "learnable", "instruction", "instructional",
        "material", "units", "focuses", "focus", "teaches", "covers",
        "تعلم", "اتعلم", "بندرس", "ادرس", "شرح", "بتناول", "موضوع", "محاور",
    }):
        return None
    return None if decision.intent == "unknown" else decision.intent
