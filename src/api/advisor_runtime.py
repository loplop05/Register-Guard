"""Private Agent runtime and the small student-facing reply boundary."""

from __future__ import annotations

import hashlib
import os
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from src.agent.freshness import is_core_result_fresh
from src.agent.graph import build_advisor_graph
from src.core.academic_rules import load_academic_rules
from src.core.catalog import load_catalog
from src.knowledge import rg08_retrieval_first_probe as rg08_pipeline
from src.knowledge.rg08_api import INDEX_SHA256, PIPELINE_SHA256, KnowledgeAPI

ROOT = Path(__file__).resolve().parents[2]
MAX_SESSIONS = 100
SESSION_SECONDS = 30 * 60
MAX_TURNS = 20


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
            return KnowledgeAPI(index_path)
    except OSError:
        pass
    return None


@dataclass
class Conversation:
    graph: object
    touched: float
    turns: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)


class ConversationStore:
    def __init__(self):
        self._items: dict[str, Conversation] = {}
        self._lock = threading.Lock()

    def get(self, conversation_id: str | None) -> tuple[str, Conversation]:
        now = time.monotonic()
        with self._lock:
            self._items = {
                key: value for key, value in self._items.items()
                if now - value.touched < SESSION_SECONDS
            }
            if conversation_id is not None:
                session = self._items.get(conversation_id)
                if session is None:
                    raise KeyError("Conversation expired or was cleared.")
                session.touched = now
                return conversation_id, session
            if len(self._items) >= MAX_SESSIONS:
                raise OverflowError("The advisor is busy. Try again later.")
            new_id = uuid4().hex
            session = Conversation(
                graph=build_advisor_graph(knowledge=_knowledge_api()), touched=now
            )
            self._items[new_id] = session
            return new_id, session

    def reset(self, conversation_id: str) -> None:
        with self._lock:
            self._items.pop(conversation_id, None)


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
    if state.get("needs_clarification"):
        prompt = state.get("clarification_question")
        if isinstance(prompt, str) and 0 < len(prompt.strip()) <= 2000:
            return "clarification", prompt.strip()
        return "clarification", (
            "يرجى توضيح سؤالك وذكر رمز المادة المكوّن من سبعة أرقام."
            if arabic else "Please clarify your question and include the seven-digit course code."
        )
    answer = state.get("answer")
    if state.get("advisor_status") == "ready" and isinstance(answer, str) and answer.strip():
        if state.get("checks") and not is_core_result_fresh(state):
            return "review", "The course result needs review. Please try a fresh eligibility check."
        return "answer", answer.strip()[:16000]
    return "review", (
        "تعذّر تقديم إرشاد موثوق الآن. حاول مرة أخرى."
        if arabic else "Reliable guidance is unavailable now. Please try again."
    )


def ask(
    question: str,
    conversation_id: str | None,
    selected_course_id: str | None = None,
) -> tuple[str, str, str]:
    identifier, session = conversations.get(conversation_id)
    with session.lock:
        if session.turns >= MAX_TURNS:
            conversations.reset(identifier)
            raise KeyError("Conversation limit reached. Start a new conversation.")

        if selected_course_id is not None:
            courses, _ = load_catalog()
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
        session.turns += 1
        kind, text = _reply(state, question)
        return identifier, kind, text
