"""Shared DeepSeek LLM client for RegisterGuard specialist agents."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek

_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_MODEL = "deepseek-flash"


def get_llm() -> ChatDeepSeek:
    """Build a ChatDeepSeek client from environment settings.

    Instantiates only when called. Requires ``DEEPSEEK_API_KEY``.
    """

    load_dotenv(_ROOT / ".env")
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY is not configured. "
            "Set it in the environment or the project root .env file."
        )

    model = os.getenv("DEEPSEEK_MODEL", _DEFAULT_MODEL)
    return ChatDeepSeek(
        model=model,
        api_key=api_key,
        temperature=0,
        timeout=60,
        max_retries=2,
    )
