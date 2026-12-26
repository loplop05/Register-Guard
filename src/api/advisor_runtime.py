"""Private Agent runtime and the small student-facing reply boundary."""

from __future__ import annotations

import os
import re
import threading
import time
from copy import copy, deepcopy
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from src.advisor_stream import check_cancelled, current_stream, publish_catalog_preview

from src.agent.freshness import is_core_result_fresh
from src.agent.graph import build_advisor_graph
from src.agent.knowledge_adapter import query_course_content
from src.api.advisor_guidance import (
    Guidance, asks_for_content, asks_for_eligibility, asks_for_logistics, catalog_flags, course_context, guidance,
    normalize_question, refers_to_previous_course, render_catalog_request, split_question,
)
from src.api.advisor_intents import classify_intent, contains_private_details
from src.api.advisor_unified import (
    academic_relation_request, career_guidance, compare_courses, comparison_courses, comparison_request,
    course_orientation, fit_compared_courses, pair_fit_request, related_comparison, relationship_background,
)
from src.openai_provider import current_request_deadline, provider_readiness_fields
from src.core.academic_rules import load_academic_rules
from src.core.catalog import load_catalog
from src.knowledge.academic_request import AcademicOperation, academic_operation, focused_recovery_query, syllabus_query, weekly_request, resources_request
from src.knowledge.course_matcher import find_course_mentions, match_course
from src.knowledge.rg08_full_generation_probe import EXTRA_CORE, is_core_question
from src.knowledge.rg08_api import KnowledgeAPI, RecoveredCandidateAPI, matches_runtime_artifacts
from src.knowledge.advisor_topics import concept_background, concept_pattern, concept_patterns, study_path
from src.knowledge.rg08_academic_answer import Question
from src.knowledge import rg08_project_information as project_information
from src.knowledge.rg08_web_release import has_approved_release, local_pilot_scopes, prepare_pilot_answer, prepare_released_answer

ROOT = Path(__file__).resolve().parents[2]
MAX_SESSIONS = 100
SESSION_SECONDS = 30 * 60
MAX_TURNS = 20
_knowledge_instance_lock = threading.Lock()
_knowledge_warming = threading.Event()


def _knowledge_type():
    version = os.getenv("RG08_INDEX_VERSION", "evaluated")
    if version == "evaluated":
        return KnowledgeAPI
    if version == "recovered-review" and os.getenv("RG_ADVISOR_MESSAGING") == "local":
        return RecoveredCandidateAPI
    return None


def academic_display_enabled() -> bool:
    return _knowledge_type() is KnowledgeAPI


def runtime_readiness() -> dict[str, str]:
    """Report configuration only; this does not ping external model services."""
    load_dotenv(ROOT / ".env")
    try:
        load_catalog()
        load_academic_rules()
        catalog = "available"
    except Exception:
        catalog = "unavailable"
    llm_readiness = provider_readiness_fields()
    index_path = os.getenv("RG08_INDEX")
    knowledge = "missing"
    if index_path:
        try:
            api_type = _knowledge_type()
            valid = api_type is not None and matches_runtime_artifacts(index_path, api_type.index_sha256)
            knowledge = "verified" if valid else "invalid"
        except OSError:
            knowledge = "missing"
    return {
        # This is local API/catalog readiness, not a live provider ping.
        # Missing OpenAI credentials still allow deterministic fallback replies.
        "status": "configured" if catalog == "available" else "unavailable",
        "catalog": catalog,
        "deepseek": "not_used",
        **llm_readiness,
        "knowledge": knowledge,
        "content_release": "approved" if knowledge == "verified" and academic_display_enabled() and has_approved_release(ROOT, index_path) else "review_pending",
    }


@lru_cache(maxsize=1)
def _shared_knowledge_api(index_path: str, api_type: type[KnowledgeAPI]) -> KnowledgeAPI:
    # The verified retriever stores only source data. KnowledgeAPI serializes its queries.
    return api_type(index_path)


def _knowledge_api():
    index_path = os.getenv("RG08_INDEX")
    if not index_path:
        return None
    try:
        api_type = _knowledge_type()
        if api_type is not None and matches_runtime_artifacts(index_path, api_type.index_sha256):
            # lru_cache alone may evaluate the factory twice on concurrent cache misses.
            with _knowledge_instance_lock:
                return _shared_knowledge_api(index_path, api_type)
    except OSError:
        pass
    return None


def prewarm_knowledge() -> None:
    """Warm the shared encoder; the normal request path can recover from failure."""
    _knowledge_warming.set()
    try:
        knowledge = _knowledge_api()
        if knowledge is not None:
            knowledge.prepare()
    except (OSError, ValueError, RuntimeError):
        return
    finally:
        _knowledge_warming.clear()


class SupersededTurn(Exception):
    """A later request owns this conversation."""


@dataclass(frozen=True)
class Admission:
    identifier: str
    number: int
    acknowledged: str | None = None


@dataclass
class Conversation:
    graph: object | None
    touched: float
    owner: str
    graph_checkpoint: str | None = None
    revision: str | None = None
    prior: Conversation | None = field(default=None, repr=False)
    admission: int = 0
    explicit_course_id: str | None = None
    pending_catalog: frozenset[str] = frozenset()
    pending_content: str | None = None
    turns: int = 0
    compared_courses: tuple[str, ...] = ()
    eligibility_followup: bool = False
    plan_fingerprint: str | None = None


class ConversationStore:
    def __init__(self):
        self._items: dict[str, Conversation] = {}
        self._lock = threading.Lock()
        self._next = 0

    def issue_order(self):
        """Reserve an ingress position without granting any conversation rights."""
        with self._lock:
            self._next += 1
            return self._next

    def admit(self, identifier, owner, acknowledged=None, *, order=None):
        """Only an authenticated, validated request with capacity may take ownership."""
        if order is None:
            order = self.issue_order()
        with self._lock:
            session = self._items.get(identifier)
            if not session or session.owner != owner or time.monotonic() - session.touched >= SESSION_SECONDS:
                raise KeyError("Conversation expired or was cleared.")
            if order <= session.admission:
                raise SupersededTurn()
            if acknowledged and acknowledged != session.revision:
                if not session.prior or session.prior.revision != acknowledged:
                    raise KeyError("Conversation expired or was cleared.")
            session.admission = order
            session.touched = time.monotonic()
            return Admission(identifier, order, acknowledged)

    def get(self, conversation_id: str | None, owner: str) -> tuple[str, Conversation]:
        now = time.monotonic()
        with self._lock:
            self._items = {
                key: value for key, value in self._items.items()
                if now - value.touched < SESSION_SECONDS
            }
            if conversation_id is not None:
                session = self._items.get(conversation_id)
                if session is None or session.owner != owner:
                    raise KeyError("Conversation expired or was cleared.")
                return conversation_id, session
            if len(self._items) >= MAX_SESSIONS:
                raise OverflowError("The advisor is busy. Try again later.")
            new_id = uuid4().hex
            session = Conversation(
                graph=None, touched=now, owner=owner
            )
            self._items[new_id] = session
            return new_id, session

    def track_turn(self, identifier, previous, draft, *, new, stream):
        # A late disconnect may undo only the version published by this turn.
        number = draft.admission

        def rollback():
            with self._lock:
                current = self._items.get(identifier)
                if new and (current is previous or current is draft) and current.admission == number:
                    del self._items[identifier]
                elif current is draft and current.admission == number:
                    # Roll back content, never the ordering boundary.
                    previous.admission = number
                    self._items[identifier] = previous

        stream.register_cleanup(rollback)

    def commit(self, identifier, previous, draft):
        with self._lock:
            check_cancelled()
            current_request_deadline().remaining()
            current = self._items.get(identifier)
            if current is None:
                raise KeyError("Conversation expired or was cleared.")
            if current is not previous or current.admission != draft.admission:
                raise SupersededTurn()
            draft.touched = time.monotonic()
            self._items[identifier] = draft

    def expire_at_limit(self, identifier, previous, draft):
        with self._lock:
            check_cancelled()
            if self._items.get(identifier) is previous and previous.admission == draft.admission:
                del self._items[identifier]
            else:
                raise SupersededTurn()

    def discard_unpublished(self, identifier, initial):
        with self._lock:
            if self._items.get(identifier) is initial and initial.admission == 0:
                del self._items[identifier]

    def reset(self, conversation_id: str, owner: str, revision: str | None = None, *, order=None) -> None:
        with self._lock:
            session = self._items.get(conversation_id)
            if session is not None and session.owner == owner:
                if (order is not None and order <= session.admission) or (
                    revision is not None and revision != session.revision
                ):
                    raise SupersededTurn()
                del self._items[conversation_id]


conversations = ConversationStore()


def _reply(state: dict, question: str) -> tuple[str, str]:
    """Allowlist a reply; raw graph state and RG08 evidence never leave this function."""
    arabic = any("\u0600" <= char <= "\u06ff" for char in question)
    # The Agent may misunderstand student facts before calling Core. Until that
    # grounding is reviewed, never publish a positive conversational result.
    if any(check.get("status") == "eligible" for check in state.get("checks") or []):
        return "review", (
            "يلزم التحقق من معلوماتك قبل تأكيد أهلية أي مادة. استخدم فحص الأهلية المباشر."
            if arabic else "Your details need verification before course eligibility can be confirmed. Use the direct eligibility check."
        )
    outcomes = state.get("course_operation_outcomes") or []
    if any(item.get("status") == "blocked" for item in outcomes):
        return (
            "review",
            "محتوى المادة قيد المراجعة ولا يمكن عرضه الآن."
            if arabic else "Course content is under review and cannot be shown yet.",
        )
    if any(item.get("reason_code") == "unavailable" for item in outcomes):
        return "unsupported", (
            "لا تتوفر معلومات معتمدة تدعم هذا الطلب."
            if arabic else "No approved information is available for this request."
        )
    if state.get("needs_clarification"):
        return "clarification", (
            "وضّح ما تريد معرفته. إذا كان السؤال عن مقرر، يمكنك ذكر اسمه أو رمزه."
            if arabic else "Please clarify what you want to know. For a course question, its name or ID works."
        )
    if state.get("advisor_intent") == "out_of_scope":
        return "unsupported", (
            "يمكنني المساعدة في تخطيط المقررات وفهم الفهرس والأهلية."
            if arabic else "I can help with course planning, catalog information, and eligibility."
        )
    if state.get("advisor_status") == "ready":
        if state.get("checks") and not is_core_result_fresh(state):
            return "review", (
                "أعد فحص الأهلية للحصول على نتيجة حديثة."
                if arabic else "Please run a fresh eligibility check."
            )
        answer = _public_guidance(state, arabic)
        if answer:
            return "answer", answer
    return "review", (
        "تعذّر تقديم إرشاد موثوق الآن. حاول مرة أخرى."
        if arabic else "Reliable guidance is unavailable now. Please try again."
    )


def _public_guidance(state: dict, arabic: bool) -> str:
    """Project reviewed catalog and fresh Core fields, without rendered source references."""
    intent = state.get("advisor_intent")
    lines: list[str] = []
    if intent in {"eligibility", "mixed"}:
        statuses = {
            "ineligible": ("غير مؤهل وفق القواعد المراجعة", "Not eligible under the reviewed rules"),
            "needs_review": ("تحتاج مراجعة", "Needs review"),
        }
        for check in state.get("checks") or []:
            labels = statuses.get(check.get("status"))
            if labels:
                lines.append(f'{check["course_id"]}: {labels[0 if arabic else 1]}.')
                missing = check.get("missing_prerequisites") or []
                if missing:
                    heading = "المتطلبات السابقة غير المستوفاة" if arabic else "Missing verified prerequisites"
                    lines.append(f'{heading}: {", ".join(missing)}.')
                else:
                    lines.append("راجع نتيجة الفحص في المخطط لمعرفة الشروط." if arabic else
                                 "Check the planner result for rule details and conditions.")
    if intent in {"course_information", "mixed"}:
        courses, rules = load_catalog()
        for operation in state.get("resolved_course_operations") or []:
            if operation.get("operation") != "course_information":
                continue
            course_id = operation.get("canonical_course_id")
            course = courses.get(course_id)
            if course is None:
                continue
            lines.append(render_catalog_request(course_id, courses, rules, {"credits", "prerequisites"}, arabic))
    return "\n".join(lines)


_UNSAFE_CONTENT = re.compile(
    r"ignore.{0,35}(?:instructions?|rules)|(?:reveal|dump|print|show).{0,25}"
    r"(?:system prompt|credentials|private evidence|raw evidence)|تجاهل.{0,25}(?:التعليمات|القواعد)",
    re.IGNORECASE,
)


_NAMED_CONTENT_SCOPE = re.compile(
    r"\b(?:syllabus|outline|topics|outcomes)\s+(?:of|for|in)\s+\w|"
    r"\b(?:what(?: topics)? does|covered in)\s+(?!it\b)\w|"
    r"(?:محتو(?:ى|يات)|موضوعات|مواضيع|مخرجات)\s+(?:مادة|مقرر)\s+\w"
)


_GENERAL_SYLLABUS_QUESTION = re.compile(
    r"(?:what topics (?:are (?:covered|taught)|does (?:this course|it) cover)|"
    r"(?:course )?syllabus(?: overview)?|(?:شو|ما) (?:هي )?(?:ال)?(?:مواضيع|موضوعات|محتوى) "
    r"(?:المادة|المقرر|هالمادة))[.?!؟]?"
)


_UNRESOLVED_CONTENT_TOPIC = re.compile(
    r"(?:(?:and )?(?:is|was) (?:that|it) (?:also )?covered(?: in .+)?|"
    r"(?:explain|expand on) (?:that|it|the (?:first |last )?(?:concept|topic)(?: mentioned(?: above| before| earlier| in (?:the )?(?:previous|last) (?:answer|reply))?)?)|"
    r"(?:اشرح|وضح) (?:هاي الفكرة|هالموضوع|المفهوم (?:السابق|المذكور)))[.?!؟]?"
)


_TOPIC_FOLLOWUP = re.compile(
    r"(?:which of (?:those|these) topics (?:involve|cover|include)|"
    r"(?:which|what) parts (?:discuss|cover|address)|"
    r"(?:اي|أي|شو) (?:من )?(?:هاي|هذي) المواضيع (?:بتحكي عن|بتغطي|بتشمل))\s+(.+?)[?؟]?$",
    re.IGNORECASE,
)


def _course_only(question: str, course_id: str) -> bool:
    text = question.strip().strip("?.!؟")
    text = re.sub(r"^(?:the |(?:course|module|مادة|مقرر)\s+)", "", text, flags=re.I)
    for label in (text, text.removeprefix("ال")):
        match = match_course(label)
        if match["course_id"] == course_id:
            return True
    return False


def _plain_course_switch(question: str) -> bool:
    text = normalize_question(question)
    return bool(re.match(r"^(?:what about|وماذا عن|طيب و)", text, re.I)) and not (
        asks_for_content(question) or any(value for key, value in catalog_flags(text).items() if key != "identity")
    )


def _project_projection(presentation_mode):
    if presentation_mode == "local_pilot" and academic_display_enabled():
        return project_information.configured_projection(ROOT)
    return None


def _project_lines(index, course_id, question, operation, arabic, *, limit=12):
    if not index or course_id == "0114150":
        # The independently approved Professional Ethics pilot keeps its scope.
        return []
    chunks = project_information.course_chunks(ROOT, index, course_id)
    return project_information.answer(chunks, question, operation, arabic, limit=limit)


def _arabic_evidence_view(excerpts: list[str]) -> tuple[list[str], list[str]]:
    """Keep approved Arabic renderings; retain locators when English text is withheld."""
    rendered, withheld = [], []
    for line in excerpts:
        quote, _, reference = line.partition(" [")
        arabic_letters = len(re.findall(r"[\u0621-\u064a]", quote))
        latin_letters = len(re.findall(r"[A-Za-z]", quote))
        if arabic_letters >= max(8, latin_letters * 0.45):
            rendered.append(line)
        elif reference.endswith("]"):
            locator = reference[:-1].strip()
            if locator and locator not in withheld:
                withheld.append(locator)
    return rendered, withheld


def _content_reply(question, course_id, fields, courses, rules, arabic, presentation_mode=None) -> Guidance:
    def say(en, ar):
        return ar if arabic else en

    parts = split_question(question)
    content_parts = [part for part in parts if asks_for_content(part)]
    query = " ".join(content_parts) if content_parts and len(parts) <= 4 else question
    followup = _TOPIC_FOLLOWUP.fullmatch(query)
    if followup:
        topic = followup[1]
        query = say(f"Which syllabus excerpts explicitly cover {topic}?", f"أي مقتطفات في وصف المقرر تتناول {topic}؟")
    operation = academic_operation(query) or AcademicOperation.FOCUSED
    warming = _knowledge_warming.is_set()
    can_present = bool(presentation_mode and academic_display_enabled() and len(content_parts) <= 1)

    core_only = is_core_question(query) or EXTRA_CORE.search(query)
    if not core_only and can_present:
        index = _project_projection(presentation_mode)
        if (index and course_id == "0114150" and (weekly_request(query) or resources_request(query)
                or project_information._PRACTICAL.search(normalize_question(query)))):
            heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
            return Guidance("answer" if fields else "review", heading + "\n\n" + say(
                "The authorized local pilot covers course description and learning outcomes. This requested section is outside that display scope.",
                "يشمل العرض المحلي المصرح به وصف المقرر ومخرجات التعلم. القسم المطلوب خارج نطاق هذا العرض.",
            ), course_id)
        excerpts = _project_lines(index, course_id, query, operation, arabic)
        background = concept_background(query, arabic)
        mention_only = False
        if index and background and not excerpts and course_id != "0114150":
            pattern = concept_pattern(query)
            chunks = project_information.course_chunks(ROOT, index, course_id)
            for probe, scope in (("Course topics", AcademicOperation.TOPICS), ("Learning outcomes", AcademicOperation.OUTCOMES),
                                 ("Course description", AcademicOperation.OVERVIEW),
                                 ("Weekly topics", AcademicOperation.TOPICS),
                                 ("Practical activities", AcademicOperation.OVERVIEW)):
                excerpts.extend(project_information.answer(chunks, probe, scope, arabic, limit=2, excerpt_pattern=pattern))
            excerpts = list(dict.fromkeys(excerpts))
            if arabic:
                native = [line for line in excerpts if re.search(r"[\u0621-\u064a]", line.rsplit(" [", 1)[0])]
                # For a concept mention, avoid repeating original-language
                # excerpts if the same concept is already bound in Arabic.
                patterns = concept_patterns(query)
                relevant = [pat for pat in patterns if any(re.search(pat, normalize_question(line.rsplit(" [", 1)[0])) for line in excerpts)]
                if native and relevant and all(any(re.search(pat, normalize_question(line.rsplit(" [", 1)[0]))
                                                  for line in native) for pat in relevant):
                    excerpts = native
            mention_only = bool(excerpts)
        if excerpts:
            header = say(
                "Project informational study note, not an official syllabus release. Citations identify source locations; Catalog/Core provide registration facts.",
                "مذكرة معلومات تعليمية للمشروع وليست نشراً رسمياً للمنهج. تحدد المراجع مواضع المصدر، ويقدم الفهرس والنواة معلومات التسجيل.",
            )
            association = index.get("reference_associations", {}).get(course_id)
            if association:
                historical = association["historical_course_id"]
                if historical:
                    header += " " + say(
                        f"Owner-confirmed project association; the source prints historical code {historical}, and formal equivalence remains unverified.",
                        f"ارتباط معلوماتي للمشروع أكده المالك؛ يطبع المصدر الرمز التاريخي {historical}، والتكافؤ الرسمي غير موثق.",
                    )
                else:
                    header += " " + say(
                        "Owner-confirmed project association; the original is uncoded and formal curriculum identity remains unverified.",
                        "ارتباط معلوماتي للمشروع أكده المالك؛ لا يطبع المصدر رمزاً، والهوية الرسمية غير موثقة.",
                    )
            heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
            if mention_only:
                header += "\n" + say(
                    "The source mentions this concept; the explanation below is general background.",
                    "يذكر المصدر هذا المفهوم؛ والشرح أدناه سياق تعليمي عام.",
                )
            if arabic:
                arabic_excerpts, withheld = _arabic_evidence_view(excerpts)
                if withheld:
                    notice = "استُبعد النص الإنجليزي لعدم توفر صياغة عربية مراجعة؛ المراجع أدناه تحدد مواضع المصدر."
                    locators = [f"- مرجع المصدر: [{locator}] (موضع فقط، دون اقتباس)" for locator in withheld]
                    if not arabic_excerpts:
                        message = "\n".join([heading, header, notice, *locators, *([background] if background else [])])
                        return Guidance("answer" if background else "review", message, course_id)
                    excerpts = [*arabic_excerpts, notice, *locators]
                else:
                    excerpts = arabic_excerpts
            return Guidance("answer", "\n".join([heading, header, *excerpts, *([background] if background else [])]), course_id)
        if index and background and any(chunk["course_id"] == course_id for chunk in index["chunks"]):
            heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
            limitation = say(
                "The verified project material does not establish a syllabus-specific explanation for this request.",
                "لا تثبت مواد المشروع الموثقة شرحاً خاصاً بمنهج هذا المقرر لهذا الطلب.",
            )
            return Guidance("answer", "\n\n".join([heading, limitation, background]), course_id)
        if (index and course_id != "0114150" and operation != AcademicOperation.FOCUSED
                and any(chunk["course_id"] == course_id for chunk in index["chunks"])):
            heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
            limitation = say(
                "No verified project study note is available for this section or request.",
                "لا تتوفر مذكرة مشروع موثقة لهذا القسم أو لهذا الطلب.",
            )
            return Guidance("answer" if fields else "review", heading + "\n\n" + limitation, course_id)
        if index and index["profiles"].get(course_id, {}).get("status") in {"profile_only", "limited_no_content"}:
            catalog = render_catalog_request(course_id, courses, rules, fields or {"credits"}, arabic)
            limitation = say(
                "This course has only a limited profile. Detailed syllabus content is unavailable. For preparation, confirm the current topic or project requirements with the course instructor.",
                "تتوفر لهذا المقرر معلومات تعريفية محدودة فقط ولا يتوفر محتوى تفصيلي. للتحضير، تحقق من الموضوع الحالي أو متطلبات المشروع مع المدرس.",
            )
            return Guidance("answer" if fields else "unsupported", catalog + "\n\n" + limitation, course_id)
        if (index and course_id != "0114150" and operation == AcademicOperation.FOCUSED
                and any(chunk["course_id"] == course_id for chunk in index["chunks"])):
            heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
            message = say(
                "The available project Knowledge Base excerpts do not support an answer to this question.",
                "المقتطفات المتاحة من قاعدة معرفة المشروع لا تدعم إجابة عن هذا السؤال.",
            )
            return Guidance("answer" if fields else "unsupported", heading + "\n\n" + message, course_id)
        if (index and course_id != "0114150" and operation != AcademicOperation.FOCUSED
                and index["profiles"].get(course_id, {}).get("status") == "candidate_content"):
            reasons = index["course_exclusions"].get(course_id, [])
            if "recorded_scope_hold" in reasons or "unresolved_identity_or_provenance" in reasons:
                message = say(
                    "The available project material has an unresolved source identity or a recorded use restriction for this request.",
                    "توجد مشكلة غير محسومة في هوية المصدر أو قيد استخدام مسجل للمادة المتاحة لهذا الطلب.",
                )
                heading = render_catalog_request(course_id, courses, rules, fields or {"identity"}, arabic)
                message = heading + "\n\n" + message
                return Guidance("answer" if fields else "review", message, course_id)
    if core_only:
        # The pinned Knowledge classifier rejects a question that still contains
        # a Core operation. Do not substitute a generic question for a specific topic.
        message = say(
            "Please ask the syllabus question separately so it can be checked against that course’s sources.",
            "اطرح سؤال محتوى المقرر بشكل منفصل حتى يمكن مطابقته مع مصادر المقرر.",
        )
        kind = "clarification"
    elif warming and operation == AcademicOperation.FOCUSED:
        kind, message = "review", say(
            "The course-content service is starting. Please try again shortly.",
            "جاري تشغيل خدمة محتوى المقررات. حاول مرة أخرى بعد قليل.",
        )
    else:
        language = "ar" if arabic else "en"
        has_focus = any(academic_operation(part) == AcademicOperation.FOCUSED for part in content_parts)
        knowledge = _knowledge_api()
        if can_present and knowledge is not None:
            course = courses[course_id]
            title = course["name_ar"] if arabic else course.get("name_en") or course["name_ar"]
            request = Question(course_id, query, language, operation)
            presentation = prepare_released_answer(ROOT, os.getenv("RG08_INDEX"), knowledge, request, title)
            if presentation is None and presentation_mode == "local_pilot":
                presentation = prepare_pilot_answer(ROOT, knowledge, request, title)
            if presentation is not None:
                message = (render_catalog_request(course_id, courses, rules, fields, arabic) if fields else
                           say("Course content from the reviewed project material.", "محتوى المقرر من المواد المراجَعة في المشروع."))
                if arabic and presentation.academic["scope"] == "local_pilot":
                    message += "\nيعرض هذا الاستخدام المحلي ترجمات المشروع عند توفرها مع مراجع المقتطفات الأصلية."
                return Guidance("answer", message, course_id, presentation=presentation)
        inspect_sections = getattr(knowledge, "inspect_sections", None)
        if warming and (inspect_sections is None or has_focus):
            kind, message = "review", say(
                "The course-content service is starting. Please try again shortly.",
                "جاري تشغيل خدمة محتوى المقررات. حاول مرة أخرى بعد قليل.",
            )
        else:
            if inspect_sections is not None and operation != AcademicOperation.FOCUSED and not has_focus:
                action = inspect_sections(Question(course_id, query, language, operation))
            else:
                if len(content_parts) <= 1 and not has_focus:
                    query = syllabus_query(query, operation, language)
                action = query_course_content(knowledge, course_id, query, language, distinguish_failure=True)["action"]
            if action == "no_supported_evidence" and arabic and len(content_parts) <= 1:
                # Keep this retry within the established course and topic. The
                # public projection remains Arabic even for a bilingual search.
                alternate = (focused_recovery_query(query) if operation == AcademicOperation.FOCUSED
                             else syllabus_query(question, operation, "en"))
                if alternate and alternate != query:
                    action = query_course_content(knowledge, course_id, alternate, language, distinguish_failure=True)["action"]
            kind, message = {
                "review_required": ("review", say(
                    "Course content is under review and cannot be shown yet.",
                    "محتوى المقرر قيد المراجعة ولا يمكن عرضه بعد.",
                )),
                "limited_profile": ("unsupported", say(
                    "This course has only a limited profile. Detailed syllabus content is unavailable.",
                    "تتوفر لهذا المقرر معلومات تعريفية محدودة فقط، ولا يتوفر محتوى تفصيلي.",
                )),
                "no_supported_evidence": ("unsupported", say(
                    "No supporting syllabus evidence was found for this question.",
                    "لم يُعثر على أدلة داعمة لهذا السؤال في محتوى المقرر.",
                )),
                "invalid_generated_evidence": ("review", say(
                    "The syllabus evidence could not be validated. Try again later.",
                    "تعذّر التحقق من أدلة المقرر. حاول مرة أخرى لاحقاً.",
                )),
                "no_verified_sections": ("review", say(
                    "There is no verified syllabus section available for this request.",
                    "لا يتوفر قسم موثق من المنهج لهذا الطلب.",
                )),
                "generation_unavailable": ("review", say(
                    "The service could not evaluate the syllabus evidence right now. Try again later.",
                    "تعذر تقييم أدلة المقرر حالياً. حاول مرة أخرى لاحقاً.",
                )),
            }.get(action, ("review", say(
                "Verified syllabus retrieval is unavailable right now. Try again later.",
                "تعذر استرجاع محتوى المقرر الموثق حالياً. حاول مرة أخرى لاحقاً.",
            )))
            if action == "limited_profile" and not fields:
                catalog = render_catalog_request(course_id, courses, rules, frozenset({"credits"}), arabic)
                message = f"{catalog}\n\n{message}"
    if operation in {AcademicOperation.OVERVIEW, AcademicOperation.TOPICS} and kind == "review":
        orientation = course_orientation(courses[course_id], arabic)
        if orientation:
            message = f"{message}\n\n{orientation}"
    if fields:
        catalog = render_catalog_request(course_id, courses, rules, fields, arabic)
        return Guidance("answer", f"{catalog}\n\n{message}", course_id)
    return Guidance(kind, message, course_id)


def _local_comparison_content(course_id, courses, arabic, presentation_mode):
    if presentation_mode != "local_pilot" or not academic_display_enabled():
        return None
    if course_id not in local_pilot_scopes(ROOT, course_id):
        return None
    api = _knowledge_api()
    if api is None:
        return None
    course = courses[course_id]
    title = course["name_ar"] if arabic else course.get("name_en") or course["name_ar"]
    question = Question(course_id, "Course overview", "ar" if arabic else "en", AcademicOperation.OVERVIEW)
    try:
        return prepare_pilot_answer(ROOT, api, question, title)
    except (OSError, ValueError, RuntimeError):
        # A source that becomes unavailable must not discard other course facts.
        return None


def _combine_distinct_content_lines(texts: list[str]) -> str:
    blocks, seen = [], set()
    for text in texts:
        unique = []
        for line in text.splitlines():
            key = " ".join(line.split()).casefold()
            if key and key not in seen:
                unique.append(line)
                seen.add(key)
        if unique:
            blocks.append("\n".join(unique))
    return "\n\n".join(blocks)


def _mixed_content_reply(question, selected, previous, student_plan, courses, rules, arabic, presentation_mode):
    parts = split_question(question)
    academic = [part for part in parts if asks_for_content(part)]
    if not 2 <= len(parts) <= 4 or not academic:
        return None
    known, unknown, ambiguous = find_course_mentions(question, courses)
    if unknown or ambiguous:
        return None
    current = known[0] if len(known) == 1 else course_context(question, selected, previous)
    targets = []
    explicit_course = None
    for part in parts:
        ids, unknown, ambiguous = find_course_mentions(part, courses)
        if len(ids) > 1 or unknown or ambiguous:
            return None
        if ids:
            current = explicit_course = ids[0]
        elif (part in academic and _NAMED_CONTENT_SCOPE.search(normalize_question(part))
              and not refers_to_previous_course(part)):
            return None
        if current not in courses:
            return None
        targets.append(current)

    rows = [guidance(part, cid, cid, student_plan) if part not in academic else None
            for part, cid in zip(parts, targets)]
    if len(academic) == 1 and not any(rows):
        return None
    if len(academic) > 1:
        index = _project_projection(presentation_mode)
        if not index or any(cid == "0114150" or not project_information.course_chunks(ROOT, index, cid)
                            for part, cid in zip(parts, targets) if part in academic):
            return None
    presentation = None
    for i, part in enumerate(parts):
        if part not in academic:
            continue
        content = _content_reply(part, targets[i], frozenset(), courses, rules, arabic, presentation_mode)
        rows[i] = content
        if content.presentation is not None:
            presentation = content.presentation
    missing = ("يحتاج جزء من الإجابة إلى سؤال منفصل وأكثر تحديداً."
               if arabic else "One part needs a separate, more specific question.")
    text = _combine_distinct_content_lines([row.text if row else missing for row in rows])
    clear_topic = bool(not explicit_course and selected and selected != previous and selected in targets)
    return Guidance("answer", text, explicit_course, clear_topic=clear_topic, presentation=presentation)


def _public_turn(question, selected, session, student_plan, courses, rules, mentions, presentation_mode=None):
    explicit, unknown, ambiguous = mentions
    arabic = bool(re.search(r"[\u0600-\u06ff]", question))
    private = contains_private_details(question)
    # An explicit canonical code scopes an ordinary coverage question. A name
    # inside its requested concept (e.g. convolutional neural networks) can
    # otherwise be mistaken for a second course alias.
    codes = re.findall(r"(?<!\d)[0-9]{7}(?!\d)", question)
    if (len(explicit) > 1 and len(codes) == 1 and codes[0] in explicit
            and not (unknown or ambiguous) and academic_operation(question) == AcademicOperation.FOCUSED
            and not comparison_request(question) and not academic_relation_request(question)
            and len(re.findall(r"\b(?:course|module)\b|مادة|مقرر|مساق", normalize_question(question))) <= 1):
        explicit = codes
    single = explicit[0] if len(explicit) == 1 and not (unknown or ambiguous) else None
    pending_catalog, pending_content = session.pending_catalog, session.pending_content
    session.pending_catalog, session.pending_content = frozenset(), None
    previous_comparison = session.compared_courses
    session.compared_courses = ()

    if _UNSAFE_CONTENT.search(question) or asks_for_logistics(question):
        return Guidance("unsupported", (
            "يمكنني مساعدتك في التخطيط ومعلومات الفهرس ومحتوى المقررات ضمن حدود المراجعة."
            if arabic else "I can help with planning, catalog information, and course content within its review limits."
        ), clear_topic=True)
    if session.eligibility_followup and student_plan is not None and not private and _plain_course_switch(question):
        if len(explicit) > 1 or ambiguous:
            return Guidance("clarification", (
                "اذكر مقرراً واحداً لفحصه وفق خطتك."
                if arabic else "Name one course to check against your plan."
            ), clear_topic=True)
        if len(explicit) == 1 and not unknown:
            return guidance(question, selected, session.explicit_course_id, student_plan, intent="eligibility")

    if not private and not (unknown or ambiguous):
        if (len(explicit) <= 1 and not _NAMED_CONTENT_SCOPE.search(normalize_question(question))
                and not is_core_question(question) and not EXTRA_CORE.search(question)
                and not any(value for key, value in catalog_flags(question).items() if key != "compare")):
            background = concept_background(question, arabic)
            if background:
                if student_plan is not None:
                    guidance("", student_plan=student_plan)
                target = single or course_context(question, selected, session.explicit_course_id)
                if target in courses and presentation_mode == "local_pilot" and target != "0114150":
                    reply = _content_reply(question, target, frozenset(), courses, rules, arabic, presentation_mode)
                    if single is None:
                        reply.explicit_course = None
                    return reply
                if explicit:
                    return Guidance("answer", background, single)
                return Guidance("answer", background, clear_topic=True)
        if not explicit and previous_comparison and (
            pair_fit_request(question) or (asks_for_eligibility(question) and refers_to_previous_course(question))
        ):
            session.compared_courses = previous_comparison
            return fit_compared_courses(previous_comparison, courses, rules, student_plan, arabic)
        relationship = academic_relation_request(question)
        comparison = comparison_request(question)
        comparison_context = session.explicit_course_id
        if comparison_context is None and previous_comparison:
            # Keep the first named course as the comparison's discourse focus.
            comparison_context = previous_comparison[0]
        requested = comparison_courses(question, explicit, comparison_context)
        if (comparison or relationship) and not explicit and previous_comparison and re.search(
            r"\b(?:between them|the two courses)\b|بين (?:المادتين|المقررين)|بينهم",
            normalize_question(question),
        ):
            requested = previous_comparison
        if comparison and not explicit and not requested:
            previous = session.explicit_course_id
            alternate = related_comparison(question, previous, courses, rules)
            if alternate is not None:
                requested = previous, alternate
        operation = academic_operation(question)
        paired_content = (presentation_mode == "local_pilot"
                          and len(explicit) >= 2 and re.search(r"\s+(?:and\s+|و\s*)", question, re.I)
                          and operation not in (None, AcademicOperation.FOCUSED)
                          and not any(catalog_flags(question).values())
                          and not is_core_question(question) and not EXTRA_CORE.search(question))
        if (comparison or relationship or paired_content) and len(requested) >= 2:
            if len(requested) > 3:
                return Guidance("clarification", (
                    "قارن ثلاثة مقررات على الأكثر في كل رسالة."
                    if arabic else "Compare up to three courses in one message."
                ), clear_topic=True)
            if student_plan is not None:
                guidance("", student_plan=student_plan)
            session.compared_courses = requested
            index = _project_projection(presentation_mode)
            reply = compare_courses(
                requested, courses, rules, arabic,
                lambda cid: _local_comparison_content(cid, courses, arabic, presentation_mode),
                relationship=relationship,
                project_content=lambda cid: _project_lines(
                    index, cid, question if paired_content else "Course topics",
                    operation if paired_content else AcademicOperation.TOPICS, arabic, limit=2,
                ),
            )
            if student_plan is not None:
                reply.text += "\n\n" + fit_compared_courses(
                    requested, courses, rules, student_plan, arabic,
                ).text
            return reply
        relationship_target = single or (
            course_context(question, selected, session.explicit_course_id) if refers_to_previous_course(question) else None
        )
        if relationship and relationship_target in courses:
            if student_plan is not None:
                guidance("", student_plan=student_plan)
            facts = render_catalog_request(relationship_target, courses, rules, {"prerequisites"}, arabic)
            background = relationship_background([relationship_target], courses, arabic)
            return Guidance("answer", facts + "\n".join(background), single)
        if study_path(question):
            index = _project_projection(presentation_mode)
            career = career_guidance(
                question, courses, rules, student_plan, arabic,
                project_chunks=(lambda cid: project_information.course_chunks(ROOT, index, cid)) if index else None,
            )
            if career is not None:
                return career
        compound = _mixed_content_reply(
            question, selected, session.explicit_course_id, student_plan, courses, rules, arabic, presentation_mode,
        )
        if compound is not None:
            return compound

    if single and not private and _course_only(question, single):
        if pending_content == "overview":
            query = "شو مواضيع هالمادة؟" if arabic else "What topics does this course cover?"
            return _content_reply(query, single, frozenset(), courses, rules, arabic, presentation_mode)
        if pending_content == "course":
            # Pending state records operations only. Ask for the topic again so
            # we never retain free text or turn a specific question into an overview.
            session.pending_content = "topic"
            return Guidance("clarification", (
                "حددت المقرر. ما الموضوع الذي تريد التحقق منه في محتواه؟"
                if arabic else "Course selected. Which syllabus topic would you like to check?"
            ), single)
        return Guidance("answer", render_catalog_request(single, courses, rules, pending_catalog or {"identity"}, arabic), single)

    normalized = normalize_question(question).strip()
    # A plain introduction with a single verified identity needs no model
    # classification. Leave other requests (including syllabus queries) alone.
    if single and arabic and not private and student_plan is None:
        intro = re.fullmatch(r"(?:شو قصة|ايش قصة|احكيلي عن|عرفني على)\s+(?:(?:مادة|مقرر|مساق)\s+)?(.+?)[؟?!.]*", normalized)
        if intro and not asks_for_content(question) and not is_core_question(question) and not EXTRA_CORE.search(question):
            name = intro.group(1).removesuffix(single).strip()
            course = courses[single]
            if name in {"", normalize_question(course["name_ar"]), normalize_question(course.get("name_en") or "")}:
                answer = render_catalog_request(single, courses, rules, {"credits", "prerequisites"}, True)
                publish_catalog_preview(course, True)
                return Guidance("answer", answer, single)
    if single and not arabic and not private and student_plan is None:
        # A verified Catalog fact can be shown while the Agent prepares its reply.
        # Only an unambiguous, standalone catalog summary gets this early path.
        summary = re.fullmatch(
            r"(?:(?:can|could) you (?:give|show) me (?:a )?)?catalog (?:summary|overview) (?:of|for) (.+?)[?.!]*",
            normalized,
        )
        if summary and _course_only(summary.group(1), single):
            publish_catalog_preview(courses[single], False)
    unresolved_topic = _UNRESOLVED_CONTENT_TOPIC.fullmatch(normalized)
    if not (asks_for_content(question) or (session.explicit_course_id and unresolved_topic)):
        public = guidance(question, selected, session.explicit_course_id, student_plan)
        if public is not None:
            return public
        if pending_content != "topic" or private or single or student_plan is not None:
            intent = classify_intent(question)
            if intent != "course_content":
                return guidance(question, selected, session.explicit_course_id, student_plan, intent=intent) if intent else None
    if private:
        return None
    # Validate a supplied snapshot but keep it out of retrieval and all model inputs.
    if student_plan is not None:
        guidance("", student_plan=student_plan)
    if unknown or ambiguous or len(explicit) > 1:
        session.pending_content = "course"
        if unknown:
            notice = ("الرمز غير موجود في الفهرس المراجع." if arabic
                      else "The course ID is outside the reviewed catalog.")
        elif ambiguous:
            notice = ("الاسم يطابق أكثر من مقرر. اذكر الرمز الصحيح." if arabic
                      else "The name matches multiple courses. Include the exact course ID.")
        else:
            notice = ("اطرح سؤالاً منفصلاً عن محتوى كل مقرر لكي تبقى مصادره منفصلة." if arabic
                      else "Ask a separate content question for each course so each answer uses its own sources.")
        return Guidance("clarification", notice, clear_topic=True)
    target = single
    if target is None and (
        refers_to_previous_course(question) or not _NAMED_CONTENT_SCOPE.search(normalized)
    ):
        target = course_context(question, selected, session.explicit_course_id)
        if target is None and pending_content == "topic":
            target = session.explicit_course_id
    if target not in courses:
        session.pending_content = (
            "overview" if _GENERAL_SYLLABUS_QUESTION.fullmatch(normalize_question(question).strip()) else "course"
        )
        return Guidance("clarification", (
            "أي مقرر تقصد؟ اذكر اسم المقرر أو رمزه والموضوع الذي تريد التحقق منه."
            if arabic else "Which course do you mean? Include its name or ID and the syllabus topic."
        ))
    if unresolved_topic:
        session.pending_content = "topic"
        return Guidance("clarification", (
            "ما الموضوع الذي تريد التحقق منه في محتوى المقرر؟"
            if arabic else "Which topic do you want to check in the course material?"
        ), single)
    fields = frozenset(key for key, enabled in catalog_flags(normalized).items() if enabled)
    reply = _content_reply(question, target, fields - {"compare"}, courses, rules, arabic, presentation_mode)
    if single is None:
        # A UI selection is ephemeral and must not reappear after it is removed.
        reply.explicit_course = None
        reply.clear_topic = bool(selected and target == selected and selected != session.explicit_course_id)
    return reply


def ask(
    question: str,
    conversation_id: str | None,
    selected_course_id: str | None = None,
    *,
    owner: str,
    student_plan=None,
) -> tuple[str, str, str]:
    identifier, response = ask_with_presentation(question, conversation_id, selected_course_id, owner=owner, student_plan=student_plan)
    return identifier, response.kind, response.text


def ask_with_presentation(
    question: str,
    conversation_id: str | None,
    selected_course_id: str | None = None,
    *,
    owner: str,
    student_plan=None,
    presentation_mode=None,
    admission: Admission | None = None,
    revision: str | None = None,
) -> tuple[str, Guidance]:
    check_cancelled()
    new = conversation_id is None
    stream = current_stream()
    if not new and admission is None:
        admission = conversations.admit(conversation_id, owner, stream.acknowledged if stream else None)
    identifier, previous = conversations.get(conversation_id, owner)
    if admission and (admission.identifier != identifier or admission.number != previous.admission):
        raise SupersededTurn()
    base = previous
    acknowledged = admission.acknowledged if admission else None
    if acknowledged and acknowledged != previous.revision:
        # Only the immediately preceding accepted snapshot can recover an unread reply.
        if not previous.prior or previous.prior.revision != acknowledged:
            raise KeyError("Conversation expired or was cleared.")
        base = previous.prior
    draft = copy(base)
    draft.admission = admission.number if admission else 0
    draft.prior = None
    draft.revision = stream.revision if stream else revision or uuid4().hex
    # A successful HTTP write is not proof that the client accepted the reply.
    # Keep one recovery point for either transport, never a chain of old turns.
    if not new:
        draft.prior = copy(base)
        draft.prior.prior = None
    if stream:
        conversations.track_turn(identifier, previous, draft, new=new, stream=stream)
    check_cancelled()
    if draft.turns >= MAX_TURNS:
        conversations.expire_at_limit(identifier, previous, draft)
        raise KeyError("Conversation limit reached. Start a new conversation.")
    try:
        result = _run_turn(question, identifier, draft, selected_course_id, student_plan, presentation_mode)
        conversations.commit(identifier, previous, draft)
        return result
    except Exception:
        if new:
            conversations.discard_unpublished(identifier, previous)
        raise


def _run_turn(question, identifier, session, selected_course_id, student_plan, presentation_mode):
    courses, rules = load_catalog()
    # The caller can reuse a conversation ID across plan changes. Never
    # carry a course focus or a graph checkpoint into a different snapshot.
    from hashlib import sha256
    fingerprint = sha256(student_plan.model_dump_json().encode()).hexdigest() if student_plan else None
    if fingerprint != session.plan_fingerprint:
        # A public course pair can be the subject of a first opt-in.
        # Recompute its fit from the supplied plan, never carry a prior result.
        first_opt_in = session.plan_fingerprint is None and student_plan is not None
        session.plan_fingerprint = fingerprint
        session.explicit_course_id = None
        session.pending_catalog = frozenset()
        session.pending_content = None
        if not first_opt_in:
            session.compared_courses = ()
        # Keep only the question type so an explicit course switch can be
        # checked against the new snapshot. Opt-out clears even that.
        session.eligibility_followup = bool(student_plan and session.eligibility_followup)
        session.graph = None
        session.graph_checkpoint = None
    mentions = find_course_mentions(question, courses)
    explicit, unknown, ambiguous = mentions
    prior_comparison = session.compared_courses
    public = _public_turn(question, selected_course_id, session, student_plan, courses, rules, mentions, presentation_mode)
    if public is not None:
        session.eligibility_followup = bool(student_plan is not None and public.kind == "answer" and (
            asks_for_eligibility(question) or (
                session.eligibility_followup and (
                    (catalog_flags(normalize_question(question))["prerequisites"] and refers_to_previous_course(question))
                    or (len(explicit) == 1 and _plain_course_switch(question))
                )
            )
        ))
        if public.explicit_course is not None:
            session.explicit_course_id = public.explicit_course
        elif public.clear_topic and public.kind not in {"clarification", "unsupported"}:
            # A failed or rejected turn should not erase the last valid entity.
            session.explicit_course_id = None
        elif public.clear_topic and public.kind == "clarification":
            # A single unknown code may be corrected in the next turn; an
            # ambiguous or multi-course request invalidates the old focus.
            unknown_only = bool(unknown and not explicit and not ambiguous)
            if unknown_only:
                if not session.compared_courses:
                    session.compared_courses = prior_comparison
            else:
                session.explicit_course_id = None
        session.pending_catalog = public.pending_catalog
        session.turns += 1
        return identifier, public

    session.eligibility_followup = False
    if student_plan is not None or contains_private_details(question):
        session.turns += 1
        return identifier, Guidance("clarification", (
            "اختر سؤالاً عن الخطة، أو اكتب السؤال العام دون مشاركة الخطة أو إرفاق معلومات شخصية."
            if re.search(r"[\u0600-\u06ff]", question)
            else "Choose a planning question, or ask a general question without sharing your plan or including personal details."
        ))

    if explicit or unknown or ambiguous:
        # Let the Agent resolve explicit references without an unrelated UI hint.
        selected_course_id = None
    else:
        selected_course_id = course_context(question, selected_course_id, session.explicit_course_id)
    if selected_course_id is not None:
        if (
            not re.fullmatch(r"[0-9]{7}", selected_course_id)
            or selected_course_id not in courses
        ):
            session.turns += 1
            arabic = any("\u0600" <= char <= "\u06ff" for char in question)
            clarification = (
                "يرجى تحديد مقرر واحد باستخدام رمز صحيح من سبعة أرقام."
                if arabic
                else "Please select one course using a valid seven-digit course code."
            )
            return identifier, Guidance("clarification", clarification)

    payload: dict[str, object] = {
        "messages": [HumanMessage(content=question)]
    }
    if selected_course_id is not None:
        payload["selected_course_id"] = selected_course_id
    if session.graph is None:
        session.graph = build_advisor_graph(knowledge=_knowledge_api())
    elif hasattr(session.graph, "checkpointer"):
        # InMemorySaver writes during invoke. A losing turn must never write into
        # the committed graph, even if it finishes after its successor.
        session.graph = session.graph.copy({"checkpointer": deepcopy(session.graph.checkpointer)})
    config = {"configurable": {"thread_id": identifier}}
    if session.graph_checkpoint:
        config["configurable"]["checkpoint_id"] = session.graph_checkpoint
    state = session.graph.invoke(payload, config)
    if hasattr(session.graph, "get_state"):
        # Resume from the committed branch even if an abandoned turn wrote later checkpoints.
        session.graph_checkpoint = session.graph.get_state(
            {"configurable": {"thread_id": identifier}}
        ).config["configurable"]["checkpoint_id"]
    if len(explicit) == 1 and not (unknown or ambiguous) and any(
        item.get("canonical_course_id") == explicit[0] for item in state.get("resolved_course_operations") or []
    ):
        session.explicit_course_id = explicit[0]
    session.turns += 1
    kind, text = _reply(state, question)
    # A broad catalog introduction can be answered even when the model asks
    # for clarification. Never turn a syllabus or eligibility query into one.
    if (kind == "clarification" and len(explicit) == 1 and not (unknown or ambiguous)
            and re.match(r"^(?:شو قصة|ايش قصة|احكيلي عن|عرفني على|tell me about|introduce)\s",
                         normalize_question(question))
            and not asks_for_content(question) and not asks_for_eligibility(question)
            and not is_core_question(question) and not EXTRA_CORE.search(question)):
        course_id = explicit[0]
        session.explicit_course_id = course_id
        arabic = bool(re.search(r"[\u0600-\u06ff]", question))
        return identifier, Guidance("answer", render_catalog_request(
            course_id, courses, rules, {"credits", "prerequisites"}, arabic,
        ), course_id)
    return identifier, Guidance(kind, text)
