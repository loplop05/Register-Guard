"""Compatibility factory for the shared RegisterGuard OpenAI client."""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from src.openai_provider import (
    build_luna_chat_model,
    current_reasoning_stage,
    current_request_deadline,
)

_ROOT = Path(__file__).resolve().parents[2]


def get_llm() -> ChatOpenAI:
    """Build the shared Luna model for the active structured/drafting stage."""
    load_dotenv(_ROOT / ".env")
    return build_luna_chat_model(
        current_reasoning_stage(), deadline=current_request_deadline()
    )
