"""Private Agent runtime and the small student-facing reply boundary."""

from __future__ import annotations

import hashlib
import os
import re
import threading
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from src.agent.freshness import is_core_result_fresh
from src.agent.graph import build_advisor_graph
from src.api.advisor_guidance import guidance, refers_to_previous_course
from src.api.advisor_intents import classify_intent, contains_private_details
from src.core.academic_rules import load_academic_rules
from src.core.catalog import load_catalog
from src.knowledge import rg08_retrieval_first_probe as rg08_pipeline
from src.knowledge.course_matcher import find_course_mentions
from src.knowledge.rg08_api import INDEX_SHA256, PIPELINE_SHA256, KnowledgeAPI

ROOT = Path(__file__).resolve().parents[2]
MAX_SESSIONS = 100
SESSION_SECONDS = 30 * 60
MAX_TURNS = 20
_knowledge_instance_lock = threading.Lock()


def runtime_readiness() -> dict[str, str]:
    """Report configuration only; this does not ping external model services."""
    load_dotenv(ROOT / ".env")
    try:
        load_catalog()
        load_academic_rules()
        catalog = "available"
    except Exception:
        catalog = "unavailable"
    deepseek = "configured" if os.getenv("DEEPSEEK_API_KEY") else "missing"
    index_path = os.getenv("RG08_INDEX")
    knowledge = "missing"
    if index_path:
        try:
            digest = hashlib.sha256(Path(index_path).read_bytes()).hexdigest()
            pipeline_digest = hashlib.sha256(Path(rg08_pipeline.__file__).read_bytes()).hexdigest()
            knowledge = (
                "verified"
                if digest == INDEX_SHA256 and pipeline_digest == PIPELINE_SHA256
                else "invalid"
            )
        except OSError:
            knowledge = "missing"
    return {
        "status": "configured" if catalog == "available" and deepseek == "configured" else "unavailable",
        "catalog": catalog,
        "deepseek": deepseek,
        "knowledge": knowledge,
        "content_release": "review_pending",
    }


@lru_cache(maxsize=1)
def _shared_knowledge_api(index_path: str) -> KnowledgeAPI:
    # The verified retriever stores only source data. KnowledgeAPI serializes its queries.
    return KnowledgeAPI(index_path)


def _knowledge_api():
    index_path = os.getenv("RG08_INDEX")
    if not index_path:
        return None
    try:
        index_valid = hashlib.sha256(Path(index_path).read_bytes()).hexdigest() == INDEX_SHA256
        pipeline_valid = (
            hashlib.sha256(Path(rg08_pipeline.__file__).read_bytes()).hexdigest()
            == PIPELINE_SHA256
        )
        if index_valid and pipeline_valid:
            # lru_cache alone may evaluate the factory twice on concurrent cache misses.
            with _knowledge_instance_lock:
                return _shared_knowledge_api(index_path)
    except OSError:
        pass
    return None


def prewarm_knowledge() -> None:
    """Warm the shared encoder; the normal request path can recover from failure."""
    try:
        knowledge = _knowledge_api()
        if knowledge is not None:
            knowledge.prepare()
    except (OSError, ValueError, RuntimeError):
        return


@dataclass
class Conversation:
    graph: object
    touched: float
    owner: str
    explicit_course_id: str | None = None
    turns: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)


class ConversationStore:
    def __init__(self):
        self._items: dict[str, Conversation] = {}
        self._lock = threading.Lock()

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
                session.touched = now
                return conversation_id, session
            if len(self._items) >= MAX_SESSIONS:
                raise OverflowError("The advisor is busy. Try again later.")
            new_id = uuid4().hex
            session = Conversation(
                graph=build_advisor_graph(knowledge=_knowledge_api()), touched=now, owner=owner
            )
            self._items[new_id] = session
            return new_id, session

    def reset(self, conversation_id: str, owner: str) -> None:
        with self._lock:
            session = self._items.get(conversation_id)
            if session is not None and session.owner == owner:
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
        courses, _ = load_catalog()
        for operation in state.get("resolved_course_operations") or []:
            if operation.get("operation") != "course_information":
                continue
            course_id = operation.get("canonical_course_id")
            course = courses.get(course_id)
            if course is None:
                continue
            name = course["name_ar"] if arabic else course.get("name_en") or course["name_ar"]
            lines.append(f"{name} ({course_id}).")
            if course.get("credits") is not None:
                label = "الساعات المسجلة في الخطة" if arabic else "Credits recorded in the plan"
                lines.append(f'{label}: {course["credits"]}.')
            lines.append("راجع شجرة المقررات لمزيد من التفاصيل." if arabic else
                         "See the course tree for prerequisite details.")
    return "\n".join(lines)


def ask(
    question: str,
    conversation_id: str | None,
    selected_course_id: str | None = None,
    *,
    owner: str,
    student_plan=None,
) -> tuple[str, str, str]:
    identifier, session = conversations.get(conversation_id, owner)
    with session.lock:
        if session.turns >= MAX_TURNS:
            conversations.reset(identifier, owner)
            raise KeyError("Conversation limit reached. Start a new conversation.")

        public = guidance(question, selected_course_id, session.explicit_course_id, student_plan)
        if public is None:
            intent = classify_intent(question)
            if intent:
                public = guidance(question, selected_course_id, session.explicit_course_id, student_plan, intent=intent)
        if public is not None:
            if public.explicit_course is not None or public.clear_topic:
                session.explicit_course_id = public.explicit_course
            session.turns += 1
            return identifier, public.kind, public.text

        if student_plan is not None or contains_private_details(question):
            session.turns += 1
            return identifier, "clarification", (
                "اختر سؤالاً عن الخطة، أو اكتب السؤال العام دون مشاركة الخطة أو إرفاق معلومات شخصية."
                if re.search(r"[\u0600-\u06ff]", question)
                else "Choose a planning question, or ask a general question without sharing your plan or including personal details."
            )

        courses, _ = load_catalog()
        explicit, unknown, ambiguous = find_course_mentions(question, courses)
        if explicit or unknown or ambiguous:
            # Let the Agent resolve explicit references without an unrelated UI hint.
            selected_course_id = None
        elif session.explicit_course_id and refers_to_previous_course(question):
            selected_course_id = session.explicit_course_id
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
                return identifier, "clarification", clarification

        payload: dict[str, object] = {
            "messages": [HumanMessage(content=question)]
        }
        if selected_course_id is not None:
            payload["selected_course_id"] = selected_course_id
        state = session.graph.invoke(
            payload,
            {"configurable": {"thread_id": identifier}},
        )
        if len(explicit) == 1 and not (unknown or ambiguous) and any(
            item.get("canonical_course_id") == explicit[0] for item in state.get("resolved_course_operations") or []
        ):
            session.explicit_course_id = explicit[0]
        session.turns += 1
        kind, text = _reply(state, question)
        return identifier, kind, text
