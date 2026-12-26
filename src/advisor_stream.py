"""Request-local progress and verified content, never raw provider deltas."""

from contextlib import contextmanager, closing
from contextvars import ContextVar
from dataclasses import dataclass, field
from threading import Event, Lock
from typing import Callable
from uuid import uuid4

from langchain_core.messages import message_chunk_to_message


@dataclass
class TurnStream:
    emit: Callable[[str, str], None]
    cancelled: Event
    cleanup: Callable[[], None] | None = None
    lock: Lock = field(default_factory=Lock)
    acknowledged: str | None = None
    revision: str = field(default_factory=lambda: uuid4().hex)
    previewed_courses: set[str] = field(default_factory=set)

    def cancel(self):
        with self.lock:
            self.cancelled.set()
            cleanup, self.cleanup = self.cleanup, None
        if cleanup:
            cleanup()

    def register_cleanup(self, cleanup):
        with self.lock:
            if not self.cancelled.is_set():
                self.cleanup = cleanup
                return
        cleanup()
        check_cancelled()


_stream: ContextVar[TurnStream | None] = ContextVar("advisor_turn_stream", default=None)


@contextmanager
def stream_scope(stream: TurnStream):
    token = _stream.set(stream)
    try:
        yield
    finally:
        _stream.reset(token)


def check_cancelled():
    stream = _stream.get()
    if stream and stream.cancelled.is_set():
        raise InterruptedError("Advisor turn cancelled")


def current_stream() -> TurnStream | None:
    return _stream.get()


def publish_verified(text: str):
    stream = _stream.get()
    if stream and text:
        check_cancelled()
        stream.emit("content", text)


def publish_catalog_preview(course, arabic):
    """Emit a verified identity and credits once, even if a later tool confirms them."""
    stream = current_stream()
    if not stream or course["course_id"] in stream.previewed_courses:
        return
    name = course["name_ar"] if arabic else course.get("name_en") or course["name_ar"]
    preview = f'{name} ({course["course_id"]})'
    if course["credits"] is not None:
        unit = "ساعات معتمدة" if arabic else "credits"
        preview += f' — {course["credits"]} {unit}'
    publish_verified(preview)
    stream.previewed_courses.add(course["course_id"])


def invoke_tool_model(model, messages):
    """Buffer tool arguments until complete. Only progress crosses this boundary."""
    stream = _stream.get()
    if stream is None:
        return model.invoke(messages)
    from src.openai_provider import current_request_deadline

    check_cancelled()
    combined = None
    with closing(model.stream(messages)) as chunks:
        for chunk in chunks:
            check_cancelled()
            current_request_deadline().remaining()
            if combined is None:
                stream.emit("progress", "provider")
                combined = chunk
            else:
                combined += chunk
    if combined is None:
        raise ValueError("Empty streamed tool response")
    return message_chunk_to_message(combined)
