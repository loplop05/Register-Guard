"""Request-local progress and verified content, never raw provider deltas."""

from contextlib import contextmanager, closing
from contextvars import ContextVar
from dataclasses import dataclass
from threading import Event
from typing import Callable

from langchain_core.messages import message_chunk_to_message


@dataclass
class TurnStream:
    emit: Callable[[str, str], None]
    cancelled: Event
    cleanup: Callable[[], None] | None = None

    def cancel(self):
        self.cancelled.set()
        if self.cleanup:
            self.cleanup()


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


def register_cancel_cleanup(cleanup: Callable[[], None]):
    stream = _stream.get()
    if stream:
        stream.cleanup = cleanup
        if stream.cancelled.is_set():
            stream.cancel()
            check_cancelled()


def publish_verified(text: str):
    stream = _stream.get()
    if stream and text:
        check_cancelled()
        stream.emit("content", text)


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
