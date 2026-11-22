"""
SDK Smoke Test for Chat LLM Provider Factory
============================================
Verifies that real `langchain_google_genai`, `langchain_groq`, and
`langchain_anthropic` packages import and instantiate cleanly via
`build_chat_model()` (isolated from `tests/unit/` so unit suites stay fast).
"""

import pytest

from src.core.config import settings
from src.services.erp_copilot.mcp.llm_provider import (
    DEFAULT_ANTHROPIC_MODEL,
    build_chat_model,
)


def test_build_chat_model_real_sdks_instantiate(monkeypatch: pytest.MonkeyPatch) -> None:
    """Real provider SDKs instantiate without network I/O when valid dummy keys are supplied."""
    from langchain_anthropic import ChatAnthropic
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_groq import ChatGroq

    monkeypatch.setattr(settings, "CHAT_LLM_PROVIDER", "google")
    monkeypatch.setattr(settings, "CHAT_LLM_MODEL", "")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(settings, "GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-groq-key")
    monkeypatch.setattr(settings, "ANTHROPIC_API_KEY", "test-anthropic-key")

    google_model = build_chat_model()
    assert isinstance(google_model, ChatGoogleGenerativeAI)
    assert google_model.model == "gemini-3.5-flash-lite"

    groq_model = build_chat_model(provider="groq")
    assert isinstance(groq_model, ChatGroq)

    anth_model = build_chat_model(provider="anthropic")
    assert isinstance(anth_model, ChatAnthropic)
    assert anth_model.model == DEFAULT_ANTHROPIC_MODEL
