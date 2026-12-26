"""The information requested from a syllabus, independent of course resolution."""
from __future__ import annotations

from enum import StrEnum
import re
import unicodedata


class AcademicOperation(StrEnum):
    OVERVIEW = "overview"
    TOPICS = "topics"
    OUTCOMES = "outcomes"
    FOCUSED = "focused"


def academic_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[\u064b-\u065f\u0670\u06d6-\u06edـ]", "", text)
    return re.sub("[أإآٱ]", "ا", text)


_OUTCOMES = re.compile(
    r"(?<![a-z])(?:learning (?:outcomes?|objectives?)|(?:academic|course) objectives?|"
    r"(?:skills|competenc(?:y|ies)) (?:will|would|can|does|are|do|in|from)|"
    r"will (?:i|students|we) be able to do|knowledge and skills|(?:the|its) objectives?)(?![a-z])|"
    r"(?:مخرجات|نواتج|اهداف) (?:ال)?(?:تعلم|مقرر|مادة|هالمادة)|"
    r"(?:شو|ما|ايش) (?:هي )?(?:ال)?(?:مهارات|كفاءات) [^؟?\n]{1,70}(?:\b[0-9]{7}\b|[؟?]$)|"
    r"(?:مهارات|كفاءات).{0,50}(?:اكتسب|بكتسب|بتكتسب|اتعلم|بطلع|اخلص|المادة|المقرر|مساق|مادة)|"
    r"(?:الهدف من دراسة|بطلع فاهم|بتعلم اعمل|مهاراتها|كفاءاتها|مخرجاتها|نواتجها|اهدافها|المعارف والمهارات|المعرفة والمهارات|المهارات والمعارف)"
)
_DESCRIPTION = re.compile(
    r"(?<![a-z])(?:syllabus|syllabi|overview|course (?:content|outline|description))(?![a-z])|"
    r"(?:محتو(?:ى|يات)|لمحة|نبذة|وصف المقرر|وصف المادة|وصف المساق|احكيلي عن (?:مادة|مقرر|مساق)|بشكل عام|الفائدة من (?:مادة|مقرر|مساق))"
)
_TOPICS = re.compile(
    r"\b(?:topics?|concepts?|subject matter)\b|"
    r"\bwhat\b.{0,60}\b(?:cover(?:s|ed)?|teach(?:es)?|taught|learn|study)\b|"
    r"مواضيع|موضوعات|مفاهيم|محاور|"
    r"(?:شو|ايش|ماذا).{0,32}(?:بغطي|بتغطي|بتشرح|ادرس|بندرس|بنتعلم|بتعلم|اتعلم|راح اتعلم|رح اتعلم)"
)
_ACTIVITIES = re.compile(
    r"\b(?:labs?|practical activities|hands-on activities|course projects|assignments)\b"
    r"|مختبر|انشطة (?:ال)?عملي|تطبيقات (?:ال)?عملي|مشاريع المقرر|مشاريع المادة"
)
_NARROW = re.compile(
    r"^\s*(?:and )?(?:does|do|is|are|can|could|how|explain how)\b|"
    r"\b(?:whether|with regard to|regarding|with respect to|specifically|"
    r"about (?!the (?:course|syllabus)\b)|which of (?:those|these)|deal(?:s|ing)? with|relat(?:e[ds]?|ing) to|involv(?:e[ds]?|ing)|for using)\b|"
    r"(?:^\s*هل|بخصوص|بالنسبة|المتعلق[هة] ب|الخاصة ب|يتناول.{0,20}كيف|كيف|استشهاد)"
)
_EXPLICIT_TOPICS = re.compile(r"\b(?:topics?|concepts?)\b|مواضيع|موضوعات|مفاهيم|محاور")
_MIXED_REVIEW = re.compile(r"\b(?:excerpts?|citations?)\b|استشهاد")
_WEEKLY = re.compile(r"\b(?:weekly (?:topics?|schedule)|week.by.week|each week)\b|(?:مواضيع|موضوعات) الاسابيع|الاسبوعي[هة]|كل اسبوع")
_RESOURCES = re.compile(r"\b(?:textbooks?|reading list|course references)\b|كتاب المقرر|كتاب المادة|المراجع")
_COVERAGE = re.compile(r"\b(?:does|do|is|are)\b.{0,70}\b(?:cover(?:s|ed)?|teach(?:es)?|include[sd]?)\b|(?:هل).{0,40}(?:يتناول|تتناول|تشمل|يغطي|بتغطي)")


def academic_operation(question: str) -> AcademicOperation | None:
    text = academic_text(question)
    outcomes = _OUTCOMES.search(text)
    description = _DESCRIPTION.search(text)
    topics = _TOPICS.search(text)
    coverage = _COVERAGE.search(text)
    mixed_review = _MIXED_REVIEW.search(text)
    if outcomes or description or topics or coverage or mixed_review or _ACTIVITIES.search(text) or _WEEKLY.search(text) or _RESOURCES.search(text):
        if _NARROW.search(text) or mixed_review or (coverage and not (outcomes or description or topics)):
            return AcademicOperation.FOCUSED
        if outcomes:
            return AcademicOperation.OUTCOMES
        if _EXPLICIT_TOPICS.search(text) or _WEEKLY.search(text):
            return AcademicOperation.TOPICS
        return AcademicOperation.OVERVIEW
    return None


def weekly_request(question: str) -> bool:
    return bool(_WEEKLY.search(academic_text(question)))


def resources_request(question: str) -> bool:
    return bool(_RESOURCES.search(academic_text(question)))


def broad_sections(question: str, operation: AcademicOperation) -> tuple[tuple[str, AcademicOperation], ...]:
    """Keep separately requested topic and outcome sections in scope."""
    if operation == AcademicOperation.OUTCOMES:
        text = academic_text(question)
        topics, outcomes = _EXPLICIT_TOPICS.search(text), _OUTCOMES.search(text)
        if topics and outcomes:
            first, second = sorted((topics, outcomes), key=lambda match: match.start())
            gap = text[first.end():second.start()]
            if re.fullmatch(r"\s*(?:and(?:\s+(?:the|its))?|و)\s*", gap):
                return (("02", AcademicOperation.TOPICS), ("03", AcademicOperation.OUTCOMES))
        return (("03", operation),)
    return (("02", operation),)


def syllabus_query(question: str, operation: AcademicOperation, language: str) -> str:
    # The evaluated selector has a stable overview route. Preserve the original
    # wording of focused or multi-part questions so qualifiers cannot disappear.
    if operation in {AcademicOperation.OVERVIEW, AcademicOperation.TOPICS}:
        return "شو مواضيع هالمادة؟" if language == "ar" else "What topics does this course cover?"
    if operation == AcademicOperation.OUTCOMES:
        return "ما مخرجات التعلم المذكورة في وصف المقرر؟" if language == "ar" else "What learning outcomes are stated in the course syllabus?"
    return question



_ARABIC_TOPIC_REFERENT = re.compile(
    r"^\s*(?:طيب\s+)?(?:شو|ايش|ماذا)\s+(?:بتغطي|تغطي|بتشرح|تشرح)"
    r"(?:\s+(?:المادة|المقرر|المساق))?\s+(?:بخصوص|حول|عن)\s+([^;؛؟?\n]+)[؟?]?$"
)


def focused_recovery_query(question: str) -> str | None:
    match = _ARABIC_TOPIC_REFERENT.fullmatch(academic_text(question))
    if match:
        return f"هل يتناول وصف المقرر موضوع {match[1].strip()}؟"
    return None
